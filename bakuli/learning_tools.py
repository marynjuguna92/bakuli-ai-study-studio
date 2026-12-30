"""Shared concept assessment logic."""
from __future__ import annotations
import random
import re
from bakuli.text import words

def source_sentences(state: LearningState) -> list[str]:
    sentences = []
    for source in state["sources"]:
        for sentence in re.split(r"(?<=[.!?])\s+", source["text"]):
            sentence = sentence.strip()
            if len(sentence.split()) >= 3 and sentence not in sentences:
                sentences.append(sentence)
    query = words(state["question"])
    def score(sentence: str) -> int:
        terms = words(sentence)
        overlap = sum(any(a == b or (len(a) >= 6 and len(b) >= 6 and a[:6] == b[:6])
                          for b in terms) for a in query)
        process = bool(re.search(r"\b(finds|uses|combines|helps|provides|works|generates|absorbs|causes)\b",
                                 sentence, flags=re.IGNORECASE))
        action = bool(re.search(r"\b(finds|uses|generates|absorbs|causes|produces|transfers)\b",
                                sentence, flags=re.IGNORECASE))
        how = state["question"].strip().lower().startswith("how ")
        return 2 * overlap + int(process) + (2 * int(action) if how else 0)
    return sorted(sentences, key=score, reverse=True)


def negate_statement(sentence: str) -> str:
    # Produce a contrasting claim for the local demonstration.
    if re.search(r"\b(is|are|can|will|should) not\b", sentence, flags=re.IGNORECASE):
        return re.sub(r"\b(is|are|can|will|should) not\b", r"\1", sentence, count=1, flags=re.IGNORECASE)
    for pattern, replacement in [
        (r"\b(is|are|can|will|should)\b", r"\1 not"),
        (r"\b(combines|finds|uses|helps|provides|requires|supports|includes|improves|makes|allows)\b",
         lambda m: {"combines":"does not combine", "finds":"does not find", "uses":"does not use",
                    "helps":"does not help", "provides":"does not provide", "requires":"does not require",
                    "supports":"does not support", "includes":"does not include", "improves":"does not improve",
                    "makes":"does not make", "allows":"does not allow"}[m.group().lower()]),
    ]:
        if re.search(pattern, sentence, flags=re.IGNORECASE):
            return re.sub(pattern, replacement, sentence, count=1, flags=re.IGNORECASE)
    return "The material says the following is false. " + sentence


def concept_quiz(prompt: str, statement: str, alternatives: list[str]) -> dict:
    contrast = negate_statement(statement)
    options = [statement, contrast]
    extra = next((negate_statement(s) for s in alternatives
                  if negate_statement(s) not in options and s != statement), None)
    options.append(extra or "The material provides no explanation of this concept.")
    random.shuffle(options)
    return {"prompt": prompt, "options": options, "correct": options.index(statement),
            "rationale": "The study material states, “" + statement + "”",
            "hint": "Look for the passage that directly answers the question."}


def local_quiz(state: LearningState) -> dict:
    sentences = source_sentences(state)
    if not sentences:
        raise ValueError("Please use a longer study passage for a concept question.")
    question = state["question"].strip().rstrip("?.!") or "What does the material explain"
    quiz = concept_quiz(
        "According to the writer, " + question[0].lower() + question[1:] + "? Choose the best explanation.",
        sentences[0], sentences[1:])
    supporting = sentences[1] if len(sentences) > 1 else sentences[0]
    followup = concept_quiz(
        "Which statement best supports your understanding of the concept in the material?",
        supporting, [s for s in sentences if s != supporting])
    return {"quiz": quiz, "followup_quiz": followup, "round": 1,
            "trace": state["trace"] + ["Created concept questions from the study material"]}



