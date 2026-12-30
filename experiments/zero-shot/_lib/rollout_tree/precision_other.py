
"""Audit native probabilities in remaining rollout families, CPU only.

Run with the zero-shot virtualenv. No model inputs, raw traces, or viewer data
are changed. Check persisted values against the native number type used by
each writer, not the number of digits printed in a table or shortest decimal.
"""
import base64
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
import os

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np

from . import PROJECT, RUN

ART = PROJECT / "artifacts"
RUNS = ART / "runs"
OUTPUT = RUN / "validation/precision_other.json"


class Check:
    def __init__(self, kind="fp32"):
        self.kind = kind
        self.counts = Counter(values=0, incompatible=0)
        self.examples = []

    def add(self, values):
        x = np.asarray(values, dtype=np.float64)
        if not x.size:
            return
        if self.kind == "exp_fp32_logp":
            # Event search stores Python math.exp(float(lp)), with FP32 lp.
            # libm and numpy exp can differ by a few binary64 ulps.
            y = x[x > 0]
            z = np.exp(np.log(y).astype("f4").astype("f8"))
            misses = int(np.count_nonzero(~np.isclose(y, z, rtol=1e-14, atol=0)))
        else:
            misses = int(np.count_nonzero(x != x.astype("f4").astype("f8")))
        if not np.all(np.isfinite(x)):
            raise ValueError("Nonfinite values")
        self.counts.update(values=x.size, incompatible=misses)
        if len(self.examples) < 3:
            for val in x.flat:
                if 0 < val < 1 and val not in self.examples:
                    self.examples.append(float(val))
                    if len(self.examples) == 3:
                        break

    def result(self):
        return dict(test=self.kind, **self.counts, examples=self.examples)


def stochastic():
    root = RUNS / "rollout/stochastic/pilot/300/samples/records"
    rows = {}
    for model in ("qwen3", "qwen25"):
        for variant in ("top_k", "top_p"):
            raw, sampled, counts = Check(), Check(), Counter()
            for file in sorted((root / model).glob(f"*/{variant}_*.json")):
                obj = json.loads(file.read_bytes())
                counts.update(files=1, steps=len(obj["steps"]))
                candidates = []
                for step in obj["steps"]:
                    if "top30" in step:
                        p = dict(step["top30"])
                        assert len(p)==30 and p[step["token_id"]]==step["selected_probability"]
                        assert abs(sum(p.values())+step["omitted_mass"]-1)<3e-5
                        raw.add(list(p.values()))
                        sampled.add(list(p.values()))
                        counts.update(summary_steps=1)
                        continue
                    if "dense" not in step:
                        candidates.extend(step["candidates"])
                        continue
                    dense = step["dense"]
                    name = dense["aliases"].get("raw_probability", "raw_probability")
                    assert dense["encoding"] == "gzip-base64-float32-le" and name in dense["arrays"]
                    # Verify the storage declaration at every step. Decode a
                    # deterministic subsample of the full vocabulary buffers.
                    if counts["dense_steps"] % 100 == 0:
                        data = gzip.decompress(base64.b64decode(dense["arrays"][name]))
                        p = np.frombuffer(data, dtype="<f4")
                        assert len(p) == dense["vocab_size"] and abs(p.sum(dtype=float) - 1) < 1e-4
                        counts.update(dense_steps_decoded=1, dense_values_decoded=len(p))
                    counts.update(dense_steps=1, dense_raw_values=dense["vocab_size"])
                raw.add([c["raw_probability"] for c in candidates])
                sampled.add([c["probability"] for c in candidates])
            rows[model + "/" + variant] = dict(**counts, raw_json=raw.result(), sampled_json=sampled.result())
    return dict(writer="_lib/rollout/timelens_rollout.py Capture, _lib/timelens_inputs.py write",
                storage="Unrounded JSON floats, archived FP32 vectors or top 30 summaries plus selected probability. "
                        "Raw native probabilities and post-filter sampling probabilities are distinct.",
                groups=rows)


