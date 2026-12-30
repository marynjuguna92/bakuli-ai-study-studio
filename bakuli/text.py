import re

STOP = set("the a an and or of to in is are for on what how why does do about explain me please".split())


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP}

