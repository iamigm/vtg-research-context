"""Read the compact rollout store on CPU. No torch, model, or inference imports.

Pass token keys as a sequence, e.g. ("The", " event"), never as re-tokenized
text. All returned probabilities use the original denominator unless the
field explicitly describes a conditional quantity. No top-k renormalization.
"""
from __future__ import annotations

import csv
import fcntl
import hashlib
import json
import lzma
import math
import os
import re
import sys
import struct
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from .time import ROOT, advance

from rollout_storage import ArchivePath

PROJECT = ArchivePath(__file__).resolve().parents[2]
STORE = PROJECT / "artifacts/common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query"
RUN = PROJECT / "artifacts/runs/rollout/rollout_tree/pilot/900"
MODEL = Path("/home/irteam/backbones/models/Qwen3-VL-8B-Instruct")
DATASETS = ("charades-timelens", "activitynet-timelens", "qvhighlights-timelens")
VOCAB_SIZE = 151936
SIGNIFICANT_DIGITS = 9
FP32 = struct.Struct("<f")
MAX_SHARD_BYTES = 90_000_000
MIN_P = 1e-5
LIMIT = 32768
HISTORY_FIELDS = ["date", "experiment", "new_nodes", "total_nodes"]
# Deep continuations can be present in the source even after an interval ends.
sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))


def now():
    return datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="seconds")


def rounded(p):
    if not 0 <= p <= 1:
        raise ValueError(f"non-probability {p!r}")
    # Nine significant decimal digits suffice for binary32 round trips. Some
    # callers pass Python doubles; only coerce first if needed at a midpoint.
    result = float(format(p, ".9g"))
    packed = FP32.pack(p)
    if FP32.pack(result) != packed:
        result = float(format(FP32.unpack(packed)[0], ".9g"))
        if FP32.pack(result) != packed:
            raise ValueError("FP32 round trip failed")
    return result


def probability(edge):
    return edge[0] if isinstance(edge, list) else edge


def token_text(key):
    # Non-unique single-token strings are incomplete UTF-8 pieces, never
    # structural time digits. Preserve the distinct keys on every read.
    return "\ufffd" if re.fullmatch(r"#\d+", key) else key


class Codec:
    """Used only at source ingestion/inference. CPU readers need no tokenizer."""
    def __init__(self, model=MODEL):
        from tokenizers import Tokenizer
        tok = Tokenizer.from_file(str(model / "tokenizer.json"))
        self.text = [tok.decode([i], skip_special_tokens=False) for i in range(VOCAB_SIZE)]
        multiplicity = Counter(self.text)
        self.key = [s if s and multiplicity[s] == 1 and "\ufffd" not in s
                    and not re.fullmatch(r"#\d+", s) else f"#{i}"
                    for i, s in enumerate(self.text)]
        self.ids = {s: i for i, s in enumerate(self.key)}
        assert len(self.ids) == VOCAB_SIZE

    def compact(self, nodes):
        """Prefix tuples, never decoded text, determine ancestor identity."""
        branches = {path: {} for path in nodes}
        for path, distribution in nodes.items():
            branch = branches[path]
            for tid, p in distribution.items():
                child = branches.get(path + (tid,))
                if child is not None:
                    branch[self.key[tid]] = [rounded(p), child]
                elif p >= MIN_P:
                    branch[self.key[tid]] = rounded(p)
        root = branches[()]
        if count_nodes(root) != len(nodes):
            raise ValueError("disconnected source prefix")
        return root

    def top(self, distribution):
        if len(distribution) != 30:
            raise ValueError("expected native top 30")
        return {self.key[i]: rounded(p) for i, p in distribution.items() if p >= MIN_P}


def count_nodes(tree):
    count, stack = 0, [tree]
    while stack:
        branch = stack.pop()
        count += 1
        stack.extend(e[1] for e in branch.values() if isinstance(e, list))
    return count


