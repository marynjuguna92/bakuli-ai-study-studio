"""Run representative Bakuli learning workflows against the local app and real MCP tools."""
import asyncio
import json
import time
from scripts.offline import isolated_app

import httpx

CASES = [
    ("01", "Explain retrieval", "A retriever finds relevant passages in a collection. A language model uses the passages as context.", "How does a retriever find passages?", "explain", None),
    ("02", "Explain spaced practice", "Spaced practice distributes study sessions over time. Spaced practice can help learners retain information.", "How does spaced practice distribute sessions?", "explain", None),
    ("03", "Explain osmosis", "Osmosis is the movement of water across a selectively permeable membrane. Osmosis responds to differences in water concentration.", "What is osmosis?", "explain", None),
    ("04", "Plan revision", "Retrieval practice asks learners to recall information. Retrieval practice can reveal gaps in understanding.", "How does retrieval practice reveal gaps?", "plan", None),
    ("05", "Practice correct", "A retriever finds relevant passages in a collection. A language model uses passages as context.", "How does a retriever find passages?", "practice", "correct"),
    ("06", "Practice incorrect", "Spaced practice distributes study sessions over time. Spaced practice can help learners retain information.", "How does spaced practice distribute sessions?", "practice", "incorrect"),
    ("07", "Practice osmosis", "Osmosis is the movement of water across a selectively permeable membrane. Osmosis responds to differences in water concentration.", "What is osmosis?", "practice", "correct"),
    ("08", "Unrelated question", "A retriever finds relevant passages in a collection. A language model uses passages as context.", "Photosynthesis", "explain", "no_evidence"),
    ("09", "Active recall", "Retrieval practice asks learners to recall information. Retrieval practice can reveal gaps in understanding.", "How does retrieval practice reveal gaps?", "recall", None),
    ("10", "Plan with prior progress", "Spaced practice distributes study sessions over time. Spaced practice can help learners retain information.", "How does spaced practice distribute sessions?", "plan", "prior"),
]

async def run(app):
    results = []
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local", timeout=120) as client:
        for ident, name, source, question, goal, variant in CASES:
            start = time.perf_counter()
            checks = {}
            detail = ""
            try:
                material = await client.post("/api/materials/restore", json={"title": name, "text": source})
                material.raise_for_status()
                mid = material.json()["material_id"]
                if goal == "recall":
                    response = await client.post("/api/recall/start", json={"material_id": mid, "question": question})
                    checks["recall_started"] = response.status_code == 200 and bool(response.json().get("recall_id"))
                    if checks["recall_started"]:
                        answer = await client.post("/api/recall/answer", json={"recall_id": response.json()["recall_id"], "answer": "Retrieval practice asks learners to recall information."})
                        checks["ungraded_fallback_with_evidence"] = answer.status_code == 200 and answer.json().get("verdict") == "Self-review" and bool(answer.json().get("ideas"))
                else:
                    payload = {"material_id": mid, "question": question, "goal": goal}
                    if variant == "prior":
                        payload.update(prior_attempts=4, prior_correct=1)
                    response = await client.post("/api/learn", json=payload)
                    if variant == "no_evidence":
                        checks["no_unsupported_answer"] = response.status_code == 400
                    else:
                        checks["request_completed"] = response.status_code == 200
                        if checks["request_completed"]:
                            body = response.json()
                            checks["source_returned"] = bool(body.get("sources"))
                            checks["explanation_present"] = bool(body.get("explanation"))
                            checks["retrieval_tool_used"] = any(e.get("tool") == "retrieve_passages" for e in body.get("events", []))
                            if goal == "plan":
                                checks["recommendation_present"] = bool(body.get("next_activity"))
                                checks["recommendation_tool_used"] = any(e.get("tool") == "recommend_activity" for e in body.get("events", []))
                            if goal == "practice":
                                quiz = body.get("quiz") or {}
                                options = quiz.get("options", [])
                                checks["assessment_generated"] = len(options) == 3
                                checks["assessment_tool_used"] = any(e.get("tool") == "generate_assessment" for e in body.get("events", []))
                                if options:
                                    first = source.split(". ")[0].rstrip(".") + "."
                                    correct_index = next((i for i, option in enumerate(options) if option == first), None)
                                    checks["supported_option_present"] = correct_index is not None
                                    if correct_index is not None:
                                        index = correct_index if variant == "correct" else (correct_index + 1) % len(options)
                                        answer = await client.post("/api/answer", json={"lesson_id": body["lesson_id"], "answer": index})
                                        checks["answer_completed"] = answer.status_code == 200
                                        if answer.status_code == 200:
                                            result = answer.json()
                                            checks["feedback_matches"] = result.get("correct") is (variant == "correct")
                                            checks["next_activity_present"] = bool(result.get("next_activity"))
                                            if variant == "incorrect":
                                                checks["review_retrieved"] = sum(e.get("tool") == "retrieve_passages" for e in result.get("events", [])) >= 2
            except Exception as exc:
                detail = f"{type(exc).__name__}: {exc}"
            passed = bool(checks) and all(checks.values()) and not detail
            results.append({"id": ident, "task": name, "pass": passed, "checks": checks, "error": detail, "seconds": round(time.perf_counter() - start, 2)})
    passed = sum(r["pass"] for r in results)
    print(json.dumps({"passed": passed, "total": len(results), "task_pass_rate_percent": round(100 * passed / len(results), 1), "scope": "Local app with stdio MCP" + "; synthetic study excerpts; source-based workflow checks", "results": results}, indent=2))

    return passed == len(results)


if __name__ == "__main__":
    with isolated_app() as app:
        raise SystemExit(0 if asyncio.run(run(app)) else 1)
