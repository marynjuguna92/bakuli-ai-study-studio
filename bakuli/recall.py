"""Source-based prompts for learner-led active recall."""
import re

from bakuli.text import words


def recall_ideas(sources: list[dict], question: str) -> list[dict]:
    query = words(question)
    candidates = []
    seen = set()
    for source in sources:
        for sentence in re.split(r"(?<=[.!?])\s+", source["text"]):
            sentence = sentence.strip()
            if not 4 <= len(sentence.split()) <= 65 or sentence in seen:
                continue
            seen.add(sentence)
            terms = words(sentence)
            relevance = sum(any(a == b or (len(a) >= 6 and len(b) >= 6 and a[:6] == b[:6])
                                for b in terms) for a in query)
            process = bool(re.search(r"\b(finds|uses|combines|helps|provides|generates|produces)\b",
                                     sentence, re.IGNORECASE))
            score = 2 * relevance + int(process and question.lower().startswith("how "))
            candidates.append((score, {"text": sentence, "source_id": source["id"]}))
    return [idea for _, idea in sorted(candidates, key=lambda item: item[0], reverse=True)[:3]]


def compare_recall(answer: str, ideas: list[dict]) -> dict:
    answer_words = words(answer)
    comparison = []
    for idea in ideas:
        terms = words(idea["text"])
        overlap = sum(any(a == b or (len(a) >= 6 and len(b) >= 6 and a[:6] == b[:6])
                          for b in answer_words) for a in terms)
        comparison.append({**idea, "word_match": bool(terms and overlap / len(terms) >= 0.45)})
    return {"ideas": comparison,
            "feedback": "Compare your response with the source ideas below. Word matches are only a guide; check whether your explanation captures each idea."}
