"""CPU verification of binary32 round trips, preservation and atomic replacement."""
import json
import random
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import rollout_tree as rt
from rollout_tree import build
from rollout_tree import precision_publish as pub
from rollout_tree.precision import _RELOCATION, replace_node, verify_decoder_sources
from collections import Counter


class PrecisionTests(unittest.TestCase):
    def test_roundtrip_after_json_serialization(self):
        rng = random.Random(42)
        for bits in [0, 1, 0x007fffff, 0x00800000, 0x3f7fffff, 0x3f800000] + [
                rng.randrange(0x3f800001) for _ in range(20000)]:
            raw = struct.pack("<I", bits)
            p = rt.FP32.unpack(raw)[0]
            saved = json.loads(json.dumps(rt.rounded(p)))
            self.assertEqual(rt.FP32.pack(saved), raw)
            self.assertEqual(float(format(saved, ".9g")), saved)

    def test_prefixes_and_original_grid(self):
        fp = rt.FP32.unpack(rt.FP32.pack(.123448762))[0]
        after = {"a": [rt.rounded(fp), {"b": [1., {"c": 1.}]}]}
        old = {"a": [float(format(fp, ".4g")), {"b": 1.}]}
        self.assertEqual(pub.verify_edges(old, after), (2, 3))
        for broken in ({}, {"a": rt.rounded(fp)}, {"a": [1., {"b": 1.}]},
                       {"a": [fp, {"b": 1.}]}):
            with self.assertRaises(ValueError):
                pub.verify_edges(old, broken)

    def test_source_hashes_for_flat_and_packaged_runs(self):
        current = build.script_hashes()
        self.assertIn("rollout_tree/__main__.py", current)
        self.assertNotIn("rollout_tree/tests/test_precision.py", current)
        legacy = {"rollout_tree_" + name: before for name, (before, _) in _RELOCATION.items()}
        relocated = {"rollout_tree/" + name: after for name, (_, after) in _RELOCATION.items()}
        verify_decoder_sources(legacy, relocated)
        verify_decoder_sources(current, current)
        for name in _RELOCATION:
            with self.subTest(name=name):
                altered = {**relocated, "rollout_tree/" + name: "modified"}
                for previous in (legacy, relocated):
                    with self.assertRaisesRegex(ValueError, "Decoder source changed"):
                        verify_decoder_sources(previous, altered)
                legacy_bad = {**legacy, "rollout_tree_" + name: "modified"}
                with self.assertRaisesRegex(ValueError, "Decoder source changed"):
                    verify_decoder_sources(legacy_bad, relocated)

    def test_source_identity(self):
        node = {"a": [.5, {}]}
        with self.assertRaisesRegex(ValueError, "source changed"):
            replace_node(node, {41: .501}, Mock(ids={"a": 41}), source=True, stats=Counter())

    def test_write_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build.save(root / "input.json", {"probability": {"significant_digits": 4}})
            with self.assertRaisesRegex(ValueError, "precision"):
                rt.append_query("x", [], experiment="test", input_hash="hash", store=root)


class PublishTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.store = root / "common" / "unit"
        self.store.mkdir(parents=True)
        self.run = root / "runs"
        self.valid = self.run / "validation"
        self.valid.mkdir(parents=True)
        self.registry = Mock()
        for ctx in (patch.object(build, "RUN", self.run),
                    patch.multiple(pub, STORE=self.store, VALID=self.valid, COST=self.run, METRICS=self.run,
                                   EXPECTED_INVENTORY=(900, 900, 0, 900)),
                    patch.dict(sys.modules, {"artifact_store": self.registry})):
            ctx.start()
            self.addCleanup(ctx.stop)
        branch = build.checkpoint("precision")
        branch.mkdir(parents=True)
        self.records = {}
        rows = []
        tree = {"1.0 - 3.0": 1.}
        for d in rt.DATASETS:
            blobs = []
            for i in range(300):
                key = f"{d}_{i:05d}"
                row = dict(sample_key=key, dataset=d, duration="5", gt="[1,3]", greedy="1.0 - 3.0",
                           greedy_span="[1,3]", input_hash="fixed")
                r = build.dump_query("precision", tree, row, cost=dict(
                    source_nodes=1, source_edges=1, new_nodes=0, existing_nodes=1, replayed_nodes=0,
                    prefill_count=0, different_at_four_digits=0, stop="target", gpu_seconds=0.))
                self.records[key] = r
                rows.append(r["row"])
                blobs.append((branch / f"{key}.xz").read_bytes())
            rt.write_shards(self.store, d, blobs)
        rt.csv_write(self.store / "queries.csv", rows)
        rt.csv_write(self.store / "history.csv", [dict(date="t", experiment="expand",
                                                        new_nodes=900, total_nodes=900)])
        build.save(self.store / "input.json", dict(queries=900, mass="4-digit rounding",
                                                  probability=dict(significant_digits=4)))
        self.hashes = {p.name: build.sha(p) for p in self.store.iterdir()}
        build.save(self.valid / "expand.json", dict(sha256=self.hashes))
        build.save(self.valid / "complete.json", dict(passed=True, queries=900))
        (self.store.parent / "README.md").write_text(
            "트리의 확률 정본은 유효숫자 4자리다.\n#### [unit]\n| charades-timelens | 0 |\n")

    def run_publish(self, digits):
        with rt.exclusive(self.store):
            pub.publish_precision(self.records, Mock(), digits)

    def verify(self):
        self.assertEqual(build.read(self.store / "input.json")["probability"]["significant_digits"], 9)
        proof = build.read(self.valid / "precision.json")
        self.assertTrue(proof["passed"])
        self.assertEqual(proof["queries"], 900)
        pub.verify_files(self.store, proof["sha256"])
        self.assertFalse(build.checkpoint("precision").exists())
        self.assertIn("9자리", (self.store.parent / "README.md").read_text())
        self.assertEqual(len(rt.csv_read(self.store / "history.csv")), 2)
        self.assertEqual(len(rt.csv_read(self.run / "precision.csv")), 900)
        self.registry.register.assert_called_once()

    def test_validated_swap_and_cleanup(self):
        self.run_publish(4)
        self.verify()

    def test_interrupted_after_exchange_recovers(self):
        with patch.object(pub, "finish", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            self.run_publish(4)
        self.assertFalse((self.valid / "precision.json").exists())
        pub.verify_files(build.checkpoint("precision") / "previous", self.hashes)
        self.run_publish(9)
        self.verify()

    def test_corrupt_checkpoint_leaves_store_intact(self):
        next(iter(self.records.values()))["xz_sha256"] = "bad"
        with self.assertRaisesRegex(ValueError, "Bad checkpoint"):
            self.run_publish(4)
        pub.verify_files(self.store, self.hashes)
        self.assertFalse((self.valid / "precision.json").exists())
        self.registry.register.assert_not_called()


if __name__ == "__main__":
    unittest.main()
