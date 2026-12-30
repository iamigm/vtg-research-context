"""Read a rollout store on CPU and give equal weight to each query in a group.

This is strictly post-inference. IoU uses raw seconds without clipping, sorting,
or rounding. Only readable pairs enter the three bins. Their masses sum to the
resolved probability at the precision recorded in the store.
"""
from __future__ import annotations

import argparse
import json
import math
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from . import DATASETS, STORE, csv_read, csv_write, iter_trees, pair_distribution

BINS = ("iou_ge_0.7", "iou_ge_0.3_lt_0.7", "iou_lt_0.3")
TOTALS = ("resolved", "unresolved", "invalid", "rounding_excess")


@lru_cache(maxsize=16384)
def _decimal(value):
    return Decimal(str(value))


def _iou_level(span, gt):
    """Return the largest passed threshold in tenths, or zero."""
    if span is None:
        return 0
    start, end = map(_decimal, span)
    if end <= start:
        return 0
    intersection = min(end, gt[1]) - max(start, gt[0])
    if intersection <= 0:
        return 0
    union = max(end, gt[1]) - min(start, gt[0])
    # Compare decimal products directly so (0.8 - 0.1) / 1 lands in >= 0.7.
    for threshold in (7, 5, 3):
        if 10 * intersection >= threshold * union:
            return threshold
    return 0


def _query(row, tree):
    key = row["sample_key"]
    gt = json.loads(row["gt"], parse_float=Decimal, parse_int=Decimal)
    if len(gt) != 2 or gt[1] <= gt[0]:
        raise ValueError(f"Bad GT for {key}")
    greedy = json.loads(row["greedy_span"], parse_float=Decimal, parse_int=Decimal)
    correct = _iou_level(greedy, gt) >= 5
    dist = pair_distribution(tree)
    bins = [[], [], []]
    for pair, mass in dist["pairs"].items():
        if not math.isfinite(mass) or mass < 0:
            raise ValueError(f"Bad mass for {key} {pair}")
        level = _iou_level(pair, gt)
        bins[0 if level >= 7 else 1 if level >= 3 else 2].append(mass)
    masses = dict(zip(BINS, map(math.fsum, bins)))
    for field in TOTALS:
        if not math.isclose(dist[field], float(row[field]), abs_tol=1e-10, rel_tol=0):
            raise ValueError(f"Tree disagrees with queries.csv for {key} {field}")
        masses[field] = dist[field]
    resolved = math.fsum(masses[b] for b in BINS)
    total = resolved + dist["unresolved"] + dist["invalid"]
    if not (math.isclose(resolved, dist["resolved"], abs_tol=1e-10, rel_tol=0)
            and math.isclose(total, 1 + dist["rounding_excess"], abs_tol=1e-9, rel_tol=0)):
        raise ValueError(f"Probability partition failed for {key}")
    return correct, masses


def example(store, output):
    """Verify query coverage and write mean native probabilities by greedy IoU."""
    store, output = Path(store), Path(output)
    rows = csv_read(store / "queries.csv")
    index = {row["sample_key"]: row for row in rows}
    expected = json.loads((store / "input.json").read_text())["queries"]
    if not rows or len(index) != len(rows) or len(rows) != expected:
        raise ValueError("Duplicate, missing or unexpected queries in queries.csv")
    groups = {True: [], False: []}
    for dataset in DATASETS:
        count = 0
        for key, tree in iter_trees(store, dataset):
            row = index.pop(key, None)
            if row is None or row["dataset"] != dataset:
                raise ValueError(f"Duplicate, misplaced or unexpected tree for {key}")
            correct, masses = _query(row, tree)
            groups[correct].append(masses)
            count += 1
        if expected == 900 and count != 300:
            raise ValueError(f"Expected 300 queries for {dataset}, found {count}")
    if index or sum(map(len, groups.values())) != expected:
        raise ValueError(f"Incomplete tree store, {len(index)} queries missing")
    result = []
    for correct, group in groups.items():
        label = "correct (IoU >= 0.5)" if correct else "wrong (IoU < 0.5)"
        out = {"greedy": label, "n": len(group)}
        for field in BINS + TOTALS:
            out[field] = math.fsum(r[field] for r in group) / len(group) if group else None
        result.append(out)
    output.parent.mkdir(parents=True, exist_ok=True)
    csv_write(output, result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python -m rollout_tree.example", description=__doc__)
    parser.add_argument("--store", type=Path, default=STORE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(example(args.store, args.output), indent=2, allow_nan=False))
