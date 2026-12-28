"""저장된 deterministic rollout으로 timestamp 분기의 KL-regularized policy target을 계산한다.

기본 동작은 고정 pilot900에서 GT를 쓰지 않는 target 생성과 구조 검증이다.
--evaluate는 선택을 고정한 뒤에만 GT로 replay를 평가한다. 학습 및 모델 호출은 없다.
실행 예시 (experiments/zero-shot에서 실행)
    ../_shared/timelens/.venv_recovered/bin/python _lib/self_rollout_replay.py --evaluate
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "artifacts/runs/rollout/deterministic/pilot/900"


def tiou(a, b):
    if a is None or b is None:
        return 0.0
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0])) / (max(a[1], b[1]) - min(a[0], b[0]))


def interval(path):
    p = path["parsed"]
    if path["stopped_on_eos"] and p and p["positive"]:
        return p["start"], p["end"]
    return None


def normalize(values):
    total = math.fsum(values)
    if not math.isfinite(total) or total <= 0:
        raise ValueError("Invalid probability mass")
    return tuple(v / total for v in values)


@dataclass(frozen=True)
class Fork:
    prefix: tuple[int, ...]
    actions: tuple[int, ...]
    paths: tuple[int, ...]  # zero-based positions in the original candidate list
    rewards: tuple[float, ...]
    reference: tuple[float, ...]
    target: tuple[float, ...]


def build_targets(paths, greedy_nodes, beta=0.1):
    """GT-free. All unique valid intervals vote. Only direct greedy children get action credit.

    greedy_nodes[j] is the saved token distribution before greedy token j.
    The frozen reward depends on the entire collected pool. Neither it nor the
    suffix may be used as an input feature for a single-pass actor.
    """
    if not math.isfinite(beta) or beta <= 0:
        raise ValueError("beta must be positive and finite")
    spans = [interval(c) for c in paths]
    unique = tuple(dict.fromkeys(x for x in spans if x is not None))
    if not unique or spans[0] is None:
        return ()
    consensus = {x: math.fsum(tiou(x, y) for y in unique) / len(unique) for x in unique}
    groups = defaultdict(list)
    greedy = paths[0]["ids"]
    for i, c in enumerate(paths[1:], 1):
        b = c["branch"]
        if b["parent"] != 1 or spans[i] is None or spans[i] == spans[0]:
            continue
        j = b["position"]
        if (c["ids"][:j] != greedy[:j] or b["forced_prefix_ids"] != c["ids"][:j+1]
                or greedy[j] != b["original_token"] or c["ids"][j] != b["forced_token"]
                or c["ids"][j] == greedy[j]):
            raise ValueError("Inconsistent direct branch")
        groups[j].append(i)

    forks = []
    for j, children in sorted(groups.items()):
        node = greedy_nodes[j]
        ids = (0, *children)
        actions = tuple(paths[i]["ids"][j] for i in ids)
        if node["prefix_ids"] != greedy[:j] or len(set(actions)) != len(actions):
            raise ValueError("Prefix mismatch or duplicate action")
        observed = {z["id"]: z["probability"] for z in node["observed"]}
        probs = tuple(observed[a] for a in actions)
        if not all(math.isfinite(p) and p > 0 for p in probs) or probs[0] < max(probs):
            raise ValueError("Invalid greedy distribution")
        for i, p in zip(children, probs[1:]):
            if not math.isclose(paths[i]["branch"]["raw_probability"], p, rel_tol=1e-5, abs_tol=1e-8):
                raise ValueError("Mismatch between branch and saved distribution")
        reference = normalize(probs)
        rewards = tuple(consensus[spans[i]] for i in ids)
        best = max(rewards)
        target = normalize([p * math.exp((r - best) / beta) for p, r in zip(reference, rewards)])
        forks.append(Fork(tuple(greedy[:j]), actions, ids, rewards, reference, target))
    return tuple(forks)


def replay(paths, forks):
    # Use only the first changed action, followed by its saved greedy completion.
    pick = 0
    for f in forks:
        # Keep the earlier path (greedy first) for ties within FP32 precision.
        peak = max(f.target)
        best = next(i for i, prob in enumerate(f.target) if peak - prob <= 1e-7)
        if best:
            pick = f.paths[best]
            break
    spans = [interval(c) for c in paths]
    valid = [i for i, x in enumerate(spans) if x is not None]
    # Match the original K=4 medoid, including its tie-break and path multiplicity.
    medoid = max(valid, key=lambda i: (sum(tiou(spans[i], spans[j]) for j in valid),
                                       paths[i]["log_probability"], -i), default=0)
    return pick, medoid


def frozen_cohort():
    meta = json.loads((RUN / "metadata/cohort_reference.json").read_bytes())
    canonical = ROOT / "artifacts/common/cohorts" / Path(meta["cohort_path"]).parents[1].name
    cohort = (canonical / "pilot_900/samples.json").read_bytes()
    if hashlib.sha256(cohort).hexdigest() != meta["cohort_sha256"]:
        raise ValueError("Frozen cohort hash mismatch")
    return json.loads(cohort), meta["queries"]


def records(beta, costs=None):
    cohort, count = frozen_cohort()
    keys = [x["sample_key"] for x in cohort]
    if len(keys) != len(set(keys)) or len(keys) != count:
        raise ValueError("Invalid cohort size or duplicate key")
    # Sorting only sets a reproducible bootstrap order. The cohort is never changed.
    for key in sorted(keys):
        data = (RUN / "rollouts" / (key + ".json")).read_bytes()
        record = json.loads(data)
        tr = json.loads((RUN / "token_traces" / key / "index.json").read_bytes())
        if (tr["sample_key"] != key or record["sample"]["sample_key"] != key
                or tr["input_hashes"] != record["input_hashes"] or not tr["validation"]["passed"]
                or tr["raw_record_sha256"] != hashlib.sha256(data).hexdigest()):
            raise ValueError(f"Trace provenance mismatch for {key}")
        paths = record["result"]["candidates"][:4]
        if costs is not None:
            costs[0] += paths[0]["decoder_tokens"]
            costs[1] += paths[-1]["decoder_tokens"]
        nodes = [tr["nodes"][node] for node in tr["candidates"]["1"]["nodes"]]
        forks = build_targets(paths, nodes, beta)
        pick, medoid = replay(paths, forks)
        yield key, tuple(map(interval, paths)), forks, pick, medoid


def evaluate(rows):
    """Retrospective only. Load GT after every choice is fixed."""
    import numpy as np

    samples, _ = frozen_cohort()
    cohort = {r["sample_key"]: r for r in samples}
    clusters = defaultdict(lambda: defaultdict(list))
    quality, signs = [], Counter()
    for key, spans, forks, pick, medoid in rows:
        sample = cohort[key]
        clusters[sample["dataset"]][sample["video_path"]].append(len(quality))
        gt = sample["span"][0]
        z = [tiou(x, gt) for x in spans]
        direct = {0}
        for f in forks:
            direct.update(f.paths)
            for i, r in zip(f.paths[1:], f.rewards[1:]):
                if r - f.rewards[0] > 1e-10:
                    delta = z[i] - z[0]
                    signs["win" if delta > 1e-10 else "loss" if delta < -1e-10 else "tie"] += 1
        quality.append([z[0], z[medoid], z[pick], max(z[i] for i in direct), max(z)])
    y = np.asarray(quality)
    names = ["greedy", "medoid", "KL first switch", "direct oracle", "pool oracle"]
    print("positive reward difference vs greedy, path counts", dict(signs))
    print("queries", len(rows), "videos", sum(map(len, clusters.values())))
    for name, z in zip(names, y.T):
        print(name, "mIoU and R@.3/.5/.7", np.round([z.mean(), *[(z >= a).mean() for a in (.3, .5, .7)]], 6))
    g, m, chosen = y[:, :3].T
    diff = chosen - g
    print("IoU win / loss / tie on switches",
          (diff > 1e-10).sum(), (diff < -1e-10).sum(),
          sum(pick != 0 and abs(d) <= 1e-10 for (_, _, _, pick, _), d in zip(rows, diff)))
    print("R@.5 recovered / lost", ((g < .5) & (chosen >= .5)).sum(), ((g >= .5) & (chosen < .5)).sum())
    # Sample whole videos with replacement within each dataset. Fix dataset weights.
    delta = np.column_stack((chosen - g, chosen - m))
    rng = np.random.default_rng(42)
    draws = np.zeros((5000, 2))
    for _, groups in sorted(clusters.items()):
        sizes = np.array([len(indices) for indices in groups.values()])
        sums = np.array([delta[indices].sum(axis=0) for indices in groups.values()])
        ids = rng.integers(len(groups), size=(len(draws), len(groups)))
        draws += sizes.sum() / len(y) * sums[ids].sum(axis=1) / sizes[ids].sum(axis=1)[:, None]
    for label, point, ci in zip(["greedy", "medoid"], delta.mean(axis=0), np.percentile(draws, [2.5, 97.5], axis=0).T):
        print(f"KL vs {label}, delta mIoU pp and 95% CI", np.round([point * 100, *ci * 100], 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", action="store_true", help="Freeze all decisions, then score against GT")
    parser.add_argument("--beta", type=float, default=0.1, help="KL coefficient in reward units")
    args = parser.parse_args()
    costs = [0, 0]
    rows = list(records(args.beta, costs))
    print("pilot queries", len(rows), "beta", args.beta, "paths", sum(len(r[1]) for r in rows))
    print("forks", sum(len(r[2]) for r in rows), "direct alternatives", sum(len(f.actions)-1 for r in rows for f in r[2]))
    print("queries with reward contrast", sum(any(max(f.rewards)-min(f.rewards) > 1e-10 for f in r[2]) for r in rows))
    print("changed paths", sum(r[3] != 0 for r in rows))
    print("mean decoder inputs, greedy / K=4", *[
        round(total / len(rows), 3) for total in costs
    ])
    if args.evaluate:
        evaluate(rows)


if __name__ == "__main__":
    main()
