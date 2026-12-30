"""Read-only source precision audit for the baseline rollout tree and related runs.

Run with PYTHONPATH=_lib .venv/bin/python -m rollout_tree.precision_sources. No model import.
Raw next-token probabilities, selected-token scores, conditional scores and
accumulated path scores are different quantities. Count stored occurrences,
not unique prefixes or independent estimates. Do not infer precision by counting
the visible digits of a JSON number (e.g. 1.0 is an exact float32).
"""
import os

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import gzip
import struct
import time

import numpy as np

from . import RUN
from .sources import RUNS, DET, BUDGET, CAPPED as CAP, source_path

REVIEW = DET / "reconsideration"
TEMP = source_path("temporal_mode_search/pilot/600")
DEST = RUN / "validation/precision_sources.json"
VOCAB = 151936


def read(path):
    return json.loads(path.read_bytes())


class Audit:
    def __init__(self, path):
        self.path = str(path.relative_to(RUNS))
        self.fields = defaultdict(Counter)
        self.examples = []
        self.counts = Counter(json_files=1, partial_files=int(path.name.endswith(".partial.json")))

    def fp32(self, field, seq):
        # Exactly representable float32s include numbers written using a short
        # decimal form that happens to be exact, e.g. 0.5 and 1.0.
        x = np.fromiter(seq, dtype=np.float64)
        if not len(x):
            return
        if not (x.min() >= 0 and x.max() <= 1):
            raise ValueError((self.path, field, "invalid probability"))
        as32 = x.astype(np.float32)
        changed = np.flatnonzero(as32.astype(np.float64) != x)
        counts = self.fields[field]
        counts.update(n=len(x), fp32_exact=len(x) - len(changed))
        for i in changed:
            v = float(x[i])
            if v == float(format(float(as32[i]), ".9g")):
                counts["fp32_9g_only"] += 1
            else:
                counts["inspect"] += 1
                if len(self.examples) < 5:
                    self.examples.append([self.path, field, int(i), v, float(as32[i])])

    def exp32(self, field, seq):
        # The stored raw score was computed in Python binary64 from an FP32
        # log-softmax. Recover that input, then compare the reconstructed score.
        for v in seq:
            c = self.fields[field]
            c["n"] += 1
            if v > 0 and math.exp(float(np.float32(math.log(v)))) == v:
                c["binary64_exp_fp32"] += 1
            else:
                c["inspect"] += 1
                if len(self.examples) < 5:
                    self.examples.append([self.path, field, v])

    def vectors(self, root, rows):
        # Binary precision follows from the writer's explicit <f4 dtype and
        # raw tobytes(). Check inventory, compressed lengths and GZIP ISIZE
        # for every file, without converting 30+ billion stored floats to text.
        files = {Path(r["file"]).name: r for r in rows}
        summary = root / "summary.json.gz"
        if summary.is_file():
            values = json.loads(gzip.decompress(summary.read_bytes()))
            if values.keys() != files.keys() or any(
                    v["source_sha256"] != files[k]["sha256"] or len(v["top30"]) != 30 or
                    v["top30"][:10] != [[e["id"],e["after"]] for e in files[k]["top"]]
                    for k,v in values.items()):
                raise ValueError((self.path, "review summary integrity"))
            self.fp32("review.top30", (p for v in values.values() for _,p in v["top30"]))
            self.counts.update(review_summaries=len(values))
            return
        if (root.parent / "storage.json").exists() and (root / "index.json").is_file():
            hashes = read(root.parent / "storage.json")["index_sha256"]
            if sha256((root / "index.json").read_bytes()).hexdigest()!=hashes[root.name]:
                raise ValueError((self.path, "trace index integrity"))
            self.counts.update(indexed_summaries=len(files))
            return
        if set(files) != {p.name for p in root.glob("*.f32.gz")}:
            raise ValueError((self.path, "unexpected vector inventory"))
        for name, r in files.items():
            with (root / name).open("rb", buffering=0) as source:
                if source.read(3) != b"\x1f\x8b\x08" or source.seek(-4, 2) + 4 != r["bytes"]:
                    raise ValueError((root, name, "gzip length"))
                if struct.unpack("<I", source.read(4))[0] != 4 * VOCAB:
                    raise ValueError((root, name, "float32 vector length"))
        self.counts.update(gzip_vectors=len(files), binary_fp32_values=len(files) * VOCAB)


