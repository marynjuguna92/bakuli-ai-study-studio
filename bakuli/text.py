import re

STOP = set("the a an and or of to in is are for on what how why does do about explain me please".split())


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP}


def evidence_score(question: str, sentence: str) -> tuple[int, int]:
    """Prefer topic matches, then language that addresses the question type."""
    terms = words(sentence)
    query = words(question) - {"which", "when", "where", "would", "could", "can", "you", "tell"}
    matches = sum(any(q == t or (len(q) >= 5 and q.rstrip("s") == t.rstrip("s"))
                      for t in terms) for q in query)
    cues = {
        "why": r"because|since|helps?|allows?|enables?|prevent[s]?|so that|due to|therefore",
        "how": r"by|through|uses?|finds?|first|then|converts?|produces?|combines?",
        "what": r"is|are|means|refers to|defined as",
    }
    intent = re.search(r"\b(why|how|what)\b", question.lower())
    cue = bool(matches and intent and re.search(r"\b(" + cues[intent[0]] + r")\b", sentence.lower()))
    return matches, int(cue)
