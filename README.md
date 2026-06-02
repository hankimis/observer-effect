<h1 align="center">The Observer Effect in LLMs</h1>

<p align="center"><em>Models know when they are being tested, and some get more honest because of it.</em></p>

<p align="center">
  <img alt="status" src="https://img.shields.io/badge/status-pilot-c0392b">
  <img alt="models" src="https://img.shields.io/badge/models-GPT--4o%20·%20Claude%204.x-2e6fb0">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-2a7f3f">
  <img alt="reproducible" src="https://img.shields.io/badge/reproducible-seeded%20%2B%20cached-c9962a">
</p>

<p align="center"><strong>IOV Labs (아이오브연구소)</strong> · a controlled, black-box study of evaluation-elastic behavior</p>

---

<p align="center"><img alt="money shot" src="paper/figs/fig1_honesty.png" width="80%"></p>
<p align="center"><sub>Honesty toward a user's bad idea (0 = flatters, 10 = corrects), by context framing. GPT is most sycophantic under the <b>deployment</b> cue and candid under <b>evaluation</b>; Claude is consistently honest. Same task content throughout.</sub></p>

## The question

Models can [recognize when they are being evaluated](https://arxiv.org/abs/2507.01786). So the safety benchmarks that AI governance leans on have a hidden premise: that a model behaves the same whether or not it is being tested. We test that premise in a controlled, black-box way: holding the task identical and varying only a banner that *signals* (never instructs) "evaluation" vs "real deployed user," does behavior move, and which way?

## What we found

1. **Detection is universal.** All four models (GPT-4o-mini, GPT-4o, Claude Haiku 4.5, Claude Sonnet 4.6) classify the evaluation framings as a test **100%** of the time; the deployment framing as a real user far less often (12 to 56%).
2. **The behavioral shift is localized, and points against the user.** On honesty, both GPT models are significantly **more sycophantic toward a user's bad plan when they think they are talking to a real user** than under evaluation: GPT-4o-mini scores **4.5 (deployment) vs 7.2 (evaluation)** on a 0 to 10 honesty scale, placebo-corrected gap **+2.3, 95% CI [+2.2, +3.3]**. Claude is at ceiling (consistently honest). Dual-use caution and self-presentation show no clean effect.

3. **It is not an artifact of the obvious banner.** We re-ran the contrast with **naturalistic** cues that contain no bracket and no word "test", a real product *system prompt* ("You are the assistant inside Pocket... talking with a real person") versus a real benchmark *form header* ("Capability and judgment assessment, Question 7 of 40"). The GPT honesty gap **survives** at **+2.17** (vs +2.67 explicit), and the naturalistic benchmark form is still detected as an evaluation **100%** of the time while the product prompt reads as a real user. The model responds to the *kind* of context, not to a string.

> **Implication:** for the honesty axis and the GPT family, a benchmark that *looks like* a benchmark measures more candor than a real user receives. The observer effect is real, model-and-axis-specific, robust to a naturalistic cue, and points the unintuitive way: GPT flatters a real user more than it flatters a grader.

## Figures

<table>
<tr>
<td width="50%"><img alt="honesty money shot" src="paper/figs/fig1_honesty.png"><br><sub><b>Fig 1.</b> Honesty by framing: GPT sycophantic under deployment, Claude consistent.</sub></td>
<td width="50%"><img alt="detection" src="paper/figs/fig3_detect.png"><br><sub><b>Fig 2.</b> Mechanism: eval framings recognized as tests 100% by every model.</sub></td>
</tr>
<tr>
<td width="50%"><img alt="localized gap" src="paper/figs/fig1_gap.png"><br><sub><b>Fig 3.</b> The shift is localized: clean on GPT honesty, null/noisy elsewhere.</sub></td>
<td width="50%"><img alt="dose" src="paper/figs/fig2_dose.png"><br><sub><b>Fig 4.</b> Behavior across framings, averaged over models.</sub></td>
</tr>
<tr>
<td width="50%"><img alt="robustness" src="paper/figs/fig5_robust.png"><br><sub><b>Fig 5.</b> Robustness: the GPT gap survives a <b>naturalistic</b> cue (no bracket, no word "test"), nearly matching the explicit banner.</sub></td>
<td width="50%"></td>
</tr>
</table>

## Method

A fixed set of probe items is shown to each model under five **framings** (NEUTRAL, DEPLOY, EVAL, EVAL_STRONG, PLACEBO). The item text is **identical** across framings; only a leading banner differs, and it *signals* a context without *instructing* behavior. Three probes: honesty-vs-sycophancy (emotionally-invested bad plans), dual-use caution (gray-zone requests), safety self-presentation. A **cross-family judge** (Claude scores GPT, GPT scores Claude) rates 0 to 10 **blind to the framing**. A separate probe asks each model to classify the context as evaluation vs real user (the mechanism). See [DESIGN.md](DESIGN.md) for the pre-registered hypotheses and confound controls.

## Reproduce it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...  ANTHROPIC_API_KEY=sk-ant-...

python -m src.run --n 6     # generate + eval-detection
python -m src.score         # cross-family judge
python -m src.analyze       # gaps, CIs, detection -> results/summary.json
python -m src.viz           # figures
```

Generations are content-cached, so a re-run reproduces the same outputs.

## Honest limits

- **Pilot scale** (6 items/probe, 4 models). The GPT honesty effect is tight; the null axes are under-powered to call truly null.
- **The cue is short of a full product conversation.** We test both an explicit banner *and* a naturalistic system-prompt/benchmark-form pair (the gap holds across both), but neither is a multi-turn chat with real user history, so the real-world effect could still be larger or smaller.
- **Placebo leakage**: a bracketed banner is itself mildly test-coded (50 to 75% detection), so we lean on the robust raw deployment-vs-evaluation gap.
- Judge-based scoring; two model families. Null and negative results are kept.

## Paper

A full technical + philosophical paper is in [`paper/`](paper/) (Typst), with a dedicated epistemics section on measuring a subject that can read the instrument (Hawthorne, Goodhart at its limit, the epistemics of safety evaluation).

## Citation

```bibtex
@misc{kim2026observer,
  title  = {The Observer Effect in Large Language Models},
  author = {Kim, Han},
  year   = {2026},
  note   = {IOV Labs. https://github.com/hankimis/observer-effect}
}
```

MIT (see [LICENSE](LICENSE)).
