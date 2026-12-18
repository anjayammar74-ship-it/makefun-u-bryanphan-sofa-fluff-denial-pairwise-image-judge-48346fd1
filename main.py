#!/usr/bin/env python3
"""Sofa Fluff Denial (iteration): a golden retriever swearing an oath amid
exploded sofa-cushion fluff, a cat witness pointing at him. Writes the
finished 1024x1024 cartoon (entry.png, shipped beside this file) to
/output/entry.png for the pairwise image judge. Standard library only."""
import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print(f"missing artwork: {src}", file=sys.stderr)
        return 1
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)  # grader reads as another user; umask may give 0660
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