def event():
    probs, logs, counts = Check("exp_fp32_logp"), Check(), Counter()
    for file in sorted((RUNS / "search/event_tree_search/pilot/900/responses").glob("*.json")):
        calls = json.loads(file.read_bytes())["model_calls"]
        counts.update(files=1, calls=len(calls))
        raw, logp = [], []
        for call in calls.values():
            logp.extend(call.get("log_probabilities", []))
            raw.extend(call.get("raw_probabilities", []))
            for token in call.get("tokens", []):
                raw.append(token["probability"])
                raw.extend(p["probability"] for p in token["top"])
                raw.extend(token.get("numeric_probabilities", {}).values())
                counts.update(tokens=1)
        probs.add(raw)
        logs.add(logp)
    return dict(writer="_lib/search/event_tree_core.py operation and write",
                storage="Native top 8, selected, digit and raw option probabilities are exp(FP32 log_softmax) "
                        "in Python float JSON. Normalized option weights, critic and score summaries excluded.",
                **counts, probabilities=probs.result(), token_logp=logs.result())


def collect(obj):
    if isinstance(obj, list):
        for val in obj:
            yield from collect(val)
    elif isinstance(obj, dict):
        for k, val in obj.items():
            if k == "top30":
                yield from (item["probability"] for item in val)
            else:
                yield from collect(val)


def attribution():
    root = RUNS / "attribution/greedy_attribution/pilot/900"
    replay, source, counts = Check(), Check(), Counter(npz_value_mismatches=0)
    for file in sorted((root / "queries").glob("*.json")):
        obj = json.loads(file.read_bytes())
        counts.update(files=1, steps=len(obj["steps"]))
        with np.load(root / "arrays" / (file.stem + ".npz"), allow_pickle=False) as arrays:
            for field, check in (("probability", replay), ("source_probability", source)):
                rows = np.array([[v[field] for v in step["top"]] for step in obj["steps"]])
                check.add(rows)
                saved = arrays["probabilities" if field == "probability" else "source_probabilities"]
                assert saved.dtype == np.dtype("float32") and rows.shape == saved.shape
                counts.update(npz_value_mismatches=int(np.count_nonzero(saved != rows)))
    result = dict(greedy_attribution=dict(
        writer="_lib/attribution/greedy_attribution_runtime.py process, _lib/attribution/greedy_attribution_core.py write",
        storage="Per-step original candidate IDs, replay and original FP32 in NPZ and JSON",
        **counts, replay=replay.result(), source=source.result()))
    for family, n in (("oracle_switch", 3), ("oracle_switch_controls", 60)):
        values, counts = Check(), Counter()
        for file in sorted((RUNS / "intervention" / family / "pilot" / str(n) / "queries").glob("*.json")):
            vals = list(collect(json.loads(file.read_bytes())))
            assert len(vals) % 30 == 0
            values.add(vals)
            counts.update(files=1, positions=len(vals) // 30)
        result[family] = dict(writer="_lib/intervention/oracle_switch_runtime.py, reused in _lib/intervention/oracle_switch_controls_runtime.py",
                              storage="FP32 softmax for original top-30 IDs at the intervention step, JSON",
                              **counts, raw=values.result())
    return result


def separate_greedy():
    out = {}
    for location, pattern in (("runs/uncertainty/token_analysis/pilot/300/samples", "*/*.json"),
                              ("common/token_traces/full_benchmark_v1", "*/*/*.json")):
        counts, raw = Counter(), Check()
        for file in sorted((ART / location).glob(pattern)):
            obj = json.loads(file.read_bytes())
            counts.update(files=1, steps=len(obj["steps"]))
            raw.add([v["probability"] for s in obj["steps"] for v in s["raw"]["top30"]])
        out[location] = dict(**counts, raw=raw.result(),
                             writer="_lib/timelens_top30.py or timelens_top30_full_worker.py",
                             storage="FP32 raw top 30, original greedy benchmark. Outside merged pilot tree.")
    return out


def main():
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = {k: pool.submit(f) for k, f in (("stochastic", stochastic), ("event_tree_search", event),
                 ("other_greedy_captures", separate_greedy), ("attribution", attribution))}
        data = {k: job.result() for k, job in jobs.items()}
    data.update(data.pop("attribution"))
    data["common_tree_directories"] = sorted(p.name for p in (ART / "common/rollout_tree").iterdir() if p.is_dir())
    data["interpretation"] = ("Test unrounded FP32 representability of JSON numbers, or consistency with "
        "exp(FP32 log probability) for event search. Short exact values such as 1 are not evidence of truncation. "
        "Viewer and metric displays are excluded. This audit does not test precision of model weights or logits.")
    OUTPUT.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(OUTPUT)


if __name__ == "__main__":
    main()
