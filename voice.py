"""The house voice as a lint: plain declarative prose, no stock phrases.

`lint(text)` returns one line per problem. The build runs it over every prose
field in the dataset and QA runs it over every string the page shows.

Run `uv run voice.py` for the self-check.
"""

import re

_RULES: list[tuple[str, re.Pattern]] = [
    ("banned word", re.compile(
        # "New Testament" and "Old Testament" are names, and one cited book has the first in its title
        r"\b(?:delv|tapestr|(?<!New )(?<!Old )testament|pivotal|crucial|underscor|showcas|landscape|meticulous"
        r"|interplay|bolster"
        r"|vibrant|enduring|foster|garner|robust|seamless|leverag|utiliz|holistic|nestled|breathtaking|boast)\w*",
        re.I)),
    ("dash used as a connector", re.compile(r"\s?[—–]\s?")),
    ("negative contrast", re.compile(r"\b(?:not|n't)\s+(?:just|only|merely|simply)\b", re.I)),
    ("negative contrast", re.compile(r"\b(?:not|n't)\b[^.!?;:]{0,90}?,?\s+but\b", re.I)),
    ("split negative contrast", re.compile(
        r"\b(?:is|was|are|were|does|did)(?:\s+not|n't)\b[^.!?]{0,90}[.!?]\s+(?:It|This|That|He|They)(?:'s|\s+is|\s+was)\b")),
    ("meta-narration", re.compile(
        r"\b(?:the (?:table|chart|map|section|figure) below|below shows|as shown|let'?s dive|let us dive|dive in"
        r"|here is what|here's what|you need to know|in this section|worth noting|in conclusion|in summary"
        r"|importantly|it is important to note)\b", re.I)),
    ("stock phrase", re.compile(
        r"\b(?:additionally|moreover|furthermore|in order to|due to the fact|at its core|the real question|needless to say"
        r"|it is worth|when it comes to|at the end of the day|deep dive|game.changer"
        r"|plays? an? (?:key|vital|significant|important|central) role|rich (?:history|heritage|tradition))\b", re.I)),
    ("curly quote", re.compile(r"[\u2018\u2019\u201c\u201d]")),
    ("inflated verb", re.compile(r"\b(?:serves?|served|functions?|functioned|stands?|acts?) as\b|\bfeatur(?:es|ing)\b",
                                 re.I)),
]


def lint(text: str) -> list[str]:
    problems = []
    for rule, pattern in _RULES:
        for match in pattern.finditer(text):
            start = max(match.start() - 30, 0)
            problems.append(f"{rule}: ...{text[start:match.end() + 30].strip()}...")
    return problems


if __name__ == "__main__":
    assert not lint("He left the village and walked south to the river. John baptized him.")
    assert not lint("They did not know him. He explained the Scriptures on the road.")
    assert not lint("The Sea of Galilee and Its Fishermen in the New Testament")
    bad = {
        "It is a testament to his enduring love.": 2,
        "The road — steep and long — climbs to the city.": 2,
        "It is not just a map.": 1,
        "This is not a map, but a journey.": 1,
        "It isn't a list. It's a road.": 1,
        "The table below shows the totals.": 1,
        "Capernaum serves as his base.": 1,
        "We utilize a robust engine.": 2,
        "Moreover, the town has a rich history.": 2,
        "It\u2019s a road.": 1,
    }
    for sentence, minimum in bad.items():
        assert len(lint(sentence)) >= minimum, (sentence, lint(sentence))
    print("voice self-check passed")
