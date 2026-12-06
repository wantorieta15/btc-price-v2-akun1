"""Bitcoin Price Tomorrow entry: one number, one reason.

Writes the entry text to <output>/entry.txt. All gates use explicit
raises instead of assert, so they still hold under python -O.
"""

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

ENTRY = "Bitcoin closes 7 December at $42,600. It opened at $43,934, spiked to $45,427, then gave back $2,000 in hours and sits $566 under its open. The tape keeps making lower highs into the close."

MIN_CHARS = 1
MAX_CHARS = 280


@dataclass
class EntryConfig:
    """Character limits and output name for this entry."""

    text: str
    minimum: int = MIN_CHARS
    maximum: int = MAX_CHARS
    filename: str = "entry.txt"
    problems: list = field(default_factory=list)

    def length(self):
        return len(self.text)


@dataclass
class GateReport:
    """Outcome of running every gate over one entry config."""

    passed: bool
    problems: list

    def summary(self):
        if self.passed:
            return "all gates passed"
        return "entry gate failed: " + "; ".join(self.problems)


class EntryGate:
    """Checks one entry config against the competition limits."""

    def __init__(self, config):
        self.config = config

    def length_problems(self):
        found = []
        if self.config.length() < self.config.minimum:
            found.append("entry below minimum length")
        if self.config.length() > self.config.maximum:
            found.append("entry above maximum length")
        return found

    def shape_problems(self):
        found = []
        if self.config.text != self.config.text.strip():
            found.append("entry has leading or trailing whitespace")
        if "\n" in self.config.text or "\r" in self.config.text:
            found.append("entry must be a single line")
        return found

    def run(self):
        problems = self.length_problems() + self.shape_problems()
        return GateReport(passed=not problems, problems=problems)


def resolve_output_dir():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not raw:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is empty")
    return Path(raw)


def entry_path(config):
    return resolve_output_dir() / config.filename


def validate(config):
    report = EntryGate(config).run()
    config.problems = report.problems
    if not report.passed:
        raise SystemExit(report.summary())


def verify_written(target, expected):
    with open(target, "r", encoding="utf-8") as handle:
        actual = handle.read()
    if actual != expected:
        raise SystemExit("read-back mismatch: entry.txt differs from entry text")


def publish_entry(config):
    validate(config)
    target = entry_path(config)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(config.text)
    os.chmod(target, 0o644)
    verify_written(target, config.text)
    return target


def build_config():
    return EntryConfig(text=ENTRY)


def main(argv=None):
    config = build_config()
    target = publish_entry(config)
    print("wrote %s (%d chars)" % (target, config.length()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
