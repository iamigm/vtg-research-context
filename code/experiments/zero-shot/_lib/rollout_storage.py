"""CPU access to compressed pilot archives without changing historical checksums."""
from array import array
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

MAGIC = b"GATTR01\n"
HEADER = struct.Struct("<8s32sIIIII")
METRICS = ("gradient_norm", "activation_dot_gradient")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def original_gzip(data):
    # The Python 3.10 writer used OS=255, 1-level deflate and mtime=0.
    compressed = gzip.compress(data, compresslevel=1, mtime=0)
    return compressed[:9] + b"\xff" + compressed[10:]


def pack_target(original, grid, positions):
    """Store context once. The visual map is a selection of context positions."""
    import numpy as np
    t, h, w = grid
    if len(positions) != t*(h//2)*(w//2):
        raise ValueError("Unexpected number of visual positions")
    offsets = zlib.compress(np.asarray(positions, dtype="<u4").tobytes(), 1)
    raw = gzip.decompress(original)
    left, rest = raw.split(b',"frames":', 1)
    maps, right = rest.split(b',"predictor_positions":', 1)
    _, pixels = maps.split(b',"pixel_frames":', 1)
    values = json.loads(pixels)
    if tuple(values) != METRICS:
        raise ValueError("Unexpected pixel map schema")
    arrays = np.asarray([values[k] for k in METRICS], dtype="<f4")
    if arrays.shape != (2, 2*t, h, w):
        raise ValueError("Invalid patch shape")
    meta = zlib.compress(left + b',"predictor_positions":' + right, 1)
    return (HEADER.pack(MAGIC, hashlib.sha256(original).digest(), t, h, w, len(offsets), len(meta))
            + offsets + meta + zlib.compress(arrays.tobytes(), 1))


def _reshape(values, h, w):
    rows = [values[i:i+w] for i in range(0, len(values), w)]
    return [rows[i:i+h] for i in range(0, len(rows), h)]


def unpack_target(data):
    """Return the exact historical .json.gz stream, including its original SHA-256."""
    magic, expected, t, h, w, length, n = HEADER.unpack_from(data)
    if magic != MAGIC or not min(t, h, w) or h % 2 or w % 2:
        raise ValueError("Invalid GATTR header")
    offset = HEADER.size + length
    positions = [x[0] for x in struct.iter_unpack("<I", zlib.decompress(data[HEADER.size:offset]))]
    split = offset + n
    meta = zlib.decompress(data[offset:split])
    pixels = array("f")
    pixels.frombytes(zlib.decompress(data[split:]))
    if sys.byteorder != "little":
        pixels.byteswap()
    count = 2*t*h*w
    if pixels.itemsize != 4 or len(pixels) != count*2:
        raise ValueError("Invalid GATTR size")
    context = json.loads(meta)["context"]
    frames = {k: _reshape([context[a][i] for i in positions], h//2, w//2)
              for k, a in zip(METRICS, ("grad_norm", "activation_dot_gradient"))}
    maps = {k: _reshape(pixels[i*count:(i+1)*count].tolist(), h, w)
            for i, k in enumerate(METRICS)}
    before, after = meta.split(b',"predictor_positions":', 1)
    result = original_gzip(before + b',"frames":' + encode(frames)
                           + b',"pixel_frames":' + encode(maps) + b',"predictor_positions":' + after)
    if hashlib.sha256(result).digest() != expected:
        raise ValueError("Reconstructed attribution target differs from the original")
    return result


def packed_path(path):
    path = Path(path)
    if path.name.endswith(".json.gz"):
        return path.with_name(path.name[:-8] + ".gattr")
    return path.with_name(path.name + ".gz")


def read_bytes(path):
    """Read a logical file path from a current or an archived experiment."""
    path = Path(path)
    try:
        return path.read_bytes()
    except FileNotFoundError:
        packed = packed_path(path)
        if not packed.is_file():
            raise
        data = packed.read_bytes()
        if packed.suffix == ".gattr":
            return unpack_target(data)
        return gzip.decompress(data)



def managed_json(path):
    text = str(path)
    return any(scope in text for scope in (
        "/search/probability_budget/pilot/900/search",
        "/search/event_tree_search/pilot/900/responses",
        "/search/temporal_mode_search/pilot/900/capped_rollouts/responses",
        "/rollout/stochastic/pilot/300/samples/records/qwen25",
    ))


class ArchivePath(type(Path())):
    """Logical .json paths in the four migrated archives, with raw JSON hashes.

    No global hooks. Directory scans by the older experiment code still request
    *.json, and metadata probes use the physical compressed file's stat.
    """
    def stat(self, *, follow_symlinks=True):
        try:
            return super().stat(follow_symlinks=follow_symlinks)
        except FileNotFoundError:
            if self.suffix != '.json' or not managed_json(self):
                raise
            return packed_path(self).stat(follow_symlinks=follow_symlinks)

    def open(self, mode='r', buffering=-1, encoding=None, errors=None, newline=None):
        try:
            return super().open(mode, buffering, encoding, errors, newline)
        except FileNotFoundError:
            if mode not in ('r', 'rb', 'rt') or self.suffix != '.json' or not managed_json(self):
                raise
            return gzip.open(packed_path(self), 'rb' if mode == 'rb' else 'rt',
                             encoding=encoding, errors=errors, newline=newline)

    def glob(self, pattern, **kwargs):
        for native in Path(self).glob(pattern, **kwargs):
            yield type(self)(native)
        if str(pattern).endswith('.json') and managed_json(self):
            for path in Path(self).glob(str(pattern)+'.gz', **kwargs):
                logical = path.with_suffix('')
                if not Path(logical).exists():
                    yield type(self)(logical)


def target_json(path):
    return json.loads(gzip.decompress(read_bytes(path)))
