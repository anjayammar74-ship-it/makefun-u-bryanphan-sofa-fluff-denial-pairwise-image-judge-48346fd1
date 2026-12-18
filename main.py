#!/usr/bin/env python3
"""Deliver the Sofa Fluff Denial iteration artwork to the image judge.

The finished cartoon lives beside this script as entry.png: a retriever
swearing he never touched the cushion, fluff on his head, springs burst
from the torn sofa, and a cat witness pointing at the culprit. This
program copies those exact bytes to /output/entry.png (1024x1024 PNG)
using only the Python standard library.
"""
from pathlib import Path
import sys

ARTWORK_NAME = "entry.png"
OUTPUT_DIR = Path("/output")


def deliver() -> int:
    artwork = Path(__file__).resolve().parent / ARTWORK_NAME
    if not artwork.is_file():
        print(f"artwork not found beside main.py: {artwork}", file=sys.stderr)
        return 1
    payload = artwork.read_bytes()
    if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        print("artwork is not a PNG file", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT_DIR / ARTWORK_NAME
    destination.write_bytes(payload)
    # The grader reads outputs as a different user; a tight umask would
    # leave the file 0660, so widen it explicitly before exiting.
    destination.chmod(0o644)
    print(f"delivered {destination} ({len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(deliver())