def inspect_file(task):
    name, path = task
    a = Audit(path)
    x = read(path)
    if name == "deterministic.trace":
        nodes = x["nodes"].values()
        a.vectors(path.parent, nodes)
        a.counts.update(nodes=len(nodes), prefix_log_scores=len(nodes))
        for k in ("top", "observed"):
            a.fp32(f"nodes.*.{k}[].probability", (e["probability"] for n in nodes for e in n[k]))
    elif name == "deterministic.rollouts":
        cs = x["result"]["candidates"]
        a.counts.update(candidates=len(cs), path_log_scores=sum("log_probability" in c for c in cs))
        a.exp32("candidates[].branch.raw_probability", (c["branch"]["raw_probability"] for c in cs if c["branch"]))
        a.exp32("candidates[].branch_sites[].alternatives[].raw_probability",
                (e["raw_probability"] for c in cs for site in c["branch_sites"] for e in site["alternatives"]))
    elif name == "deterministic.reconsideration":
        vs = x["variants"].values()
        probes = [p for v in vs for p in v["probes"]]
        nodes = [n for p in probes for n in p["nodes"]]
        a.vectors(REVIEW / "token_traces" / path.stem, nodes)
        a.counts.update(variants=len(vs), probe_nodes=len(nodes), final_answers_no_token_distribution=len(vs))
        for k in ("before", "after"):
            a.fp32(f"variants.*.probes[].nodes[].top[].{k}", (e[k] for n in nodes for e in n["top"]))
            for role in ("original", "alternative"):
                field = f"{role}_probability_{k}"
                a.fp32(f"variants.*.probes[].nodes[].{field}", (n[field] for n in nodes))
        a.exp32("probes[].raw_probability", (p["raw_probability"] for p in x["probes"]))
        a.exp32("variants.*.probes[].raw_probability", (p["raw_probability"] for p in probes))
        results = [m["result"] for v in vs for m in v["model_calls"] if "result" in m]
        reviews = [r[k] for v in vs for r in v["reviews"] for k in ("event", "boundary", "forward", "reverse") if k in r]
        for field, values in (("model_calls[].result", results), ("reviews[].*", reviews)):
            a.exp32(f"variants.*.{field}.raw_probabilities[]", (p for r in values for p in r["raw_probabilities"]))
            a.counts["normalized_choice_scores"] += sum(len(r["conditional_probabilities"]) for r in values)
    elif name.startswith("probability_budget.search"):
        nodes = x["nodes"]
        a.counts.update(nodes=len(nodes), path_log_scores=sum("logp" in n for n in nodes),
                        expanded_without_top30=sum(n["status"] in ("expanded", "dead") and not n.get("top30") for n in nodes))
        a.fp32("nodes[].p", (n["p"] for n in nodes if n["parent"] is not None))
        a.fp32("nodes[].top30[].p", (e["p"] for n in nodes for e in n.get("top30", [])))
    elif name == "probability_budget.capture":
        a.counts["nodes"] = len(x["nodes"])
        a.fp32("nodes[].top30[].p", (e["p"] for n in x["nodes"] for e in n["top30"]))
    elif name == "probability_budget.queries":
        a.counts["greedy_answers_no_token_distribution"] = int("ids" in x["greedy"] and "top30" not in x["greedy"])
    elif name == "probability_budget.end_to_end":
        a.fp32("verifications[].probabilities[] (conditional)", (p for r in x["verifications"] for p in r["probabilities"]))
        a.fp32("verifications[].option_mass (sum)", (r["option_mass"] for r in x["verifications"]))
        a.counts["final_answers_no_token_distribution"] = sum("ids" in g and "top30" not in g for g in x["generations"].values())
    else:
        nodes = x["distributions"]
        a.counts.update(nodes=len(nodes), sequence_log_scores=sum("raw_logp" in s for s in x["sequences"].values()))
        for k in ("top30", "accepted"):
            a.fp32(f"distributions[].{k}[].p", (e["p"] for n in nodes for e in n[k]))
        a.fp32("distributions[].pmax", (n["pmax"] for n in nodes))
        a.fp32("choices.*.raw_probabilities[] (judge)", (p for c in x["choices"].values() for p in c.get("raw_probabilities", [])))
        a.counts["normalized_choice_scores"] = sum(len(c.get("probabilities", [])) for c in x["choices"].values())
        for route in x["results"].values():
            points = route["checkpoints"].values() if "checkpoints" in route else [route]
            for kind in ("main", "tail"):
                a.fp32(f"results.*.[checkpoints.*.]{kind}.tasks[].p",
                       (t["p"] for point in points for t in point[kind]["tasks"] if "p" in t and t["p"] is not None))
            a.counts["draws"] += len(route["draws"])
    return name, a.counts, dict(a.fields), a.examples


