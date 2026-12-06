#!/usr/bin/env python3
"""One Line, One Excuse.

Writes one funny sentence excusing why a game studio delayed its
biggest game yet again. The competition gate accepts 1 to 200
characters, so this program validates the fixed line before writing
it to entry.txt without a trailing newline.

Only Python's standard library is used, and no network access occurs.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


LINE = (
    "We're delaying our biggest game again because fixing one stuck "
    "door somehow broke every horse, boat, and marriage in the kingdom."
)

MIN_CHARS = 1
MAX_CHARS = 200

# The joke depends on a believable cascade: one trivial fix, then three
# unrelated systems breaking in escalating order across the kingdom.
REQUIRED_FRAGMENTS = (
    "delaying our biggest game again",
    "because fixing one stuck door somehow broke",
    "every horse, boat, and marriage",
    "in the kingdom",
)


class EntryError(ValueError):
    """Raised when the fixed line fails a validation check."""


def validate(line: str) -> bytes:
    """Validate the line and return its exact UTF-8 encoding."""
    if not line.strip():
        raise EntryError("entry must not be only white space")
    if line != line.strip():
        raise EntryError("entry must not have surrounding white space")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise EntryError(
            f"entry has {len(line)} characters; expected "
            f"{MIN_CHARS} to {MAX_CHARS}"
        )
    if "\n" in line or "\r" in line or "\t" in line:
        raise EntryError("entry must occupy exactly one line without tabs")
    if "  " in line:
        raise EntryError("entry must not contain a double space")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in line):
        raise EntryError("entry must not contain control characters")
    if not line.endswith("."):
        raise EntryError("entry must end with a full stop")
    if any(char in line[:-1] for char in ".!?"):
        raise EntryError("entry must be a single sentence")
    # One causal hinge and one three-item list keep it to a single breath;
    # plain ASCII avoids any encoding surprise at the entry gate.
    if line.lower().count(" because ") != 1:
        raise EntryError("entry must contain exactly one causal hinge")
    if line.count(",") != 2:
        raise EntryError("entry must keep its three-item escalation list")
    if not line.isascii():
        raise EntryError("entry must be plain ASCII")

    lowered = line.lower()
    missing = [
        fragment
        for fragment in REQUIRED_FRAGMENTS
        if fragment.lower() not in lowered
    ]
    if missing:
        raise EntryError(f"entry is missing required detail: {missing!r}")

    try:
        return line.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise EntryError(f"entry is not valid UTF-8 text: {exc}") from exc


def resolve_output_path() -> Path:
    """Resolve entry.txt from the runner environment or local defaults.

    MAKEFUN_OUTPUT_DIR names a directory. MAKEFUN_OUTPUT may name either
    a directory or the destination file. Without either variable, an
    existing /output directory wins; otherwise ./output is used.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir:
        return Path(output_dir).expanduser() / "entry.txt"

    output = os.environ.get("MAKEFUN_OUTPUT", "").strip()
    if output:
        candidate = Path(output).expanduser()
        if candidate.is_dir() or output.endswith(("/", os.sep)):
            return candidate / "entry.txt"
        return candidate

    if Path("/output").is_dir():
        return Path("/output/entry.txt")
    return Path.cwd() / "output" / "entry.txt"


def write_and_verify(path: Path, expected: bytes) -> None:
    """Atomically write the encoded line and verify the bytes read back."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    try:
        with temporary.open("wb") as handle:
            handle.write(expected)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise

    actual = path.read_bytes()
    if actual != expected:
        raise EntryError(
            f"read-back mismatch for {path}: wrote {len(expected)} bytes, "
            f"read {len(actual)} bytes"
        )
    if actual.decode("utf-8", errors="strict") != LINE:
        raise EntryError(f"read-back text mismatch for {path}")


def main() -> int:
    """Validate, write, verify, and report the entry."""
    try:
        encoded = validate(LINE)
        destination = resolve_output_path()
        write_and_verify(destination, encoded)
    except (EntryError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {destination} ({len(LINE)} chars, {len(encoded)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
