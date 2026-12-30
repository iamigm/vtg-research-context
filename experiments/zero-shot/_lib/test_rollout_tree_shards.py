"""CPU-only temporary stores for shard transitions, publication and recovery."""
import json
import lzma
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import rollout_tree as rt
import rollout_tree_build as build


def top(key):
    return {key: .543210987, **{f"tiny_{i}": 1e-10 for i in range(29)}}


class ShardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Path(tmp.name) / "store"
        self.store.mkdir()
        self.dataset = rt.DATASETS[0]
        self.keys = [f"{self.dataset}_{i:05d}" for i in range(5)]
        self.tree = {"1": .8, "2": .2}
        self.blobs = [rt.encode_record(k, self.tree) for k in self.keys]
        self.single = self.store / f"{self.dataset}.jsonl.xz"
        self.single.write_bytes(b"".join(self.blobs))
        self.rows = [dict(sample_key=k, dataset=self.dataset, input_hash="ok", nodes=1,
                          **rt.Scan(self.tree).totals()) for k in self.keys]
        rt.csv_write(self.store / "queries.csv", self.rows)
        rt.csv_write(self.store / "history.csv", [], rt.HISTORY_FIELDS)
        (self.store / "input.json").write_text('{"probability":{"significant_digits":9}}')
        self.edits = [(("1",), top(" - 2.0"), None)]
        self.kw = dict(store=self.store, input_hash="ok", experiment="shards")
        self.limit = 2 * max(map(len, self.blobs))

    def append(self):
        with patch.object(rt, "MAX_SHARD_BYTES", self.limit):
            return rt.append_query(self.keys[2], self.edits, **self.kw)

    def check_rows(self):
        rows = list(rt.iter_trees(self.store, self.dataset))
        self.assertEqual([k for k, _ in rows], self.keys)
        self.assertEqual(rows[2][1]["1"], [.8, {" - 2.0": .543210987}])
        self.assertTrue(all(tree == self.tree for i, (_, tree) in enumerate(rows) if i != 2))
        self.assertEqual(rt.csv_read(self.store / "queries.csv")[2]["nodes"], "2")
        self.assertEqual(len(rt.csv_read(self.store / "history.csv")), 1)
        self.assertFalse(any(p.name.startswith(".") for p in self.store.iterdir()))

    def test_shard_growth_and_consolidation(self):
        self.assertEqual(self.append(), 1)
        self.assertFalse(self.single.exists())
        files = rt.dataset_files(self.store, self.dataset)
        self.assertGreater(len(files), 1)
        self.assertTrue(all(p.stat().st_size <= self.limit for p in files))
        self.assertEqual(self.append(), 0)
        self.check_rows()
        self.assertEqual(rt.append_query(self.keys[-1], self.edits, **self.kw), 1)
        self.assertEqual(rt.dataset_files(self.store, self.dataset), [self.single])
        self.assertFalse(any(f.exists() for f in files))
        self.assertEqual(rt.load_tree(self.keys[2], self.store), rt.load_tree(self.keys[-1], self.store))
        self.assertEqual(rt.csv_read(self.store / "history.csv")[-1]["total_nodes"], "7")

    def interrupt_at(self, name):
        original = Path.replace

        def pause(path, target):
            if path.parent.name == ".pending" and path.name == name:
                raise InterruptedError("simulated process interruption")
            return original(path, target)

        with patch.object(Path, "replace", pause), self.assertRaises(InterruptedError):
            self.append()
        self.assertTrue((self.store / ".pending").is_dir())

    def test_recover_mixed_layout_after_first_shard(self):
        self.interrupt_at(f"{self.dataset}.002.jsonl.xz")
        self.assertTrue(self.single.is_file())
        self.assertTrue((self.store / f"{self.dataset}.001.jsonl.xz").exists())
        self.check_rows()
        self.assertFalse(self.single.exists())
        self.assertEqual(self.append(), 0)

    def test_recover_before_history_without_duplicate(self):
        self.interrupt_at("history.csv")
        self.assertEqual(rt.csv_read(self.store / "history.csv"), [])
        self.assertEqual(self.append(), 0)
        self.check_rows()

    def test_missing_or_corrupt_pending_file_blocks_installation(self):
        self.interrupt_at(f"{self.dataset}.001.jsonl.xz")
        (self.store / ".pending" / "queries.csv").write_text("corrupt")
        with self.assertRaisesRegex(ValueError, "incomplete rollout transaction"):
            rt.load_tree(self.keys[0], self.store)
        self.assertEqual(self.single.read_bytes(), b"".join(self.blobs))

    def test_bad_size_and_missing_row_leave_store_intact(self):
        self.limit = 10
        with self.assertRaisesRegex(ValueError, "compressed query size"):
            self.append()
        self.assertEqual(self.single.read_bytes(), b"".join(self.blobs))
        self.single.write_bytes(b"".join(self.blobs[:-1]))
        self.limit = 1024
        with self.assertRaisesRegex(ValueError, "disagree"):
            self.append()
        self.assertEqual(rt.csv_read(self.store / "history.csv"), [])
        self.assertFalse(any(p.name.startswith(".") for p in self.store.iterdir()))

    def test_legacy_text_journal_and_multiline_stream(self):
        self.single.write_bytes(lzma.compress(b"".join(lzma.decompress(x) for x in self.blobs)))
        (self.store / ".pending").write_text(self.dataset)
        (self.store / "queries.csv").rename(self.store / "queries.csv.next")
        self.assertEqual(self.append(), 1)
        self.check_rows()

    def test_build_publication_uses_shards_and_removes_obsolete_layout(self):
        scratch = self.store.parent / "run"
        stage = scratch / "checkpoints/expand"
        stage.mkdir(parents=True)
        samples, records = [], {}
        for dataset in rt.DATASETS:
            for i in range(300):
                key = f"{dataset}_{i:05d}"
                row = dict(self.rows[0], sample_key=key, dataset=dataset, gt=[1, 2], greedy_span=[1, 2])
                samples.append(row)
                records[key] = dict(row=row, local_min=1., local_groups=0, met_both=False,
                                    cost=dict(new_nodes=0, gpu_seconds=0., stop="test"))
                (stage / f"{key}.xz").write_bytes(rt.encode_record(key, self.tree))
        with patch.multiple(build, STORE=self.store, RUN=scratch, VALID=scratch, COST=scratch,
                            METRICS=scratch, MAX_SHARD_BYTES=8192):
            build.publish("expand", samples, records, Mock())
        self.assertFalse(self.single.exists())
        self.assertEqual([k for k, _ in rt.iter_trees(self.store)], [s["sample_key"] for s in samples])
        self.assertTrue(all(1 < len(rt.dataset_files(self.store, d)) for d in rt.DATASETS))
        self.assertTrue(all(p.stat().st_size <= 8192 for p in self.store.glob("*.xz")))


if __name__ == "__main__":
    unittest.main()
