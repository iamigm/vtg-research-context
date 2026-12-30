"""CPU-only import of existing native distributions for the frozen pilot.

A position is a tuple of answer token IDs *before* the next model call. A
sampled sequence only establishes membership in the main/tail prefix sets.
Only stored full-vocabulary softmax observations supply probabilities.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import struct
from collections import Counter
from functools import lru_cache
from pathlib import Path

from . import PROJECT

COHORT = PROJECT / "artifacts/common/cohorts/nested_pilot_v1"
RUNS = PROJECT / "artifacts/runs"
# input.json uses stable, family-relative source identifiers. Only their
# physical location depends on the topic layout.
SOURCE_TOPICS = {"deterministic": "rollout", "probability_budget": "search",
                 "temporal_mode_search": "search"}
INPUT_SOURCES = ("deterministic/pilot/900/token_traces",
                 "probability_budget/pilot/900/{search,token_distributions}",
                 "temporal_mode_search/pilot/900/capped_rollouts/{main,tail}")


def source_path(identifier):
    family = identifier.partition("/")[0]
    return RUNS / SOURCE_TOPICS[family] / identifier


DET = source_path("deterministic/pilot/900")
BUDGET = source_path("probability_budget/pilot/900")
CAPPED = source_path("temporal_mode_search/pilot/900/capped_rollouts")
MODEL = Path("/home/irteam/backbones/models/Qwen3-VL-8B-Instruct")
PROMPT = ("Please find the visual event described by the sentence '{}', determining its starting and ending times. "
          "The format should be: 'The event happens in <start time> - <end time> seconds'.")
METHODS = ("levin", "native_mass", "numeric_novelty")
SOURCES = ("deterministic", *METHODS, "token_distributions", "main", "tail")
NATIVE = "raw full-vocabulary FP32 softmax, temperature1, no truncation or penalties"


def _check(ok, context):
    if not ok:
        raise ValueError(f"Rollout source mismatch: {context}")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path):
    return json.loads(path.read_bytes())


def input_hash(hashes):
    """Canonical digest of the four original model input tensor digests."""
    return _sha(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode())


@lru_cache(maxsize=1)
def samples():
    data = (COHORT / "pilot_900/samples.json").read_bytes()
    rows = json.loads(data)
    _check(Counter(s["dataset"] for s in rows) ==
           {dataset + "-timelens": 300 for dataset in ("charades", "activitynet", "qvhighlights")}, "cohort counts")
    _check(len({s["sample_key"] for s in rows}) == 900, "duplicate sample key")
    for n in (300, 600):
        _check(_load(COHORT / f"pilot_{n}/samples.json") == rows[:n], f"cohort prefix {n}")
    _check(rows == _load(DET / "metadata/cohort.json"), "deterministic cohort")
    for folder in (BUDGET, CAPPED):
        _check(_sha(data) == _load(folder / "metadata/manifest.json")["cohort_sha256"], folder)
    return rows


@lru_cache(maxsize=1)
def _manifest():
    det = _load(DET / "metadata/distribution_capture.json")
    budget = _load(BUDGET / "metadata/config.json")
    model = _load(BUDGET / "metadata/model.json")
    cap = _load(CAPPED / "metadata/config.json")
    reuse = _load(CAPPED / "metadata/reuse.json")
    _check(det["model"] == cap["model"] == model["model"] == str(MODEL), "model")
    _check(det["probability"] == NATIVE and det["queries"] == 900, "deterministic probability")
    _check(cap["fps"] == budget["frame_sampling_fps"] == 2 and cap["target_pixels"] == 100352
           and cap["input_order"] == budget["input_order"] == "video_query", "video parameters")
    _check(cap["temperature"] == budget["temperature"] == cap["repetition_penalty"] == 1
           and cap["presence_penalty"] == 0 and tuple(budget["methods"]) == METHODS, "rollout config")
    _check(dict(reuse["source_config"], queries=900) == cap, "cumulative capped rollout config")
    for config, scope in ((cap, "canonical"), (reuse["source_config"], "source")):
        _check(_sha(json.dumps(config, sort_keys=True, ensure_ascii=False).encode()) ==
               reuse[scope + "_config_hash"], f"capped config hash {scope}")
    _check(input_hash(budget) == _load(BUDGET / "metadata/manifest.json")["config_hash"], "budget config")
    for file, field in (("tokenizer.json", "tokenizer_sha256"), ("config.json", "config_sha256"),
                        ("model.safetensors.index.json", "index_sha256")):
        _check(_sha((MODEL / file).read_bytes()) == model[field], file)
    prior = {r["name"]: r["sha256"] for r in reuse["responses"]}
    _check(set(prior) == {s["sample_key"] + ".json" for s in samples()[:600]}, "capped reused records")
    return input_hash(budget), reuse, prior, cap


@lru_cache(maxsize=1)
def _decoder():
    # ByteLevel inverse for this tokenizer only, with no transformers/torch dependency.
    data = _load(MODEL / "tokenizer.json")
    _check(data["decoder"]["type"] == "ByteLevel", "tokenizer decoder")
    visible = set(range(33, 127)) | set(range(161, 173)) | set(range(174, 256))
    mapping = {chr(i): i for i in visible}
    mapping.update({chr(i + 256): b for i, b in enumerate(sorted(set(range(256)) - visible))})
    pieces = {i: s for s, i in data["model"]["vocab"].items()}
    extra = {t["id"]: t["content"] for t in data["added_tokens"]}

    @lru_cache(maxsize=None)
    def decode(i):
        if i in extra:
            return extra[i]
        if i not in pieces:
            return f"#{i}"
        return bytes(mapping[c] for c in pieces[i]).decode("utf-8", "replace")

    return decode


def _same_input(key, detail, base):
    _check(detail["hashes"] == base["hashes"] and detail["hw"] == base["hw"]
           and detail["frame_ids"] == base["plan"]["frame_ids"]
           and detail["timestamps"] == base["plan"]["source_pts"]
           and detail["input_tokens"] == base["input_tokens"]
           and detail["visual_tokens"] == base["visual_tokens"] and not detail["uses_gt"], (key, "input"))


class _Merge:
    def __init__(self, key):
        self.key = key
        self.stats = {s: dict(paths=0, path_positions=0, visited=0, positions=0, unique=0,
                              added=0, frontier=0, missing_top30=0, disconnected=0, bytes=0)
                      for s in SOURCES}
        self.visited = {s: set() for s in SOURCES}
        self.seen = {s: set() for s in SOURCES}
        self.top = {}
        self.owner = {}
        self.extra = {}
        self.trace = {}

    def add(self, name, prefix, row):
        self.visited[name].add(prefix)
        det = name == "deterministic"
        values = row.get("top" if det else "top30")
        if not values or len(values) != 30:
            return
        self.stats[name]["positions"] += 1
        self.seen[name].add(prefix)
        if prefix in self.top:
            return  # keep exactly one capture at a prefix, in import priority order
        if det:
            probs = {e["id"]: e["probability"] for e in values}
            self.trace[prefix] = row
        else:
            probs = {e["token"]: e["p"] for e in values}
        _check(len(probs) == 30 and min(probs.values()) >= 0 and sum(probs.values()) <= 1.0001,
               (self.key, name, prefix, "invalid top30"))
        self.top[prefix] = probs
        self.owner[prefix] = name
        if det:
            self.extra[prefix] = {e["id"]: e["probability"] for e in row["observed"]}
        elif name in ("main", "tail"):
            self.extra[prefix] = {e["token"]: e["p"] for e in row["accepted"]}

    def edge(self, prefix, token):
        # An expanded child outside top 30 needs its *selected parent's*
        # actual probability, never one taken from a lower-ranked source.
        if token in self.top[prefix]:
            return self.top[prefix][token]
        if token in self.extra.get(prefix, {}):
            return self.extra[prefix][token]
        if prefix in self.trace:
            row = self.trace[prefix]
            raw = (DET / "token_traces" / self.key / row["file"]).read_bytes()
            _check(_sha(raw) == row["sha256"], (self.key, "deterministic f32"))
            return struct.unpack_from("<f", gzip.decompress(raw), 4 * token)[0]
        raise ValueError(f"No observed incoming edge for {self.key} {prefix} {token}")

    def finish(self):
        _check(() in self.top, (self.key, "root"))
        nodes = {}
        for prefix in sorted(self.top, key=len):
            owner = self.owner[prefix]
            if prefix:
                parent = prefix[:-1]
                if parent not in nodes:
                    self.stats[owner]["disconnected"] += 1
                    continue
                token = prefix[-1]
                if token not in nodes[parent]:
                    nodes[parent][token] = self.edge(parent, token)
            nodes[prefix] = {i: p for i, p in self.top[prefix].items() if p >= 1e-5}
            self.stats[owner]["added"] += 1
        for source, stat in self.stats.items():
            stat["visited"] = len(self.visited[source])
            stat["unique"] = len(self.seen[source])
            stat["missing_top30"] = sum(p not in self.top for p in self.visited[source])
        decode = _decoder()
        labels = {i: decode(i) for i in {t for dist in nodes.values() for t in dist}}
        return nodes, labels, self.stats


def _deterministic(merge, sample, base):
    key = merge.key
    name = "deterministic"
    stat = merge.stats[name]
    raw = (DET / "rollouts" / f"{key}.json").read_bytes()
    answer = json.loads(raw)
    index = (DET / "token_traces" / key / "index.json").read_bytes()
    trace = json.loads(index)
    _check(answer["sample"] == sample and trace["sample_key"] == key and trace["raw_record_sha256"] == _sha(raw)
           and trace["validation"]["passed"] and trace["distribution"] == NATIVE
           and answer["input_hashes"] == trace["input_hashes"] == base["hashes"], (key, name))
    candidates = answer["result"]["candidates"]
    stat["paths"] = len({tuple(c["ids"]) for c in candidates})
    stat["path_positions"] = sum(len(c["ids"]) for c in candidates)
    stat["bytes"] = len(raw) + len(index) + sum(r["bytes"] for r in trace["nodes"].values())
    for row in trace["nodes"].values():
        merge.add(name, tuple(row["prefix_ids"]), row)
    for c in candidates:
        ids = tuple(c["ids"])
        path = trace["candidates"][str(c["index"])]["nodes"]
        _check(len(path) == len(ids) and all(tuple(trace["nodes"][n]["prefix_ids"]) == ids[:i]
                                              for i, n in enumerate(path)), (key, "deterministic prefix"))
    greedy = candidates[0]
    _check(greedy["branch"] is None, (key, "greedy"))
    return greedy


def _budget(merge, base, cfg):
    key = merge.key
    query = _load(BUDGET / "queries" / f"{key}.json")
    _same_input(key, query["input"], base)
    aux_path = BUDGET / "token_distributions" / f"{key}.json"
    aux = _load(aux_path)
    _check(aux["complete"] and query["complete"] and key == query["sample_key"] == aux["sample_key"]
           and aux["input_hashes"] == base["hashes"] and aux["config_hash"] == query["config_hash"] == cfg,
           (key, "budget supplemental"))
    requested = set()
    for name in METHODS:
        raw = (BUDGET / "search" / key / f"{name}.json").read_bytes()
        data = json.loads(raw)
        _check(_sha(raw) == aux["sources"][name] and data["config_hash"] == cfg
               and data["method"] == name and data["complete"], (key, name))
        stat = merge.stats[name]
        stat["bytes"] = len(raw)
        prefixes = {}
        for n in data["nodes"]:
            parent = n["parent"]
            prefix = () if parent is None else prefixes[parent] + (n["token"],)
            prefixes[n["id"]] = prefix
            if n["status"] in ("expanded", "dead"):
                requested.add(prefix)
                merge.add(name, prefix, n)
                if merge.owner.get(prefix) == name:
                    merge.extra[prefix] = {data["nodes"][j]["token"]: data["nodes"][j]["p"]
                                           for j in n.get("children", [])}
            elif n["status"] == "pending":
                stat["frontier"] += 1
        stat["paths"] = len(data["leaves"])
        stat["path_positions"] = sum(len(prefixes[r["node"]]) for r in data["leaves"])
    merge.stats["token_distributions"]["bytes"] = aux_path.stat().st_size
    for row in aux["nodes"]:
        prefix = tuple(row["prefix_ids"])
        _check(prefix in requested, (key, "unreferenced supplement"))
        merge.add("token_distributions", prefix, row)


def _capped(merge, sample, base, greedy, reuse, prior, cap):
    key = merge.key
    name = f"{key}.json"
    _same_input(key, _load(CAPPED / "inputs" / name), base)
    raw = (CAPPED / "responses" / name).read_bytes()
    merge.stats["main"]["bytes"] = len(raw)  # one shared response file for both kinds
    if name in prior:
        _check(_sha(raw) == prior[name], (key, "capped pilot 600 provenance"))
    data = json.loads(raw)
    expected = reuse["source_config_hash" if name in prior else "canonical_config_hash"]
    _check(data["config_hash"] == expected and data["input_hashes"] == base["hashes"]
           and all(data["sample"][k] == sample[k] for k in ("sample_key", "dataset", "video_path", "query"))
           and data["baseline"]["ids"] == greedy["ids"], (key, "capped input"))
    drawn = {"main": set(), "tail": set()}
    for method in cap["methods"]:
        for seed in cap["seeds"]:
            route = data["results"][f"{method}:{seed}"]
            _check(set(route["checkpoints"]) == set(map(str, cap["checkpoints"])), (key, "capped incomplete"))
            for draw in route["draws"]:
                drawn[draw["kind"]].add(draw["sequence"])
    distributions = {tuple(r["prefix"]): r for r in data["distributions"]}
    for kind, keys in drawn.items():
        paths = {tuple(data["sequences"][k]["ids"]) for k in keys}
        stat = merge.stats[kind]
        stat["paths"] = len(paths)
        stat["path_positions"] = sum(map(len, paths))
        prefixes = {ids[:i] for ids in paths for i in range(len(ids))}
        for k in keys:
            seq = data["sequences"][k]
            if seq["generation_stop"] == "no_supported_token":
                prefixes.add(tuple(seq["ids"]))
        merge.visited[kind].update(prefixes)
        # The JSON contains a shared distribution table. Count each row once
        # even if a prefix was visited in both main and tail.
        for prefix in prefixes:
            row = distributions.pop(prefix, None)
            if row is not None:
                merge.add(kind, prefix, row)


def merge_query(sample: dict):
    """Return metadata, ID-indexed unrounded nodes, decoded labels and counts.

    'positions' is the number of physically stored top-30 distributions.
    'paths' counts distinct candidate sequences, completed budget leaves or
    distinct sampled ID sequences per kind. 'added' counts retained prefixes.
    'missing_top30' excludes prefixes covered by another source.
    """
    cfg, reuse, prior, cap = _manifest()
    key = sample["sample_key"]
    base = _load(DET / "inputs" / f"{key}.json")
    _check(base["sample_key"] == key and base["fps"] == base["plan"]["fps"] == 2
           and base["order"] == "video_query" and not base["uses_gt"]
           and set(base["hashes"]) == {"input_ids", "attention_mask", "pixel_values_videos", "video_grid_thw"}
           and base["expanded_prompt"].endswith("<|vision_end|>" + PROMPT.format(sample["query"])
                                                + "<|im_end|>\n<|im_start|>assistant\n"), (key, "prompt"))
    merge = _Merge(key)
    greedy = _deterministic(merge, sample, base)
    _budget(merge, base, cfg)
    _capped(merge, sample, base, greedy, reuse, prior, cap)
    parsed = greedy["parsed"]
    meta = dict(sample_key=key, dataset=sample["dataset"], duration=base["plan"]["duration"],
                annotation_duration=sample["duration"], gt=sample["span"][0], greedy=greedy["answer"],
                greedy_span=[parsed["start"], parsed["end"]] if parsed else None,
                input_hash=input_hash(base["hashes"]), input_hashes=base["hashes"])
    return (meta, *merge.finish())


def iter_queries(rows=None):
    for sample in samples() if rows is None else rows:
        yield merge_query(sample)
