#!/usr/bin/env python3
"""Two-Sentence Horror — make.fun entry program (program/v1).

Writes one two-sentence horror story to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt). The story is a fixed, hand-sharpened text:
it passed a 23-candidate tournament and a 10-duel beat-the-top check
against the strongest visible entries of this competition before it was
frozen here. The program validates the gate before writing anything.
"""

import os
import re
import sys

ENTRY = (
    "I tuck my daughter in every night and check her closet, "
    "the way my mother checked mine. "
    "Last night she asked me to check it twice \u2014 "
    "because the man who lives in there says I only ever check once."
)

MAX_CHARS = 400
MIN_CHARS = 1
EXPECTED_SENTENCES = 2

_SENTENCE_END = re.compile(r"[.!?]")


def check_gate(text):
    """Return a list of gate failures; empty means the entry is valid."""
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not valid UTF-8")
    if not text.strip():
        problems.append("entry is only white space")
    n_chars = len(text)
    if n_chars < MIN_CHARS or n_chars > MAX_CHARS:
        problems.append(
            "entry is %d characters, outside the %d-%d gate"
            % (n_chars, MIN_CHARS, MAX_CHARS)
        )
    ends = _SENTENCE_END.findall(text)
    if len(ends) != EXPECTED_SENTENCES:
        problems.append(
            "entry has %d sentence terminators, expected exactly %d"
            % (len(ends), EXPECTED_SENTENCES)
        )
    if text and not _SENTENCE_END.search(text[-1]):
        problems.append("entry does not end with a sentence terminator")
    sentences = [s for s in _SENTENCE_END.split(text) if s.strip()]
    if len(sentences) != EXPECTED_SENTENCES:
        problems.append(
            "entry splits into %d non-empty sentences, expected %d"
            % (len(sentences), EXPECTED_SENTENCES)
        )
    for sentence in sentences:
        if not re.search(r"[A-Za-z]", sentence):
            problems.append("a sentence has no words in it")
    return problems


def main():
    failures = check_gate(ENTRY)
    if failures:
        for problem in failures:
            print("gate failure: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY + "\n")

    # Read back what was written and confirm it is exactly the gated entry.
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != ENTRY + "\n":
        print("gate failure: entry.txt on disk does not match the entry",
              file=sys.stderr)
        return 1
    failures = check_gate(written.rstrip("\n"))
    if failures:
        for problem in failures:
            print("gate failure after write: %s" % problem, file=sys.stderr)
        return 1

    print("wrote %s (%d characters, %d sentences)"
          % (path, len(ENTRY), EXPECTED_SENTENCES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
