#!/usr/bin/env python3
"""srt-bleep: censor swear words in SRT caption files and list the timestamps to bleep.

Usage:
    python3 srt_bleep.py input.srt -o clean.srt
    python3 srt_bleep.py input.srt --words extra_words.txt --style stars
    python3 srt_bleep.py input.srt --report bleeps.csv

No dependencies, standard library only.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path

DEFAULT_WORDS = {
    "fuck", "fucking", "fucked", "fucker", "motherfucker", "shit", "shitty",
    "bullshit", "bitch", "bitches", "ass", "asshole", "damn", "goddamn",
    "dick", "piss", "pissed", "bastard", "crap", "cunt", "whore", "slut",
}

TIME_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)
WORD_RE = re.compile(r"[A-Za-z']+")


@dataclass
class Cue:
    index: int
    start_ms: int
    end_ms: int
    text: str


@dataclass
class Bleep:
    cue: int
    word: str
    start_ms: int
    end_ms: int


def to_ms(h: str, m: str, s: str, ms: str) -> int:
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def fmt_ms(total: int) -> str:
    h, rem = divmod(total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def parse_srt(text: str) -> list[Cue]:
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = block.split("\n")
        for i, line in enumerate(lines):
            match = TIME_RE.search(line)
            if match:
                g = match.groups()
                cues.append(Cue(
                    index=len(cues) + 1,
                    start_ms=to_ms(*g[:4]),
                    end_ms=to_ms(*g[4:]),
                    text="\n".join(lines[i + 1:]),
                ))
                break
    return cues


def mask(word: str, style: str) -> str:
    if style == "stars":
        return word[0] + "*" * (len(word) - 1)
    if style == "full":
        return "*" * len(word)
    return "[bleep]"


def censor(cues: list[Cue], words: set[str], style: str = "stars") -> list[Bleep]:
    """Censor cues in place and return estimated timestamps for every hit.

    SRT has no per-word timing, so each word's time is estimated by spreading
    the cue's duration across its characters.
    """
    bleeps = []
    for cue in cues:
        flat = cue.text
        span = max(cue.end_ms - cue.start_ms, 1)
        length = max(len(flat), 1)

        def replace(m: re.Match) -> str:
            raw = m.group(0)
            if raw.lower().strip("'") not in words:
                return raw
            start = cue.start_ms + span * m.start() // length
            end = cue.start_ms + span * m.end() // length
            bleeps.append(Bleep(cue.index, raw, start, max(end, start + 150)))
            return mask(raw, style)

        cue.text = WORD_RE.sub(replace, flat)
    return bleeps


def write_srt(cues: list[Cue]) -> str:
    return "\n".join(
        f"{c.index}\n{fmt_ms(c.start_ms)} --> {fmt_ms(c.end_ms)}\n{c.text}\n" for c in cues
    )


def load_words(path: str | None) -> set[str]:
    words = set(DEFAULT_WORDS)
    if path:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip().lower()
            if line and not line.startswith("#"):
                words.add(line)
    return words


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Censor swear words in SRT captions.")
    p.add_argument("input", help="input .srt file")
    p.add_argument("-o", "--output", help="output .srt (default: <input>.clean.srt)")
    p.add_argument("--words", help="extra words file, one per line")
    p.add_argument("--style", choices=["stars", "full", "bleep"], default="stars")
    p.add_argument("--report", help="write bleep timestamps to this CSV")
    args = p.parse_args(argv)

    src = Path(args.input)
    cues = parse_srt(src.read_text(encoding="utf-8-sig"))
    bleeps = censor(cues, load_words(args.words), args.style)

    out = Path(args.output) if args.output else src.with_suffix(".clean.srt")
    out.write_text(write_srt(cues), encoding="utf-8")

    if args.report:
        with open(args.report, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["cue", "word", "start", "end"])
            for b in bleeps:
                w.writerow([b.cue, b.word, fmt_ms(b.start_ms), fmt_ms(b.end_ms)])

    print(f"{len(cues)} cues, {len(bleeps)} words censored -> {out}")
    for b in bleeps:
        print(f"  cue {b.cue}: {b.word!r} at {fmt_ms(b.start_ms)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
