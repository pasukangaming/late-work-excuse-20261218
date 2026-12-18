#!/usr/bin/env python3
"""Write the one-line excuse entry for the make.fun bounty.

Competition: One Line: The Funniest Excuse for Being Late to Work
Slug: u-lively-pika-32-2693-one-line-the-funniest-excuse-f6f37e61

The kit requires a program (main.py) that writes one text to
/output/entry.txt. The brief caps the excuse at 160 characters
(the sealed gate allows 1-500). OUTPUT_PATH may override the
destination for local testing.
"""

import os
from pathlib import Path

LINE = (
    "Sorry I'm late \u2014 the bus driver and I both saw my stop, "
    "silently agreed neither of us was ready for work, and rode on."
)
MAX_CHARS = 160
DEFAULT_OUTPUT = "/output/entry.txt"


def validate(line: str) -> str:
    """Return the line if it satisfies the brief, else raise ValueError."""
    if not line.strip():
        raise ValueError("entry must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters; limit is {MAX_CHARS}"
        )
    return line


def write_entry(output_path: str | None = None) -> Path:
    """Validate and write the entry, returning the path written."""
    destination = Path(
        output_path or os.environ.get("OUTPUT_PATH") or DEFAULT_OUTPUT
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(validate(LINE) + "\n", encoding="utf-8")
    return destination


def main() -> None:
    write_entry()


if __name__ == "__main__":
    main()