def sources():
    for name, root, pattern in [
        ("deterministic.trace", DET / "token_traces", "*/index.json"),
        ("deterministic.rollouts", DET / "rollouts", "*.json"),
        ("deterministic.reconsideration", REVIEW / "responses", "*.json"),
        ("probability_budget.queries", BUDGET / "queries", "*.json"),
        ("probability_budget.capture", BUDGET / "token_distributions", "*.json"),
        ("probability_budget.end_to_end", BUDGET / "end_to_end/queries", "*.json"),
        ("temporal_mode_search.uncapped", TEMP / "responses", "*.json"),
        ("temporal_mode_search.capped", CAP / "responses", "*.json"),
    ] + [(f"probability_budget.search.{m}", BUDGET / "search", f"*/{m}.json")
         for m in ("levin", "native_mass", "numeric_novelty")]:
        paths = sorted(root.glob(pattern))
        if not paths or ("uncapped" not in name and len(paths) != 900):
            raise ValueError((root, pattern, len(paths)))
        yield name, str(root.relative_to(RUNS) / pattern), paths


def evidence():
    specs = [
        (DET / "code/deterministic_rollout300.py", "math.exp(float(lp[alt]))", "json.dumps(value"),
        (DET / "code/distribution_capture/rollout_token_distributions.py", "astype('<f4'", "probability=float(probs[i])"),
        (REVIEW / "code/rollout_reconsideration.py", "json.dumps(value", "math.exp(float(lp[", "astype('<f4'", "prob(original):.3f"),
        (BUDGET / "code/probability_budget_core.py", "json.dumps(v,ensure_ascii"),
        (BUDGET / "code/probability_budget_search.py", "prob=torch.softmax", "p=float(p)"),
        (BUDGET / "code/probability_budget_capture.py", "prob=torch.softmax", "p=float(p)"),
        (BUDGET / "end_to_end/code/probability_completion_models.py", "probabilities=p.tolist()", "return dict(answer=text"),
        (BUDGET / "end_to_end/code/probability_completion_runtime.py", "independent_clip_score="),
        (TEMP / "code/temporal_mode_core.py", "json.dumps(value, ensure_ascii", "values.tolist()", "raw_probabilities=probabilities"),
        (CAP / "code/temporal_mode_capped_runtime.py", "data['distributions']=", "write(path,data)"),
    ]
    output = {}
    for file, *marks in specs:
        raw = file.read_bytes()
        lines = raw.decode().splitlines()
        output[str(file.relative_to(RUNS))] = dict(sha256=sha256(raw).hexdigest(),
            lines={mark: next((i for i, s in enumerate(lines, 1) if mark in s), None) for mark in marks})
    return output


def main():
    start = time.monotonic()
    data, examples, totals = {}, [], Counter()
    tasks = []
    for name, pattern, paths in sources():
        data[name] = dict(pattern=pattern, counts=Counter(), fields=defaultdict(Counter))
        tasks.extend((name, p) for p in paths)
    with ProcessPoolExecutor(max_workers=3) as workers:
        for i, (name, counts, fields, issues) in enumerate(workers.map(inspect_file, tasks, chunksize=3), 1):
            data[name]["counts"].update(counts)
            for field, result in fields.items():
                data[name]["fields"][field].update(result)
                totals.update(result)
            examples.extend(issues[:max(0, 20 - len(examples))])
            if i % 300 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)} {name} elapsed={time.monotonic()-start:.1f}s inspect={totals['inspect']}", flush=True)
    report = dict(timestamp=datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="seconds"),
                  root=str(RUNS), scope="All stored raw JSON records including superseded partial uncapped files. Lower pilots pointing to shared records counted once.",
                  precision="FP32-exact means parsed binary64 equals widening of its float32 cast. fp32_9g_only means a non-exact decimal equals the 9-significant-digit encoding of that float32. binary64_exp_fp32 verifies Python math.exp on a reconstructed float32 log-softmax. Counts include repeated saved fields.",
                  binary="Historical vectors, when retained, checked for inventory, compressed size, header and uncompressed size 151936*4. Writer uses <f4 tobytes. No per-value decompression or checksum claim.",
                  exclusions="Path sums/log scores, conditional normalizations, sampling weights, entropy, aggregate metrics and display strings are not raw next-token outputs. Verifier conditional outputs and option_mass audited separately. Review prompts include .2f/.3f text, end-to-end prompt has .4f score.",
                  json_occurrences=totals, sources=data, writer_evidence=evidence(), inspect_examples=examples,
                  passed=not totals["inspect"])
    DEST.parent.mkdir(exist_ok=True, parents=True)
    tmp = DEST.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(DEST)
    print(json.dumps(totals), DEST, flush=True)


if __name__ == "__main__":
    main()
