"""MCP server exposing AURA's learning tools."""
from mcp.server.mcpserver import MCPServer
from bakuli.text import words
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
    query = words(question)
    ranked = sorted(passages, key=lambda p: len(query & words(p["text"])), reverse=True)
    return [p for p in ranked if query & words(p["text"])][:3]


@server.tool()
def generate_assessment(question: str, sources: list[dict[str, str]]) -> dict:
    """Create a two-step concept assessment from retrieved study passages."""
    result = local_quiz({"question": question, "sources": sources, "trace": []})
    return {"quiz": result["quiz"], "followup_quiz": result["followup_quiz"]}


@server.tool()
def recommend_activity(question: str, correct: bool | None, sources: list[dict[str, str]],
                       prior_attempts: int = 0, prior_correct: int = 0) -> dict:
    """Recommend a study activity using the learner's question and assessment outcome."""
    source = sources[0]["id"] if sources else "the study material"
    if correct is None and prior_attempts:
        if prior_correct / prior_attempts < 0.7:
            return {"activity": f"Review {source}, then explain the concept in your own words.",
                    "reason": f"You answered {prior_correct} of {prior_attempts} earlier questions correctly."}
        return {"activity": "Apply the concept to a new example and explain how it works.",
                "reason": f"You answered {prior_correct} of {prior_attempts} earlier questions correctly."}
    if correct is False:
        return {"activity": f"Review {source}, then explain the concept in your own words before retrying.",
                "reason": "The last answer needs another review."}
    if correct is True:
        return {"activity": "Apply the concept to a new example and explain how it works.",
                "reason": "The learner answered the concept question correctly."}
    return {"activity": f"Read {source}, summarize the main idea, and test your understanding with an example.",
            "reason": "No assessment result is available yet."}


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
