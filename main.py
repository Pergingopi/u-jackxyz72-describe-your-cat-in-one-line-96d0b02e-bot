#!/usr/bin/env python3
"""Describe Your Cat in One Line.

A single-purpose program: it renders one 200-character-max line about a
particular cat and publishes it as <output>/entry.txt for the judge.

Pure standard library. Deterministic: no network, no randomness, no
clock, so every run writes exactly the same bytes.
"""

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

CAP = 200
FILENAME = "entry.txt"
DEFAULT_OUTPUT = Path("/output")


@dataclass
class CatLine:
    """The three narrative fragments of the entry, in reading order."""

    hour: str = "At 4 a.m. my tabby chairman convenes the kitchen cabinet,"
    crime: str = "vetoes sleep, and taxes my pillow"
    ransom: str = "until the kibble tin opens."
    parts: list = field(default_factory=list, init=False)

    def __post_init__(self):
        self.parts = [self.hour, self.crime, self.ransom]

    def render(self):
        """Join the fragments into the single entry line."""
        return " ".join(fragment.strip() for fragment in self.parts if fragment.strip())


class LineChecker:
    """The house gate: every rule the entry line must satisfy."""

    def __init__(self, cap=CAP):
        self.cap = cap

    def check(self, line):
        """Collect every gate violation; an empty list means the line passes."""
        found = []
        if not isinstance(line, str):
            return ["line is not text"]
        if not line.strip():
            found.append("line is blank")
        if len(line) > self.cap:
            found.append("line is %d chars, over the %d cap" % (len(line), self.cap))
        if any(sep in line for sep in ("\n", "\r")):
            found.append("line must be a single line")
        try:
            line.encode("utf-8")
        except UnicodeEncodeError:
            found.append("line is not valid UTF-8")
        return found


class EntryWriter:
    """Publishes a checked line into an output directory."""

    def __init__(self, directory, filename=FILENAME):
        self.directory = Path(directory)
        self.filename = filename
        self.checker = LineChecker()

    def reset(self):
        """Empty the output directory's contents; the directory stays put."""
        self.directory.mkdir(parents=True, exist_ok=True)
        for entry in list(self.directory.iterdir()):
            if entry.is_dir() and not entry.is_symlink():
                self._remove_tree(entry)
            else:
                entry.unlink()

    @staticmethod
    def _remove_tree(root):
        for item in sorted(root.rglob("*"), reverse=True):
            if item.is_file() or item.is_symlink():
                item.unlink()
        root.rmdir()

    def write(self, line):
        """Gate the line, clear the directory, write entry.txt mode 0644."""
        violations = self.checker.check(line)
        if violations:
            raise SystemExit("refusing to write entry: " + "; ".join(violations))
        self.reset()
        destination = self.directory / self.filename
        destination.write_text(line, encoding="utf-8")
        os.chmod(destination, 0o644)
        return destination


def run(argv):
    """Entry point: python3 main.py [output-dir] (default /output)."""
    where = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT
    EntryWriter(where).write(CatLine().render())


if __name__ == "__main__":
    run(sys.argv)