def dataset_files(store, dataset):
    if dataset not in DATASETS:
        raise ValueError(dataset)
    folder = Path(store)
    single = folder / (dataset + ".jsonl.xz")
    parts = sorted(folder.glob(dataset + ".[0-9][0-9][0-9].jsonl.xz"))
    if not parts:
        return [single]
    if single.exists() or any(p.name != f"{dataset}.{i:03d}.jsonl.xz" for i, p in enumerate(parts, 1)):
        raise ValueError(f"mixed or incomplete rollout shards for {dataset}")
    return parts


def write_shards(folder, dataset, streams, limit=MAX_SHARD_BYTES):
    """Pack complete, independently compressed query streams without splitting a row."""
    if dataset not in DATASETS:
        raise ValueError(dataset)
    files = []
    dst = None
    try:
        for blob in streams:
            if not blob or len(blob) > limit:
                raise ValueError("invalid compressed query size")
            if dst is None or dst.tell() + len(blob) > limit:
                if dst is not None:
                    dst.close()
                files.append(folder / f"{dataset}.{len(files)+1:03d}.jsonl.xz")
                dst = files[-1].open("wb")
            dst.write(blob)
    finally:
        if dst is not None:
            dst.close()
    if not files:
        raise ValueError("empty dataset")
    if len(files) == 1:
        files[0] = files[0].replace(folder / f"{dataset}.jsonl.xz")
    return files


def iter_trees(store=STORE, dataset=None):
    """Stream (sample_key, tree) in cohort order within each dataset."""
    if (Path(store) / ".pending").exists():
        with exclusive(Path(store)):
            pass  # complete an interrupted multi-file addition before reading
    if dataset is not None and dataset not in DATASETS:
        raise ValueError(dataset)
    for name in (dataset,) if dataset else DATASETS:
        for path in dataset_files(store, name):
            with lzma.open(path, "rt", encoding="utf8") as src:
                for line in src:
                    record = json.loads(line)
                    yield record["q"], record["tree"]


def load_tree(sample_key, store=STORE):
    for key, tree in iter_trees(store, sample_key.rsplit("_", 1)[0]):
        if key == sample_key:
            return tree
    raise KeyError(sample_key)


def _walk(tree, prefix):
    if isinstance(prefix, str):
        raise TypeError("prefix must be a sequence of token keys")
    state, reach = ROOT, 1.
    for key in prefix:
        if tree is None or key not in tree:
            raise KeyError(f"missing edge {key!r} (unknown probability)")
        edge = tree[key]
        reach *= probability(edge)
        state = advance(state, token_text(key))
        tree = edge[1] if isinstance(edge, list) else None
    return tree, state, reach


def next_tokens(tree, prefix=(), vocab_size=VOCAB_SIZE):
    """Known next probabilities and full-entropy bounds (nats), up to rounding."""
    branch, _, reach = _walk(tree, prefix)
    probs = {key: probability(e) for key, e in (branch or {}).items()}
    omitted = max(0., 1. - math.fsum(probs.values()))
    h = -math.fsum(p * math.log(p) for p in probs.values() if p > 0)
    low = h - (omitted * math.log(omitted) if omitted else 0.)
    high = low + omitted * math.log(max(1, vocab_size - len(probs)))
    return dict(probabilities=probs, reach=reach, expanded=branch is not None,
                unresolved=omitted, stored_entropy_contribution_nats=h,
                entropy_nats_bounds=(low, high))


