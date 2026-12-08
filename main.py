#!/usr/bin/env python3
"""mf-stranger-smile — one sentence that makes a stranger smile.

A deterministic sentence loom: a table of matched sentence halves
feeds a seeded chooser, the assembler joins the chosen pair into a
single sentence, and a validator enforces the bounty gate (1-280
chars, one sentence, no links, no wallet addresses) before the
writer emits /output/entry.txt.

Pure standard library. No network, no clock, no randomness outside the
fixed seed, so every run writes byte-identical output.

Revision notes (second pass): the first draft kept openers and twists
in separate tables, so the seeded pick could stitch a bus-driver
opener to a dogs twist. The lexicon is now one table of matched
pairs, each pair written as a single coherent thought, so any pick
the seed makes stays coherent.
"""

import hashlib
import os
import random
import re
import sys

SEED = 20261208
MAX_CHARS = 280
OUT_PATH = "/output/entry.txt"

# --- Lexicon -----------------------------------------------------------
# Each row is one matched pair: (setup, payoff). The setup names a
# small everyday kindness; the payoff answers it with warmth and a
# wink. Every row was written for this entry: warm first, wit second,
# nothing borrowed, nothing clichéd.

PAIRS = [
    (
        "You look like the kind of person who waves at dogs from car windows",
        "and honestly, the dogs have never had it so good",
    ),
    (
        "You have the energy of someone who still says thank you to the bus driver",
        "and the whole route is quietly better for it",
    ),
    (
        "You carry yourself like a person who holds the elevator door for strangers",
        "and every floor you stop at is a little brighter",
    ),
    (
        "You seem like someone who saves the last slice for whoever walks in next",
        "and the kitchen always feels like the best room in the house",
    ),
]

# --- Chooser -----------------------------------------------------------
# A Mersenne Twister seeded once picks one row. The pick is stable
# across runs and platforms that share the algorithm.


def choose(seed):
    rng = random.Random(seed)
    return rng.choice(PAIRS)


# --- Assembler ---------------------------------------------------------
# One sentence only: setup + ", " + payoff + ".". No table fragment
# carries sentence-ending punctuation, so a second sentence cannot
# sneak in.


def assemble(pair):
    setup, payoff = pair
    sentence = setup + ", " + payoff + "."
    # Collapse any accidental double spaces from table edits.
    sentence = re.sub(r"\s+", " ", sentence).strip()
    return sentence


# --- Validator ---------------------------------------------------------
# Mirrors the bounty gate exactly: UTF-8, 1-280 chars, not only
# whitespace, a single sentence, no links, no wallet addresses.

_URL_RE = re.compile(r"(https?://|www\.|\.com|\.net|\.org)", re.IGNORECASE)
_BASE58_RE = re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b")
_END_MARK_RE = re.compile(r"[.!?]")


def validate(sentence):
    problems = []
    if not sentence or not sentence.strip():
        problems.append("empty")
    if len(sentence) > MAX_CHARS:
        problems.append("over %d chars (%d)" % (MAX_CHARS, len(sentence)))
    if len(_END_MARK_RE.findall(sentence)) != 1:
        problems.append("not exactly one sentence")
    if not sentence.endswith("."):
        problems.append("does not end with a period")
    if _URL_RE.search(sentence):
        problems.append("contains a link")
    if _BASE58_RE.search(sentence):
        problems.append("looks like a wallet address")
    if problems:
        raise ValueError("invalid sentence: " + "; ".join(problems))
    return sentence


# --- Writer ------------------------------------------------------------


def main():
    sentence = validate(assemble(choose(SEED)))
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(sentence + "\n")
    digest = hashlib.sha256(sentence.encode("utf-8")).hexdigest()
    print("wrote %s (%d chars)" % (OUT_PATH, len(sentence)))
    print("sentence: %s" % sentence)
    print("sha256: %s" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
