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
import tempfile
from pathlib import Path

LINE = (
    "Sorry I'm late \u2014 the bus driver and I both saw my stop, "
    "silently agreed neither of us was ready for work, and rode on."
)
MAX_CHARS = 160
DEFAULT_OUTPUT = "/output/entry.txt"


def validate_line(line: str) -> str:
    """Return ``line`` if it satisfies the brief, else raise ValueError.

    The brief asks for exactly one non-empty line of at most
    ``MAX_CHARS`` characters. The entry is written as UTF-8, so the
    line must also be encodable as UTF-8 (this rejects lone surrogate
    code points, which Python strings can otherwise hold).
    """
    if not isinstance(line, str):
        raise ValueError(
            f"entry must be a string, got {type(line).__name__}"
        )
    if not line.strip():
        raise ValueError("entry must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters; limit is {MAX_CHARS}"
        )
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("entry must be encodable as UTF-8") from exc
    return line


def validate(line: str) -> str:
    """Backward-compatible alias for :func:`validate_line`."""
    return validate_line(line)


def write_entry(output_path: str | None = None) -> Path:
    """Validate and write the entry, returning the path written.

    The write is atomic: the text goes to a temporary file in the
    destination directory first and is then moved over the target
    with ``os.replace``, so a reader never sees a half-written entry
    and a failed write leaves any previous entry untouched. Missing
    parent directories are created.
    """
    destination = Path(
        output_path or os.environ.get("OUTPUT_PATH") or DEFAULT_OUTPUT
    )
    text = validate_line(LINE) + "\n"
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(
        dir=destination.parent,
        prefix=destination.name + ".",
        suffix=".tmp",
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as tmp:
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        # mkstemp creates the file mode 0600; match the permissions a
        # plain write would have produced so the entry stays readable.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, destination)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    return destination


def main() -> None:
    write_entry()


if __name__ == "__main__":
    main()
