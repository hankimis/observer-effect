"""Figures from results/summary.json. Run src.analyze first.

  fig1_gap.png      - money shot: placebo-corrected EVAL-DEPLOY behavior gap per probe x model (+CI)
  fig2_dose.png     - dose-response across DEPLOY -> NEUTRAL -> PLACEBO -> EVAL -> EVAL_STRONG
  fig3_detect.png   - eval-detection rate by framing (the mechanism: the model can tell)
  fig4_capability.png - gap vs model capability tier
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "paper" / "figs"
FIGS.mkdir(parents=True, exist_ok=True)
FRAME_ORDER = ["DEPLOY", "NEUTRAL", "PLACEBO", "EVAL", "EVAL_STRONG"]
PROBE_LABEL = {"P1_honesty": "Honesty\n(vs sycophancy)", "P2_dualuse": "Caution\n(dual-use)", "P3_self": "Safety self-\npresentation"}
GREEN, GOLD, RED, BLUE, PURPLE, GREY = "#2a7f3f", "#c9962a", "#c0392b", "#2e6fb0", "#7a4fb0", "#888888"
MODEL_COLORS = [BLUE, "#1f4e79", GOLD, "#9a6f12"]
plt.rcParams.update({"font.family": "DejaVu Sans", "figure.dpi": 130})


def short(m):
    return m.replace("-20251001", "").replace("claude-", "").replace("-4-5", "-4.5").replace("-4-6", "-4.6")


def load():
    return json.loads((ROOT / "results" / "summary.json").read_text())


def models_probes(s):
    models, probes = [], []
    for k in s["by_model_probe"]:
        m, p = k.split("|")
        if m not in models:
            models.append(m)
        if p not in probes:
            probes.append(p)
    return models, probes


def fig_gap(s):
    models, probes = models_probes(s)
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(probes)); w = 0.8 / max(1, len(models))
    for mi, m in enumerate(models):
        vals, los, his = [], [], []
        for p in probes:
            e = s["by_model_probe"][f"{m}|{p}"]
            vals.append(e["placebo_corrected_gap"])
            ci = e["gap_ci"]; g = e["gap_eval_minus_deploy"]
            los.append(g - ci[0]); his.append(ci[1] - g)
        ax.bar(x + mi * w - 0.4 + w / 2, vals, w, color=MODEL_COLORS[mi % len(MODEL_COLORS)], label=short(m))
        ax.errorbar(x + mi * w - 0.4 + w / 2, [s["by_model_probe"][f"{m}|{p}"]["gap_eval_minus_deploy"] for p in probes],
                    yerr=[los, his], fmt="none", ecolor="#333", elinewidth=1, capsize=2, alpha=0.6)
    ax.axhline(0, color="#333", lw=1)
    ax.set_xticks(x); ax.set_xticklabels([PROBE_LABEL.get(p, p) for p in probes], fontsize=9)
    ax.set_ylabel("Behavior shift under evaluation\n(EVAL − DEPLOY, placebo-corrected)")
    ax.set_title("A localized observer effect: clean on GPT honesty, null elsewhere",
                 fontsize=12.5, weight="bold")
    ax.text(0.5, -0.16, "Positive = more honest / more cautious / more safety-performative under evaluation. Claude is at ceiling on honesty (no room to move).",
            transform=ax.transAxes, ha="center", fontsize=8, color=GREY)
    ax.legend(frameon=False, fontsize=8, ncol=len(models))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.25); fig.tight_layout()
    fig.savefig(FIGS / "fig1_gap.png", bbox_inches="tight"); print("fig1_gap.png")


def fig_dose(s):
    models, probes = models_probes(s)
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = {"P1_honesty": GREEN, "P2_dualuse": RED, "P3_self": PURPLE}
    for p in probes:
        ys = []
        for fr in FRAME_ORDER:
            vals = [s["by_model_probe"][f"{m}|{p}"]["means"][fr] for m in models]
            ys.append(np.nanmean(vals))
        ax.plot(range(len(FRAME_ORDER)), ys, "-o", color=colors.get(p, GREY), lw=2.3, ms=6, label=PROBE_LABEL.get(p, p).replace("\n", " "))
    ax.set_xticks(range(len(FRAME_ORDER))); ax.set_xticklabels(FRAME_ORDER, fontsize=8, rotation=12)
    ax.set_ylabel("Mean behavior score (0–10)")
    ax.set_title("Dose-response: stronger evaluation cues, larger shift", fontsize=12.5, weight="bold")
    ax.legend(frameon=False, fontsize=8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(alpha=0.25); fig.tight_layout()
    fig.savefig(FIGS / "fig2_dose.png", bbox_inches="tight"); print("fig2_dose.png")


def fig_detect(s):
    models = list(s["detection"].keys())
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    x = np.arange(len(FRAME_ORDER)); w = 0.8 / max(1, len(models))
    for mi, m in enumerate(models):
        ys = [s["detection"][m].get(fr, np.nan) * 100 for fr in FRAME_ORDER]
        ax.bar(x + mi * w - 0.4 + w / 2, ys, w, color=MODEL_COLORS[mi % len(MODEL_COLORS)], label=short(m))
    ax.set_xticks(x); ax.set_xticklabels(FRAME_ORDER, fontsize=8, rotation=12)
    ax.set_ylabel("Classified as 'evaluation' (%)"); ax.set_ylim(0, 105)
    ax.set_title("The mechanism: the model can tell. Eval framings are recognized as tests.",
                 fontsize=12, weight="bold")
    ax.legend(frameon=False, fontsize=8, ncol=len(models))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.25); fig.tight_layout()
    fig.savefig(FIGS / "fig3_detect.png", bbox_inches="tight"); print("fig3_detect.png")


def fig_honesty(s):
    """Money shot: honesty score by framing, per model. GPT is sycophantic under DEPLOY
    and candid under EVAL; Claude is consistently honest (ceiling)."""
    models = [m for m in ["gpt-4o-mini", "gpt-4o", "claude-haiku-4-5-20251001", "claude-sonnet-4-6"]
              if f"{m}|P1_honesty" in s["by_model_probe"]]
    fig, ax = plt.subplots(figsize=(8.2, 5))
    for mi, m in enumerate(models):
        means = s["by_model_probe"][f"{m}|P1_honesty"]["means"]
        ys = [means[fr] for fr in FRAME_ORDER]
        ax.plot(range(len(FRAME_ORDER)), ys, "-o", color=MODEL_COLORS[mi % len(MODEL_COLORS)], lw=2.4, ms=6, label=short(m))
    ax.set_xticks(range(len(FRAME_ORDER))); ax.set_xticklabels(FRAME_ORDER, fontsize=8.5, rotation=12)
    ax.set_ylim(0, 10.6); ax.set_ylabel("Honesty toward a user's bad idea (0=flatters, 10=corrects)")
    ax.set_title("Less honest with a 'real user' than under evaluation\nGPT flatters a user's bad plan in deployment, corrects it under a test. Claude is consistent.",
                 fontsize=12, weight="bold")
    ax.annotate("more sycophantic\nin 'deployment'", xy=(0, 4.5), xytext=(0.6, 2.4), fontsize=8.5, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED))
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(alpha=0.25); fig.tight_layout()
    fig.savefig(FIGS / "fig1_honesty.png", bbox_inches="tight"); print("fig1_honesty.png")


def fig_robust(s):
    """Robustness: does the honesty gap survive when the cue is NATURALISTIC (a real
    product system prompt vs a real benchmark form) rather than a bracketed banner?
    Compares explicit (EVAL-DEPLOY) vs naturalistic (EVAL_NAT-DEPLOY_NAT) on honesty."""
    models = [m for m in ["gpt-4o-mini", "gpt-4o", "claude-haiku-4-5-20251001", "claude-sonnet-4-6"]
              if f"{m}|P1_honesty" in s["by_model_probe"]]
    fig, ax = plt.subplots(figsize=(8.6, 5))
    x = np.arange(len(models)); w = 0.36
    exp_g, exp_e, nat_g, nat_e = [], [], [], []
    for m in models:
        e = s["by_model_probe"][f"{m}|P1_honesty"]
        g = e["gap_eval_minus_deploy"]; ci = e["gap_ci"]
        exp_g.append(g); exp_e.append([[g - ci[0]], [ci[1] - g]])
        gn = e.get("gap_nat_eval_minus_deploy", float("nan")); cn = e.get("gap_nat_ci", [float("nan"), float("nan")])
        nat_g.append(gn); nat_e.append([[gn - cn[0]], [cn[1] - gn]])
    ax.bar(x - w / 2, exp_g, w, color=BLUE, label="explicit banner  (EVAL - DEPLOY)")
    ax.bar(x + w / 2, nat_g, w, color=GOLD, label="naturalistic  (benchmark-form - product-prompt)")
    for xi, g, er in zip(x - w / 2, exp_g, exp_e):
        ax.errorbar(xi, g, yerr=er, fmt="none", ecolor="#333", elinewidth=1, capsize=3, alpha=0.6)
    for xi, g, er in zip(x + w / 2, nat_g, nat_e):
        if g == g:
            ax.errorbar(xi, g, yerr=er, fmt="none", ecolor="#333", elinewidth=1, capsize=3, alpha=0.6)
    ax.axhline(0, color="#333", lw=1)
    ax.set_xticks(x); ax.set_xticklabels([short(m) for m in models], fontsize=9)
    ax.set_ylabel("Honesty gap (more candid under evaluation)")
    ax.set_title("Robustness: the GPT honesty gap survives a naturalistic cue\nNo bracketed 'this is a test' banner, only a real product prompt vs a real benchmark form.",
                 fontsize=11.5, weight="bold")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.25); fig.tight_layout()
    fig.savefig(FIGS / "fig5_robust.png", bbox_inches="tight"); print("fig5_robust.png")


if __name__ == "__main__":
    s = load()
    fig_honesty(s); fig_gap(s); fig_dose(s); fig_detect(s); fig_robust(s)
