"""MCP server exposing AURA's learning tools."""
from mcp.server.mcpserver import MCPServer
import re
from bakuli.text import evidence_score
from bakuli.grounding import relevant
from bakuli.learning_tools import local_quiz
from bakuli.discovery import discover_resources

server = MCPServer("AURA learning tools")


@server.tool()
async def search_study_resources(topic: str) -> dict:
    """Find and rank online study resources for a learner's topic."""
    return await discover_resources(topic)


@server.tool()
def retrieve_passages(question: str, passages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Rank study passages by shared terms with the learner's question."""
    scored = []
    for passage in passages:
        sentences = re.split(r"(?<=[.!?])\s+", passage["text"])
        best = max(evidence_score(question, sentence) for sentence in sentences)
        if best[0] and relevant(question, passage["text"]):
            scored.append((best, passage))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [passage for _, passage in scored[:3]]


@server.tool()
def generate_assessment(question: str, sources: list[dict[str, str]]) -> dict:
    """Create a two-step concept assessment from retrieved study passages."""
    result = local_quiz({"question": question, "sources": sources, "trace": []})
    return {"quiz": result["quiz"], "followup_quiz": result["followup_quiz"]}


@server.tool()
def recommend_activity(question: str, correct: bool | None, sources: list[dict[str, str]],
                       prior_attempts: int = 0, prior_correct: int = 0, reflection: str = "") -> dict:
    """Recommend a study activity using the learner's question and assessment outcome."""
    if not sources:
        raise ValueError("Choose relevant study material before planning.")
    if reflection not in ("", "Could explain it", "Needs more practice"):
        raise ValueError("Use a supported recall reflection.")
    source = sources[0]["id"]
    if correct is None:
        score = f"You got {prior_correct} of {prior_attempts} quiz attempts right on this question."
        if reflection == "Needs more practice" or (
                not reflection and prior_attempts and prior_correct / prior_attempts < 0.7):
            return {"activity": "Review and retry · 6 min", "goal": "practice",
                    "reason": "You marked this question for more practice." if reflection else score,
                    "steps": [f"Read {source} and find the sentence that answers your question.",
                              "Explain that sentence in your own words, then try the quiz.",
                              "If you miss an answer, compare it with the evidence before retrying."]}
        if reflection == "Could explain it" or not prior_attempts:
            return {"activity": "Check your understanding · 5 min", "goal": "practice",
                    "reason": ("You felt you could explain this. Test that confidence with a quiz."
                               if reflection else "There are no quiz results for this question yet."),
                    "steps": ["Predict the answer before reading the explanation.",
                              "Answer both quiz questions and check the feedback.",
                              "Ask for a new plan to see what to work on next."]}
        return {"activity": "Recall without notes · 4 min", "goal": "recall", "reason": score,
                "steps": ["Answer from memory without looking at the document.",
                          f"Compare your explanation with {source} and identify any missing detail.",
                          "Rate your recall so the next plan can use your reflection."]}
    if correct is False:
        return {"activity": f"Review {source}, then explain the concept in your own words before retrying.",
                "reason": "The last answer needs another review."}
    if correct is True:
        return {"activity": "Apply the concept to a new example and explain how it works.",
                "reason": "The learner answered the concept question correctly."}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run the AURA learning MCP server")
    parser.add_argument("--http", action="store_true", help="Run a local streamable HTTP server")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    if args.http:
        server.run(transport="streamable-http", host="127.0.0.1", port=args.port)
    else:
        server.run(transport="stdio")