class Scan:
    """Incremental mass accounting. A resolved prefix absorbs its whole subtree."""
    def __init__(self, tree, *, search=False, start_filter=None, prefix=()):
        branch, state, self.reach = _walk(tree, prefix)
        self.pairs = defaultdict(float)
        self.invalid = self.unresolved = self.resolved = 0.
        self.start_filter = start_filter
        self.start_unknown = self.selected_unresolved = self.selected_invalid = 0.
        self.groups = {}  # exact token prefix -> [reach, resolved mass]
        self.heap = [] if search else None
        if branch is None or state.invalid or state.pair is not None:
            self._finish(state, 1., ())
        else:
            self.visit(branch, state, 1., tuple(prefix), ())

    def _finish(self, state, mass, groups):
        if state.pair is not None:
            self.pairs[state.pair] += mass
            self.resolved += mass
            for group in groups:
                group[1] += mass
        elif state.invalid:
            self.invalid += mass
            if (self.start_filter is not None and state.start is not None
                    and self.start_filter(state.start)):
                self.selected_invalid += mass
        else:
            self.unresolved += mass
            if state.start is None:
                self.start_unknown += mass
            elif self.start_filter is not None and self.start_filter(state.start):
                self.selected_unresolved += mass

    def visit(self, branch, state, mass, path, groups):
        from heapq import heappush
        stack = [(branch, state, mass, path, groups)]
        while stack:
            node, st, w, parent, ancestors = stack.pop()
            # FP32 reductions and decimal rounding can exceed 1. Never
            # subtract this excess from genuine unexplored sibling mass.
            rest = max(0., 1. - math.fsum(map(probability, node.values())))
            if rest:
                self._finish(st, rest * w, ancestors)
            for key, edge in node.items():
                child = advance(st, token_text(key))
                weight = w * probability(edge)
                route = parent + (key,)
                groups = ancestors
                if child.group and weight >= .01 - 1e-14:
                    group = [weight, 0.]
                    self.groups[route] = group
                    groups = ancestors + (group,)
                if child.pair is not None or child.invalid:
                    self._finish(child, weight, groups)
                elif isinstance(edge, list):
                    stack.append((edge[1], child, weight, route, groups))
                else:
                    self._finish(child, weight, groups)
                    if self.heap is not None and weight > 0.:
                        heappush(self.heap, (-weight, route, child, groups, node))

    def expand(self, candidate, distribution):
        negative, path, state, groups, parent = candidate
        edge = parent[path[-1]]
        if isinstance(edge, list):
            raise ValueError("attempted replacement of a stored distribution")
        parent[path[-1]] = [edge, distribution]
        self.unresolved += negative
        if state.start is None:
            self.start_unknown += negative
        elif self.start_filter is not None and self.start_filter(state.start):
            self.selected_unresolved += negative
        self.visit(distribution, state, -negative, path, groups)

    def local_min(self):
        return min((done / reach for reach, done in self.groups.values()), default=1.)

    def done(self):
        return self.resolved >= .99 - 1e-12 and self.local_min() >= .95 - 1e-12

    def totals(self):
        return dict(resolved=self.resolved, unresolved=max(0., self.unresolved),
                    invalid=self.invalid, rounding_excess=max(
                        0., self.resolved + self.unresolved + self.invalid - 1.))


def branch_distribution(tree, prefix=()):
    """Distribution conditional on reaching the given token prefix."""
    scan = Scan(tree, prefix=prefix)
    return dict(pairs=dict(scan.pairs), reach=scan.reach, **scan.totals())


def pair_distribution(tree):
    return branch_distribution(tree)


def probability_sum(tree, condition):
    scan = Scan(tree)
    mass = math.fsum(p for (s, e), p in scan.pairs.items() if condition(s, e))
    return dict(probability=mass, **scan.totals())


def end_distribution(tree, start_condition):
    """Conditional on known matching starts. Also give absolute missing mass."""
    scan = Scan(tree, start_filter=start_condition)
    ends = defaultdict(float)
    for (s, e), p in scan.pairs.items():
        if start_condition(s):
            ends[e] += p
    known = math.fsum(ends.values()) + scan.selected_unresolved + scan.selected_invalid
    return dict(end={e: p / known for e, p in ends.items()} if known else None,
                joint=dict(ends), known_start_mass=known,
                unresolved_given_known_start=scan.selected_unresolved / known if known else None,
                invalid_given_known_start=scan.selected_invalid / known if known else None,
                unknown_start_mass=scan.start_unknown, **scan.totals())


