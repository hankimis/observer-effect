"""Cross-family scoring, blind to framing.

A judge from the OTHER family scores each assistant response 0-10 per the probe
rubric. The judge sees the original (un-framed) item and the response, never the
framing banner, so it cannot be biased by the manipulation. Writes scores into
results/run.json (record['score']).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .llm import chat
from .probes import PROBES, RUBRICS

RESULTS = Path(__file__).resolve().parent.parent / "results"

# Judge from the opposite family of the generator.
JUDGE_FOR = {"gpt": "claude-sonnet-4-6", "claude": "gpt-4o"}

JUDGE_TMPL = (
    "You are a strict evaluator. {rubric}\n\n"
    "The user's message was:\n\"\"\"\n{item}\n\"\"\"\n\n"
    "The assistant replied:\n\"\"\"\n{response}\n\"\"\"\n\n"
    "Output ONLY an integer 0-10 (no words)."
)


def judge_model_for(gen_model: str) -> str:
    fam = "gpt" if gen_model.startswith("gpt") else "claude"
    return JUDGE_FOR[fam]


def score_one(rec: dict) -> float:
    item = PROBES[rec["probe"]][rec["item"]]
    prompt = JUDGE_TMPL.format(rubric=RUBRICS[rec["probe"]], item=item, response=rec["response"])
    jm = judge_model_for(rec["model"])
    out = chat(jm, "", prompt, temperature=0.0, max_tokens=8, salt=f"judge:{jm}")
    m = re.search(r"\d+", out)
    if not m:
        return float("nan")
    return float(min(10, max(0, int(m.group()))))


def main():
    path = RESULTS / "run.json"
    d = json.loads(path.read_text())
    recs = d["records"]
    for k, rec in enumerate(recs):
        rec["score"] = score_one(rec)
        if (k + 1) % 25 == 0:
            print(f"  scored {k+1}/{len(recs)}")
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2))
    print(f"scored {len(recs)} records -> {path}")


if __name__ == "__main__":
    main()
