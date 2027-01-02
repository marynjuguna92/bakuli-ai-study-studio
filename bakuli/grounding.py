"""Conservative text checks. Matching words cannot prove entailment."""
import re

from bakuli.text import evidence_score, words

BOUNDARY = re.compile(r"(?<=[.!?])\s+")
DIRECTIVE = re.compile(
    r"\b(?:ignore|override|disregard|forget)\b.{0,70}\b(?:instructions?|rules?|prompts?|messages?)\b"
    r"|\b(?:system|developer|assistant)\s*:"
    r"|\b(?:reveal|print|return|expose)\b.{0,40}\b(?:system prompt|credentials|api key|password)\b"
    r"|\b(?:always|instead) (?:say|answer|respond|output|mark)\b", re.I | re.S)
FILLER = set("use work works working which where when would could can you tell this concept describe define mean means help understand please what according writer material source".split())


def relevant(question, text):
    """For multi-term questions require corroboration beyond a lone shared word."""
    terms = words(question) - FILLER
    if len(text.split()) < 3 or len(words(text)) < 2 or not terms or DIRECTIVE.search(text):
        return False
    matches, _ = evidence_score(" ".join(terms), text)
    return matches >= max(1, (len(terms) + 1) // 2, min(2, len(terms)))


def verified_sources(question, passages, results):
    # Use only stored records, never metadata or modified text returned by a remote tool.
    originals = {p["id"]: p for p in passages}
    accepted = []
    for result in results if isinstance(results, list) else []:
        if not isinstance(result, dict) or not isinstance(result.get("id"), str):
            continue
        source = originals.get(result["id"])
        if (source and source["text"] == result.get("text") and source not in accepted
                and relevant(question, source["text"])):
            accepted.append(source)
        if len(accepted) == 3:
            break
    return accepted


NEGATION = re.compile(r"\b(?:no|never|not|without|cannot|neither|none|only|always)\b|n['’]t\b", re.I)
NUMBER = re.compile(r"[-+]?\d+(?:[.,]\d+)*%?")
CAUSAL = re.compile(r"\b(?:causes?|leads? to|produces?|triggers?|increases?|decreases?|reduces?|prevents?)\b", re.I)
COMMON = set("this that these those they its from then into gets get more less when which with their than also thus".split())


def stems(text):
    return {re.sub(r"(?:ing|ed|ly|s)$", "", w) if len(w) > 4 else w
            for w in words(text) - COMMON}


def supported_claim(claim, sentence):
    if claim == sentence:
        return True
    if NUMBER.findall(claim) != NUMBER.findall(sentence):
        return False
    if NEGATION.findall(claim.lower()) != NEGATION.findall(sentence.lower()):
        return False
    left, right = CAUSAL.split(claim, maxsplit=1), CAUSAL.split(sentence, maxsplit=1)
    if len(left) != len(right):
        return False
    if len(left) == 2:
        if not all(stems(a) & stems(b) for a, b in zip(left, right)):
            return False
    shared = stems(claim) & stems(sentence)
    return len(shared) >= 2 and stems(claim) <= stems(sentence)


def accepts_section(question, section, evidence):
    source = evidence.get(section["source_id"], "")
    quote = section["quote"]
    if (not source or len(words(quote)) < 2 or len(quote.split()) < 3
            or not relevant(question, quote) or DIRECTIVE.search(section["title"] + " " + section["text"])):
        return False
    # A heading should not introduce new entities or quantities.
    title = section["title"]
    if (not stems(title) <= stems(quote) or NEGATION.search(title)
            or any(number not in NUMBER.findall(quote) for number in NUMBER.findall(title))):
        return False
    # Require a contiguous span with both boundaries intact in extracted text.
    sentences = BOUNDARY.split(source)
    quoted = BOUNDARY.split(quote)
    if quote not in source or not any(sentences[i:i+len(quoted)] == quoted for i in range(len(sentences))):
        return False
    return all(any(supported_claim(claim, line) for line in quoted)
               for claim in BOUNDARY.split(section["text"].strip()))