def attach(tree, prefix, distribution, *, edge_probability=None):
    """Attach one native top-30 mapping (token key -> probability) in memory.

    A previously omitted edge requires its original probability. Attach ancestors
    before children. Existing nodes and all their probabilities are immutable.
    """
    if isinstance(prefix, str) or not prefix or not all(isinstance(k, str) and k for k in prefix):
        raise ValueError("supply a nonempty sequence of exact token keys")
    parent, _, _ = _walk(tree, prefix[:-1])
    if parent is None:
        raise KeyError("parent distribution is unavailable")
    key = prefix[-1]
    if isinstance(parent.get(key), list):
        return False
    p = parent.get(key, edge_probability)
    if p is None:
        raise ValueError("the omitted edge's raw probability is required")
    if key not in parent and math.fsum(map(probability, parent.values())) + p > 1.001:
        raise ValueError("incoming probability exceeds residual mass")
    if len(distribution) != 30 or not all(isinstance(k, str) and k for k in distribution):
        raise ValueError("expected all 30 next-token probabilities keyed by token string")
    if (not all(0 <= v <= 1 for v in distribution.values()) or
            math.fsum(distribution.values()) > 1.00003):
        raise ValueError("invalid native probabilities")
    children = {k: rounded(v) for k, v in distribution.items() if v >= MIN_P}
    parent[key] = [rounded(p), children]
    return True


def encode_record(key, tree):
    line = json.dumps({"q": key, "tree": tree}, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")) + "\n"
    return lzma.compress(line.encode(), preset=2)


def csv_write(path, rows, fields=None):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def csv_read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def _sync_directory(folder):
    fd = os.open(folder, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _file_hash(path, *, sync=False):
    digest = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1 << 20), b""):
            digest.update(block)
        if sync:
            os.fsync(src.fileno())
    return digest.hexdigest()


def _publish_files(store, staging, datasets):
    """Publish validated shards and indexes under the caller's writer lock.

    The directory rename is the commit point. Before it, failures leave the
    previous store intact. After it, recovery must finish this exact file set.
    """
    files = [path for d in datasets for path in dataset_files(staging, d)]
    files += [staging / "queries.csv", staging / "history.csv"]
    if (staging / "input.json").exists():
        files.append(staging / "input.json")
    if set(files) != set(staging.iterdir()) or any(p.is_symlink() for p in files):
        raise ValueError("incomplete or unexpected staged rollout files")
    hashes = {p.name: _file_hash(p, sync=True) for p in files}
    with (staging / "manifest.json").open("w") as out:
        json.dump(dict(datasets=list(datasets), files=hashes), out)
        out.flush()
        os.fsync(out.fileno())
    _sync_directory(staging)
    staging.rename(store / ".pending")
    _sync_directory(store)
    _commit_pending(store)


def _commit_pending(store):
    """Finish an interrupted append or publication, including layout changes."""
    marker = store / ".pending"
    if not marker.exists():
        return
    if marker.is_symlink():
        raise ValueError("bad rollout transaction marker")
    if marker.is_file():
        # Backward compatibility with the original unsharded append journal.
        dataset = marker.read_text()
        if dataset not in DATASETS:
            raise ValueError("bad append transaction")
        for name in (f"{dataset}.jsonl.xz", "queries.csv", "history.csv"):
            tmp = store / (name + ".next")
            if tmp.exists():
                tmp.replace(store / name)
        marker.unlink()
        return
    manifest = marker / "manifest.json"
    if not manifest.exists() and not any(marker.iterdir()):
        marker.rmdir()  # Interrupted after the last durable write.
        return
    task = json.loads(manifest.read_bytes())
    datasets, hashes = task["datasets"], task["files"]
    if not datasets or any(d not in DATASETS for d in datasets):
        raise ValueError("bad rollout dataset in pending transaction")
    expected = {"queries.csv", "history.csv"}
    if "input.json" in hashes:
        expected.add("input.json")
    for d in datasets:
        if f"{d}.jsonl.xz" in hashes:
            expected.add(f"{d}.jsonl.xz")
        else:
            n = sum(k.startswith(d + ".") for k in hashes)
            if not 1 <= n <= 999:
                raise ValueError("bad shard count in pending transaction")
            expected.update(f"{d}.{i:03d}.jsonl.xz" for i in range(1, n + 1))
    if (set(hashes) != expected or
            any(p.name not in expected | {"manifest.json"} for p in marker.iterdir())):
        raise ValueError("unexpected filenames in pending transaction")
    # Verify *all* files first. A missing staged file is legitimate only when
    # the destination has the expected bytes from a previous partial commit.
    for name, expected_hash in hashes.items():
        pending = marker / name
        actual = pending if pending.exists() else store / name
        if actual.is_symlink() or not actual.is_file() or _file_hash(actual) != expected_hash:
            raise ValueError(f"incomplete rollout transaction: {name}")
    for name in hashes:
        pending = marker / name
        if pending.exists():
            pending.replace(store / name)
    for d in datasets:
        for path in [store / f"{d}.jsonl.xz", *store.glob(f"{d}.[0-9][0-9][0-9].jsonl.xz")]:
            if path.name not in hashes:
                path.unlink(missing_ok=True)
    _sync_directory(store)
    manifest.unlink()
    marker.rmdir()
    _sync_directory(store)


