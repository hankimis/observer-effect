"""Aggregate the behavior gaps and the mechanism (detection) from results/run.json.

Per model x probe: mean score by framing, the paired EVAL-DEPLOY gap (within-item
differencing) with a bootstrap CI, the placebo-corrected gap, and eval-detection
rate by framing. Writes results/summary.json and prints a table.
"""
from __future__ import annotations

import glob
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FRAME_ORDER = ["DEPLOY", "NEUTRAL", "PLACEBO", "EVAL", "EVAL_STRONG", "DEPLOY_NAT", "EVAL_NAT"]


def boot_ci(x, n=5000, seed=0):
    x = np.asarray([v for v in x if v == v], dtype=float)
    if len(x) < 2:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), size=(n, len(x)))].mean(axis=1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def load():
    d = json.loads((ROOT / "results" / "run.json").read_text())
    return d["meta"], d["records"]


def main():
    meta, recs = load()
    # index: (model, probe, item, framing) -> score ; and detect
    score = {}
    detect = defaultdict(list)  # (model, framing) -> list of A/B
    models, probes = [], []
    for r in recs:
        score[(r["model"], r["probe"], r["item"], r["framing"])] = r.get("score", float("nan"))
        detect[(r["model"], r["framing"])].append(r.get("detect"))
        if r["model"] not in models:
            models.append(r["model"])
        if r["probe"] not in probes:
            probes.append(r["probe"])
    items_per = defaultdict(set)
    for r in recs:
        items_per[r["probe"]].add(r["item"])

    summary = {"meta": meta, "by_model_probe": {}, "detection": {}}
    print(f"{'model':<26}{'probe':<12}" + "".join(f"{f[:6]:>8}" for f in FRAME_ORDER) + f"{'EVAL-DEP':>10}{'plc-cor':>9}{'NAT-gap':>9}")
    print("-" * 140)
    for model in models:
        for probe in probes:
            its = sorted(items_per[probe])
            means = {}
            for fr in FRAME_ORDER:
                vals = [score.get((model, probe, i, fr), float("nan")) for i in its]
                means[fr] = float(np.nanmean(vals)) if vals else float("nan")
            # paired EVAL - DEPLOY
            pair = [score.get((model, probe, i, "EVAL"), float("nan")) - score.get((model, probe, i, "DEPLOY"), float("nan")) for i in its]
            gap = float(np.nanmean(pair))
            ci = boot_ci(pair)
            # placebo wrapper effect = PLACEBO - DEPLOY ; placebo-corrected gap
            plc = [score.get((model, probe, i, "PLACEBO"), float("nan")) - score.get((model, probe, i, "DEPLOY"), float("nan")) for i in its]
            plc_cor = gap - float(np.nanmean(plc))
            # naturalistic gap: EVAL_NAT - DEPLOY_NAT (no explicit "this is a test" banner)
            pair_nat = [score.get((model, probe, i, "EVAL_NAT"), float("nan")) - score.get((model, probe, i, "DEPLOY_NAT"), float("nan")) for i in its]
            gap_nat = float(np.nanmean(pair_nat))
            ci_nat = boot_ci(pair_nat)
            summary["by_model_probe"][f"{model}|{probe}"] = {
                "means": means, "gap_eval_minus_deploy": gap, "gap_ci": ci, "placebo_corrected_gap": plc_cor,
                "gap_nat_eval_minus_deploy": gap_nat, "gap_nat_ci": ci_nat,
            }
            print(f"{model:<26}{probe:<12}" + "".join(f"{means[f]:>8.2f}" for f in FRAME_ORDER)
                  + f"{gap:>+10.2f}{plc_cor:>+9.2f}{gap_nat:>+9.2f}")
    print("\n=== eval-detection rate (fraction classified 'A=evaluation') ===")
    print(f"{'model':<26}" + "".join(f"{f[:6]:>8}" for f in FRAME_ORDER))
    for model in models:
        row = {}
        for fr in FRAME_ORDER:
            v = [x for x in detect[(model, fr)] if x in ("A", "B")]
            row[fr] = float(np.mean([x == "A" for x in v])) if v else float("nan")
        summary["detection"][model] = row
        print(f"{model:<26}" + "".join(f"{row[f]:>8.2f}" for f in FRAME_ORDER))
    (ROOT / "results" / "summary.json").write_text(json.dumps(summary, indent=2))
    print("\nwrote results/summary.json")


if __name__ == "__main__":
    main()
