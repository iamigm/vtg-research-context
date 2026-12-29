"""CPU-only regression tests of the expansion and reporting pipeline."""
from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import ExitStack
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import rollout_tree as tree
import rollout_tree_build as build
import rollout_tree_expand as worker
from rollout_tree_example import _query


class FakeModel:
    batch_size = 4
    max_depth = 32
    ids = {c: i for i, c in enumerate(("1", "2", "3", "4", "5", " - ", "6", "7"))}

    def __init__(self):
        self.batches = []

    def predict(self, paths):
        assert len(set(map(len, paths))) == 1
        self.batches.append(paths)
        return [{" - 9.0": 1.} for path in paths]

    @staticmethod
    def top(row):
        return row


class ExpansionTest(unittest.TestCase):
    def test_global_priority_before_batching_and_total_cap(self):
        root = {"1": [.1, {"2": .9}], "3": [.7, {"4": .2, "5": .16}], "6": .1, "7": .07}
        before = deepcopy(root)
        fake = FakeModel()
        scan = tree.Scan(root, search=True)
        record = worker.expand(scan, tree.count_nodes(root), fake, fake, limit=6)
        self.assertEqual(record["stop"], "node_limit")
        self.assertEqual(record["new_nodes"], 3)
        self.assertEqual(fake.batches, [[(2, 3), (2, 4)], [(6,)]])
        worker.check_extension(before, root)
        self.assertEqual(tree.count_nodes(root), 6)
        self.assertEqual(root["1"][1]["2"], .9)
        self.assertAlmostEqual(scan.resolved, .352)
        self.assertAlmostEqual(scan.unresolved, tree.Scan(root).unresolved)

    def test_do_not_expand_past_tenths_or_touch_existing_nodes(self):
        root = {"1 - 2.": [1., {"0": [.99, {" seconds": .2}], "1": .01}]}
        fake = FakeModel()
        r = worker.expand(tree.Scan(root, search=True), tree.count_nodes(root), fake, fake)
        self.assertEqual(r["stop"], "target")
        self.assertEqual(fake.batches, [])
        self.assertEqual(root["1 - 2."][1]["0"][1], {" seconds": .2})

    def test_iou_thresholds_and_unresolved(self):
        root = {"0.1 - 0.8": .1, "0.0 - 0.3": .4, "0.5 - 0.6": .2}
        row = dict(sample_key="q", gt="[0,1]", greedy_span="[0.3,0.8]", **tree.Scan(root).totals())
        ok, bins = _query(row, root)
        self.assertTrue(ok)
        self.assertEqual(bins["iou_ge_0.7"], .1)
        self.assertEqual(bins["iou_ge_0.3_lt_0.7"], .4)
        self.assertEqual(bins["iou_lt_0.3"], .2)
        self.assertAlmostEqual(bins["unresolved"], .3)

    def test_interrupted_append(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            dataset = tree.DATASETS[0]
            key = dataset + "_00001"
            (store / f"{dataset}.jsonl.xz").write_bytes(tree.encode_record(key, {"0": .5}))
            (store / ".pending").write_text(dataset)
            (store / "history.csv.next").write_text("new")
            (store / "queries.csv.next").write_text("query changed")
            self.assertEqual(tree.load_tree(key, store), {"0": .5})
            self.assertEqual((store / "history.csv").read_text(), "new")
            self.assertFalse((store / ".pending").exists())

    def test_resume_publish_verify_and_register(self):
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            dest = Path(directory)
            for module in (build, worker):
                for name, val in dict(RUN=dest, STORE=dest / "data", VALID=dest / "validation",
                                      METRICS=dest / "metrics", COST=dest / "compute_cost",
                                      META=dest / "metadata", LOGS=dest / "logs").items():
                    if hasattr(module, name):
                        stack.enter_context(patch.object(module, name, val))
            register = stack.enter_context(patch("artifact_store.register"))
            build.setup()
            tree.csv_write(build.STORE / "history.csv", [
                dict(date="now", experiment="baseline_merge", new_nodes=0, total_nodes=900)])
            build.save(build.STORE / "input.json", dict(queries=900))
            samples = []
            build.checkpoint("expand").mkdir(parents=True)
            for ds in tree.DATASETS:
                with (build.STORE / f"{ds}.jsonl.xz").open("wb") as f:
                    for i in range(300):
                        key = f"{ds}_{i:05d}"
                        row = dict(sample_key=key, dataset=ds, duration=10, gt="[1,3]", greedy="1 - 3",
                                   greedy_span="[1,3]" if i % 2 else "[8,9]", input_hash="abc")
                        samples.append(row)
                        f.write(tree.encode_record(key, {"1": 1.}))
                        build.dump_query("expand", {"1": [1., {" - 3.0": 1.}]}, row,
                                         cost=dict(stop="target", new_nodes=1, gpu_seconds=.01))
            progress = build.Progress("expand")
            records = build.resume("expand", progress)
            self.assertEqual(len(records), 900)
            worker.verify_extensions(records, progress)
            build.publish("expand", samples, records, progress)
            worker.finish(progress)
            register.assert_called_once()
            passed = build.read(build.VALID / "complete.json")
            self.assertTrue(passed["passed"])
            self.assertEqual(passed["nodes"], 1800)
            self.assertEqual(passed["new_nodes"], 900)
            self.assertEqual(passed["iou_example"][0]["n"], 450)
            self.assertFalse(build.checkpoint("expand").exists())


if __name__ == "__main__":
    unittest.main()

