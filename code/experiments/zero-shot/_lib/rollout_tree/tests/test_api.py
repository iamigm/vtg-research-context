"""Run on CPU with PYTHONPATH=_lib python3 -m unittest discover -s _lib/rollout_tree/tests."""
import heapq
import math
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

import rollout_tree as rt


def top30(pieces):
    """Include all 30 observations, even ones below the storage threshold."""
    return {**pieces, **{f"other{i}": 1e-10 for i in range(30 - len(pieces))}}


class MassTests(unittest.TestCase):
    def setUp(self):
        # At 1.0 - 3.0 a prior experiment also stored an arbitrary suffix.
        end = {"0": [.5, {" seconds": .1}], "1": .2}
        start = {" - 3.": [.8, end], "<|im_end|>": .1, " - ": .1}
        self.tree = {"1.": [.6, {"0": [.5, start], "1": .2}],
                     "2.0 - 3.0": .2, "<|im_end|>": .05}

    def test_omitted_unknown_and_unreadable_mass(self):
        d = rt.pair_distribution(self.tree)
        self.assertAlmostEqual(d["pairs"][1., 3.], .12)
        self.assertAlmostEqual(d["pairs"][1., 3.1], .048)
        self.assertAlmostEqual(d["pairs"][2., 3.], .2)
        self.assertAlmostEqual(d["resolved"], .368)
        self.assertAlmostEqual(d["invalid"], .08)
        self.assertAlmostEqual(d["unresolved"], .552)
        self.assertEqual(d["rounding_excess"], 0.)
        result = rt.probability_sum(self.tree, lambda s, e: e == 3.)
        self.assertAlmostEqual(result["probability"], .32)
        self.assertAlmostEqual(result["unresolved"], .552)

    def test_known_start_condition_keeps_partial_and_invalid_answers(self):
        d = rt.end_distribution(self.tree, lambda s: s == 1.)
        self.assertAlmostEqual(d["known_start_mass"], .3)
        self.assertAlmostEqual(d["unknown_start_mass"], .33)
        self.assertAlmostEqual(d["joint"][3.1], .048)
        self.assertAlmostEqual(d["end"][3.1], .16)
        self.assertAlmostEqual(d["end"][3.], .4)
        self.assertAlmostEqual(d["invalid_given_known_start"], .1)
        self.assertAlmostEqual(d["unresolved_given_known_start"], .34)
        self.assertAlmostEqual(d["unresolved"], .552)
        missing = rt.end_distribution(self.tree, lambda s: s > 50)
        self.assertIsNone(missing["end"])
        self.assertAlmostEqual(missing["unknown_start_mass"], .33)

    def test_historical_descendants_are_readable_but_do_not_split_pair_mass(self):
        path = ("1.", "0", " - 3.", "0")
        for suffix in ((), (" seconds",)):
            result = rt.branch_distribution(self.tree, path + suffix)
            self.assertEqual(result["pairs"], {(1., 3.): 1.})
            self.assertEqual(result["unresolved"], 0.)
        self.assertAlmostEqual(rt.next_tokens(self.tree, path)["reach"], .12)
        self.assertEqual(rt.next_tokens(self.tree, path)["probabilities"], {" seconds": .1})
        self.assertEqual(rt.branch_distribution(self.tree, ("1.", "1"))["unresolved"], 1.)
        self.assertNotIn(path + (" seconds",), [row[1] for row in rt.Scan(self.tree, search=True).heap])

    def test_rounding_excess_does_not_erase_unknown_mass(self):
        tree = {"1 - 2.": [.4, {"0": .6, "1": .2001, "2": .2}], "5": .3}
        totals = rt.pair_distribution(tree)
        self.assertAlmostEqual(totals["resolved"], .40004)
        self.assertAlmostEqual(totals["unresolved"], .6)
        self.assertAlmostEqual(totals["rounding_excess"], .00004)

    def test_entropy_bounds_unexpanded_and_missing(self):
        tree = {"2": .5, "3": .25}
        d = rt.next_tokens(tree, vocab_size=5)
        h = -(.5 * math.log(.5) + .25 * math.log(.25))
        lo = h - .25 * math.log(.25)
        self.assertEqual(d["probabilities"], tree)
        self.assertEqual(d["unresolved"], .25)
        self.assertAlmostEqual(d["stored_entropy_contribution_nats"], h)
        self.assertAlmostEqual(d["entropy_nats_bounds"][0], lo)
        self.assertAlmostEqual(d["entropy_nats_bounds"][1], lo + .25 * math.log(3))
        d = rt.next_tokens(tree, ("2",))
        self.assertFalse(d["expanded"])
        self.assertEqual(d["unresolved"], 1.)
        self.assertRaises(KeyError, rt.next_tokens, tree, ("4",))
        self.assertRaises(KeyError, rt.branch_distribution, tree, ("2", "5"))
        self.assertRaises(TypeError, rt.next_tokens, tree, "25")

    def test_equal_numeric_starts_in_distinct_token_paths(self):
        tree = {"25": [.5, {" - 3.0": .4, ".": [.6, {"0": [1., {" - 4.0": 1.}]}]}],
                "2": [.5, {"5": [1., {" - 5.0": 1.}]}]}
        self.assertEqual(rt.pair_distribution(tree)["pairs"],
                         {(25., 3.): .2, (25., 4.): .3, (25., 5.): .5})
        self.assertEqual(rt.branch_distribution(tree, ("25", ".", "0"))["pairs"], {(25., 4.): 1.})
        self.assertEqual(rt.branch_distribution(tree, ("2", "5"))["pairs"], {(25., 5.): 1.})


