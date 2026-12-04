#!/usr/bin/env python3
"""news-image-20261203 v14 — delivery entrypoint.

Reads entry.png from beside this file and writes the delivered copy to
$MAKEFUN_OUTPUT_DIR/entry.png (mode 0644). Never writes to its own
directory: /bot is read-only in the grader sandbox.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    if not os.path.isfile(src):
        print("entry.png not found beside main.py", file=sys.stderr)
        return 1
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
