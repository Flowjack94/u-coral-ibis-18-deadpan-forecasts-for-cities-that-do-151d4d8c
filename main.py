"""Deadpan forecast for a city that does not exist — make.fun entry.

Builds one deadpan weather line out of labelled sections, checks each
gate rule on its own, then delivers the line to the grader's output
directory and nowhere else.
"""

import os
import sys

# The forecast, split into labelled beats so each one can be read and
# reordered on its own. Joining them in ORDER gives the entry text.
SECTIONS = {
    "opener": "Tomorrow in Vagueburg: fog, 47% chance of rain, ",
    "punch": "and the city's only traffic light filed ticket #4821 about the fog.",
}
ORDER = ("opener", "punch")

LOWER = 1
UPPER = 160
FORBIDDEN = ("\u200b", "\ufeff", "\u00ad")  # zero-width, BOM, soft hyphen
OUTPUT_FILE = "entry.txt"


def section_text(name):
    """Return one labelled section of the forecast."""
    return SECTIONS[name]


def assemble_line():
    """Join the labelled sections in order into the full forecast."""
    return "".join(section_text(name) for name in ORDER)


def _check_length(line):
    """The entry must be 1-160 characters."""
    if not (LOWER <= len(line) <= UPPER):
        raise ValueError(f"line is {len(line)} chars, gate is {LOWER}-{UPPER}")


def _check_single_line(line):
    """The entry must be exactly one line with no edge whitespace."""
    if line != line.strip() or "\n" in line or "\r" in line:
        raise ValueError("line must be a single line with no edge whitespace")


def _check_visible(line):
    """The entry must contain no control or invisible characters."""
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in line):
        raise ValueError("line must not contain control characters")
    if any(ch in line for ch in FORBIDDEN):
        raise ValueError("line must not contain invisible characters")


def check(line):
    """Run every gate rule, collecting all problems before raising."""
    problems = []
    for rule in (_check_length, _check_single_line, _check_visible):
        try:
            rule(line)
        except ValueError as exc:
            problems.append(str(exc))
    if problems:
        raise ValueError("; ".join(problems))
    return line


def deliver(line):
    """Write the line as UTF-8 bytes to the output dir, then read it back."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUTPUT_FILE)
    with open(path, "wb") as f:
        f.write(line.encode("utf-8"))
    with open(path, "rb") as f:
        written = f.read().decode("utf-8")
    if written != line:
        raise ValueError("read-back mismatch: entry.txt differs from the line")
    return path


def run():
    """Assemble, check, and deliver the forecast."""
    line = check(assemble_line())
    deliver(line)
    return 0


if __name__ == "__main__":
    sys.exit(run())
