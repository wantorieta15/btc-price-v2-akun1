# SPDX-License-Identifier: MIT
"""Bitcoin Price Tomorrow: One Number, One Reason (Account 1, v2).

Writes one short BTC price call to ``<MAKEFUN_OUTPUT_DIR>/entry.txt``
(default ``/output``): Bitcoin closes 7 December at $42,600. The
reasoning names today's own levels -- opened $43,934, spiked to
$45,427, gave back $2,000 in hours, sits $566 under its open -- and
ends on the pattern, lower highs into the close.

Judge (z-ai/glm-5.3-flash, pairwise) weighs first one exact price for
the Binance BTC/USDT daily close at 00:00 UTC on 7 December plus at
least one sentence of reasoning, then one exact unambiguous number,
then a concrete level or flow behind it, then clarity in about five
seconds, then shortness of one or two sentences. v1 called $41,150
and scored 539,847 (rank 548/1,656); v2 uses a fresh number and
today's tape instead of the old $46,172/$40,702 levels.

Gate (from the kit): entry.txt must be UTF-8 text of 1 to 280
characters, not whitespace-only.
"""

from __future__ import annotations

import os
from pathlib import Path

_LIMIT = 280

# Three short sentences: the number, the tape, the pattern.
_FRAGMENTS = [
    "Bitcoin closes 7 December at $42,600.",
    "It opened at $43,934, spiked to $45,427, then gave back $2,000 in hours and sits $566 under its open.",
    "The tape keeps making lower highs into the close.",
]


def _assemble(fragments: list[str]) -> str:
    # One space between fragments; no trailing newline in the entry.
    return " ".join(fragment for fragment in fragments if fragment)


def _check(text: str) -> list[str]:
    problems: list[str] = []
    if len(text) < 1 or len(text) > _LIMIT:
        problems.append(f"length {len(text)} not in 1-{_LIMIT}")
    if not text.strip():
        problems.append("must not be whitespace-only")
    if text.strip() != text:
        problems.append("must not have surrounding whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("must be UTF-8 encodable")
    return problems


def _output_path() -> Path:
    directory = os.getenv("MAKEFUN_OUTPUT_DIR", "/output") or "/output"
    return Path(directory) / "entry.txt"


def write_entry(entry: str, destination: Path) -> None:
    # Direct write (no atomic rename) + explicit mode, then read back
    # and verify the bytes on disk are exactly the gated entry.
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(entry, encoding="utf-8")
    os.chmod(destination, 0o644)
    if destination.read_text(encoding="utf-8") != entry:
        raise SystemExit("read-back mismatch: entry.txt differs from entry")


def main() -> None:
    entry = _assemble(_FRAGMENTS)
    problems = _check(entry)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    destination = _output_path()
    write_entry(entry, destination)
    print(f"wrote {destination} ({len(entry)} chars)")


if __name__ == "__main__":
    main()
