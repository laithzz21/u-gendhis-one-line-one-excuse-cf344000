#!/usr/bin/env python3
"""Publish one concise, self-contained delay excuse."""

import os, sys, tempfile
from pathlib import Path
EXCUSE = ("We're delaying our biggest game again because fixing one stuck door "
          "somehow broke every horse, boat, and marriage in the kingdom.")


def validate(text):
    """Reject anything that is not one clean, bounded line."""
    problems = [
        (not 1 <= len(text) <= 200, "length must be 1-200 characters"),
        (text != text.strip(), "surrounding whitespace is not allowed"),
        ("\n" in text or "\r" in text, "text must be a single line"),
        (any(ord(c) < 32 or ord(c) == 127 for c in text), "control characters found"),
    ]
    for failed, message in problems:
        if failed:
            raise ValueError(message)


def destination():
    """Resolve the output path from the environment, then fallbacks."""
    if os.environ.get("MAKEFUN_OUTPUT_DIR"):
        return Path(os.environ["MAKEFUN_OUTPUT_DIR"]) / "entry.txt"
    if os.environ.get("MAKEFUN_OUTPUT"):
        candidate = Path(os.environ["MAKEFUN_OUTPUT"])
        if candidate.is_dir() or candidate.suffix.lower() != ".txt":
            return candidate / "entry.txt"
        return candidate
    return Path("/output/entry.txt") if Path("/output").exists() else Path("./output/entry.txt")

def publish(target, payload):
    """Write payload atomically beside its final destination."""
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=str(target.parent), prefix=".entry-")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(payload); stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True); raise

def main():
    try:
        validate(EXCUSE)
        payload, target = EXCUSE.encode("utf-8"), destination()
        publish(target, payload)
        if target.read_bytes() != payload:
            raise OSError("read-back verification failed")
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr); return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