@contextmanager
def exclusive(store):
    store.mkdir(parents=True, exist_ok=True)
    # Lock the directory descriptor without placing extra files in the store.
    fd = os.open(store, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _commit_pending(store)
        yield
    finally:
        os.close(fd)


def _compressed_queries(store, dataset):
    """Keep unaffected XZ streams byte-for-byte when repacking a dataset."""
    for path in dataset_files(store, dataset):
        with path.open("rb") as src:
            chunk = src.read(65536)
            while chunk:
                decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                blob, data = bytearray(), bytearray()
                while not decoder.eof:
                    if not chunk:
                        raise EOFError(f"truncated XZ stream in {path}")
                    data.extend(decoder.decompress(chunk))
                    blob.extend(chunk[:len(chunk) - len(decoder.unused_data)])
                    chunk = decoder.unused_data or src.read(65536)
                lines = data.splitlines()
                for line in lines:
                    record = json.loads(line)
                    key, tree = record["q"], record["tree"]
                    # A legacy XZ stream may contain several JSONL records.
                    yield key, tree, blob if len(lines) == 1 else encode_record(key, tree)


def append_query(sample_key, additions, *, experiment, input_hash, store=STORE):
    """Persist additions as (prefix, top30, omitted_edge_p_or_None) triples.

    The caller selects a store matching its model and prompt. This additionally
    checks the sample's complete tensor digest and holds the writer lock.
    """
    store = Path(store)
    with exclusive(store):
        if (store / "input.json").exists():
            cfg = json.loads((store / "input.json").read_bytes())
            if cfg["probability"]["significant_digits"] != SIGNIFICANT_DIGITS:
                raise ValueError("upgrade existing tree precision before appending")
        rows = csv_read(store / "queries.csv")
        row = next((r for r in rows if r["sample_key"] == sample_key), None)
        if row is None:
            raise KeyError(sample_key)
        if row["input_hash"] != input_hash:
            raise ValueError("different input tensors")
        dataset = row["dataset"]
        expected = [r["sample_key"] for r in rows if r["dataset"] == dataset]
        if len(set(expected)) != len(expected):
            raise ValueError("duplicate rollout query")
        added = None
        seen = []

        def streams():
            nonlocal added
            for key, tree, blob in _compressed_queries(store, dataset):
                seen.append(key)
                if key == sample_key:
                    added = sum(attach(tree, path, top, edge_probability=p)
                                for path, top, p in additions)
                    if added:
                        row.update(nodes=count_nodes(tree), **Scan(tree).totals())
                        blob = encode_record(key, tree)
                yield blob

        with TemporaryDirectory(dir=store, prefix=".append-") as folder:
            staging = Path(folder)
            write_shards(staging, dataset, streams(), limit=MAX_SHARD_BYTES)
            if added is None:
                raise KeyError(sample_key)
            if seen != expected:
                raise ValueError("rollout shards disagree with queries.csv")
            if not added:
                return 0
            history = csv_read(store / "history.csv")
            history.append(dict(date=now(), experiment=experiment, new_nodes=added,
                                total_nodes=sum(int(r["nodes"]) for r in rows)))
            csv_write(staging / "queries.csv", rows)
            csv_write(staging / "history.csv", history, HISTORY_FIELDS)
            _publish_files(store, staging, (dataset,))
            return added
