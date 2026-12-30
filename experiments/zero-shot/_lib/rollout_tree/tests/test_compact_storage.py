"""Round trips for the pilot storage formats. No model or project data required."""
import gzip
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import rollout_storage as storage


class PilotStorageTest(unittest.TestCase):
    def test_logical_search_names(self):
        with TemporaryDirectory() as temp:
            root = storage.ArchivePath(temp) / 'search/probability_budget/pilot/900/search'
            path = root / 'query/levin.json'
            path.parent.mkdir(parents=True)
            original = b'{"value":0.1350}\n'
            storage.packed_path(path).write_bytes(gzip.compress(original))
            self.assertTrue(path.exists())
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(path.read_text(), original.decode())
            self.assertEqual(list(root.glob('*/*.json')), [path])
            self.assertEqual(list(path.parent.glob('levin.json')), [path])
            Path(path).write_bytes(b'{}')
            self.assertEqual(list(root.glob('*/*.json')), [path])
            self.assertEqual(storage.read_bytes(path), b'{}')
            self.assertEqual(path.read_bytes(), b'{}')

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'packing requires NumPy')
    def test_noncontiguous_visual_indices_and_hash(self):
        grid = (1, 2, 4)
        context = dict(grad_norm=[1, 7, 2], activation_dot_gradient=[-1, 8, -2])
        frames = dict(gradient_norm=[[[1, 2]]], activation_dot_gradient=[[[-1, -2]]])
        pixels = {k: [[[float(i+j)/32 for i in range(4)] for j in range(2)]
                      for _ in range(2)] for k in storage.METRICS}
        original = storage.original_gzip(storage.encode(dict(context=context, frames=frames,
            pixel_frames=pixels, predictor_positions=[4, 5])))
        packed = storage.pack_target(original, grid, [0, 2])
        self.assertEqual(storage.unpack_target(packed), original)
        with self.assertRaises(ValueError):
            storage.unpack_target(storage.pack_target(original, grid, [0, 1]))
        with TemporaryDirectory() as temp:
            path = Path(temp)/'test.json.gz'
            storage.packed_path(path).write_bytes(packed)
            self.assertEqual(storage.target_json(path)['frames'], frames)
            self.assertEqual(storage.read_bytes(path), original)
