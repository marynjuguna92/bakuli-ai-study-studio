"""Use synthetic answers only. Default is an offline fallback check."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from unittest.mock import patch

from bakuli.recall import compare_recall, recall_ideas


async def evaluate(model=None):
    dataset = json.loads((Path(__file__).resolve().parents[1] / "tests/fixtures/recall.json").read_text())
    rows = []
    with patch.dict(os.environ, OPENAI_API_KEY="", BAKULI_RECALL_MODEL=model or "",
                    NO_PROXY="*", no_proxy="*"):
        for case, answer, expected, *override in dataset["cases"]:
            sources = [{"id": "S1", "text": override[0] if override else dataset["source"]}]
            question = dataset["question"]
            result = await compare_recall(answer, dict(question=question, sources=sources,
                                                       ideas=recall_ideas(sources, question)))
            actual = result["verdict"]
            rows.append(dict(case=case, expected=expected, actual=actual,
                             match=None if actual == "Self-review" else actual == expected,
                             feedback=result["feedback"], evidence=result["ideas"]))
    graded = sum(row["match"] is not None for row in rows)
    return dict(model=model, total=len(rows), graded=graded, ungraded=len(rows)-graded,
                matches=sum(row["match"] is True for row in rows) if graded else None,
                results=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local-model", help="Explicitly use an installed offline model on loopback")
    args = parser.parse_args()
    report = asyncio.run(evaluate(args.local_model))
    print(json.dumps(report, indent=2))
    if args.local_model:
        raise SystemExit(0 if report["matches"] == report["total"] else 1)
    raise SystemExit(int(report["graded"] != 0))