class SearchTests(unittest.TestCase):
    def test_both_integer_and_tenth_thresholds_and_incremental_scan(self):
        tree = {"8 - 9.0": .98, "1.": [.02, {"0": [.5, {" - 2.0": .9, " - ": .1}],
                                             "1": [.5, {" - 2.0": 1.}]}]}
        selected = lambda s: s == 1.
        scan = rt.Scan(tree, search=True, start_filter=selected)
        self.assertEqual(set(scan.groups), {("8 - 9.0",), ("1.",), ("1.", "0"), ("1.", "1")})
        self.assertGreater(scan.resolved, .99)
        self.assertAlmostEqual(scan.local_min(), .9)
        self.assertFalse(scan.done())
        scan.expand(heapq.heappop(scan.heap), {"3.0": 1.})
        fresh = rt.Scan(tree, search=True, start_filter=selected)
        self.assertTrue(scan.done())
        self.assertAlmostEqual(scan.selected_unresolved, fresh.selected_unresolved)
        self.assertAlmostEqual(scan.resolved, fresh.resolved)
        self.assertAlmostEqual(scan.local_min(), fresh.local_min())

    def test_integer_threshold_when_all_tenths_are_small(self):
        tree = {"8 - 9.0": .98, "1.": [.02, {"0": [.4, {" - 2.0": 1.}],
                                             "1": [.4, {" - 2.0": 1.}], "2": .2}]}
        scan = rt.Scan(tree)
        self.assertEqual(set(scan.groups), {("8 - 9.0",), ("1.",)})
        self.assertAlmostEqual(scan.local_min(), .8)
        self.assertGreater(scan.resolved, .99)
        self.assertFalse(scan.done())

    def test_exact_thresholds_are_inclusive(self):
        self.assertTrue(rt.Scan({"8 - 9.0": .99}).done())
        self.assertFalse(rt.Scan({"8 - 9.0": .9899}).done())
        tree = {"8 - 9.0": .987, "1.0": [.013, {" - 2.0": .95}]}
        self.assertAlmostEqual(rt.Scan(tree).local_min(), .95)
        self.assertTrue(rt.Scan(tree).done())

    def test_heap_uses_full_path_mass(self):
        tree = {"1": [.05, {"2": .9}], "3": [.95, {"4": .08}]}
        scan = rt.Scan(tree, search=True)
        first = heapq.heappop(scan.heap)
        self.assertEqual(first[1], ("3", "4"))
        self.assertAlmostEqual(-first[0], .076)
        scan.expand(first, {" - 40.0": 1.})
        self.assertAlmostEqual(scan.resolved, .076)
        self.assertRaises(ValueError, scan.expand, first, {"x": 1.})


