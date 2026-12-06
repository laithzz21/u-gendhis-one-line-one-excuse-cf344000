#!/usr/bin/env python3
"""Write one fixed excuse line to the make.fun output location."""

import os, sys
from pathlib import Path

LINE = (
    "We're delaying our biggest game again because fixing one stuck door "
    "somehow broke every horse, boat, and marriage in the kingdom."
)

def validate(line: str) -> bytes:
    if not 1 <= len(line) <= 200:
        raise ValueError("line length must be between 1 and 200 characters")
    if line != line.strip():
        raise ValueError("line must not have surrounding whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(char) < 32 or ord(char) == 127 for char in line):
        raise ValueError("line must not contain control characters")
    return line.encode("utf-8")

def output_path() -> Path:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir:
        return Path(output_dir).expanduser() / "entry.txt"
    output = os.environ.get("MAKEFUN_OUTPUT", "").strip()
    if output:
        candidate = Path(output).expanduser()
        if candidate.is_dir() or output.endswith(("/", os.sep)):
            return candidate / "entry.txt"
        if candidate.is_file() or candidate.suffix:
            return candidate
        return candidate / "entry.txt"
    if Path("/output").is_dir():
        return Path("/output/entry.txt")
    return Path("./output/entry.txt")

def ensure_parent(path: Path) -> None:
    parent = path.parent
    if not parent.exists():
        parent.mkdir(parents=True, mode=0o755)
        os.chmod(parent, 0o755)

def main() -> int:
    payload = validate(LINE)
    destination = output_path()
    ensure_parent(destination)
    with open(destination, "wb") as handle:
        handle.write(payload)
    os.chmod(destination, 0o644)
    if destination.read_bytes() != payload:
        raise RuntimeError("written entry does not match the fixed line")
    if destination.stat().st_mode & 0o777 != 0o644:
        raise RuntimeError("written entry must have mode 0644")
    return 0


if __name__ == "__main__":
    sys.exit(main())