class GraftTests(unittest.TestCase):
    def test_compact_id_aliases_and_low_probability_expansion(self):
        # Same undecodable text for two IDs must never collapse their paths.
        codec = object.__new__(rt.Codec)
        codec.key = ["#0", "#1", "1", "2", "3"]
        nodes = {(): {0: .9, 1: 1e-8, 2: 1e-8}, (0,): {3: .123456}, (1,): {4: 1.}}
        tree = codec.compact(nodes)
        self.assertEqual(tree, {"#0": [.9, {"2": .123456}], "#1": [1e-8, {"3": 1.}]})
        self.assertEqual(rt.count_nodes(tree), 3)
        self.assertRaises(ValueError, codec.compact, {(): {0: 1.}, (1,): {2: 1.}})

    def test_attach_copies_raw_values_and_preserves_prior_nodes(self):
        tree = {"1": .8}
        raw = top30({" - 2.0": .123456, "thin": 1e-5, "omitted": .99999e-5})
        self.assertTrue(rt.attach(tree, ("1",), raw, edge_probability=.1))
        raw[" - 2.0"] = .9
        self.assertEqual(tree, {"1": [.8, {" - 2.0": .123456, "thin": 1e-5}]})
        saved = deepcopy(tree)
        self.assertFalse(rt.attach(tree, ("1",), top30({"3": .5})))
        self.assertEqual(tree, saved)
        self.assertTrue(rt.attach(tree, ("#20",), raw, edge_probability=1e-7))
        self.assertEqual(tree["#20"][0], 1e-7)

    def test_reject_invalid_additions_without_mutation(self):
        raw = top30({"2": .4})
        tree = {"1": 1.}
        self.assertRaises(ValueError, rt.attach, tree, ("5",), raw)
        self.assertRaises(KeyError, rt.attach, tree, ("1", "2"), raw)
        self.assertRaises(ValueError, rt.attach, tree, ("1",), {"2": .5})
        self.assertRaises(ValueError, rt.attach, tree, ("1",), top30({"2": math.nan}))
        self.assertRaises(ValueError, rt.attach, tree, ("5",), raw, edge_probability=.5)
        self.assertEqual(tree, {"1": 1.})

    def test_store_roundtrip_history_idempotence_and_abort(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Path(folder)
            dataset = rt.DATASETS[0]
            key, neighbor = (dataset + f"_{i:05d}" for i in (1, 2))
            xz = store / f"{dataset}.jsonl.xz"
            original = [(key, {"1": .8}), (neighbor, {"#20": .9})]
            xz.write_bytes(b"".join(rt.encode_record(k, tree) for k, tree in original))
            rows = [dict(sample_key=k, dataset=dataset, input_hash="abc", nodes=1, **rt.Scan(t).totals())
                    for k, t in original]
            rt.csv_write(store / "queries.csv", rows)
            rt.csv_write(store / "history.csv", [], rt.HISTORY_FIELDS)
            kwargs = dict(store=store, input_hash="abc", experiment="test")
            edits = [(("1",), top30({" - ": .5}), None),
                     (("1", " - "), top30({"2.0": .6}), None)]
            self.assertRaises(ValueError, rt.append_query, key, edits, **dict(kwargs, input_hash="def"))
            self.assertRaises(KeyError, rt.append_query, key, [edits[0], (("7", "8"), edits[1][1], None)],
                              **kwargs)
            self.assertEqual(list(rt.iter_trees(store, dataset)), original)
            self.assertEqual(rt.csv_read(store / "history.csv"), [])
            self.assertEqual(rt.append_query(key, edits, **kwargs), 2)
            self.assertEqual(rt.append_query(key, edits, **kwargs), 0)
            self.assertEqual(rt.load_tree(neighbor, store), original[1][1])
            self.assertEqual(rt.count_nodes(rt.load_tree(key, store)), 3)
            saved = rt.csv_read(store / "queries.csv")
            self.assertAlmostEqual(float(saved[0]["resolved"]), .24)
            self.assertAlmostEqual(float(saved[0]["unresolved"]), .76)
            history = rt.csv_read(store / "history.csv")
            self.assertEqual(len(history), 1)
            self.assertEqual((history[0]["new_nodes"], history[0]["total_nodes"]), ("2", "4"))
            self.assertRaises(KeyError, rt.append_query, dataset + "_00999", edits, **kwargs)
            self.assertRaises(KeyError, rt.load_tree, dataset + "_00999", store)


if __name__ == "__main__":
    unittest.main()
