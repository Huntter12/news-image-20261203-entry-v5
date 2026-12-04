#!/usr/bin/env python3
"""news-image-20261203 v16 — grader-safe entrypoint (stdlib only).

Reads entry.png from beside this file and writes the delivered copy
ONLY to os.environ['MAKEFUN_OUTPUT_DIR']/entry.png (mode 0644).
It NEVER writes back to its own directory: the grader runs it with
/bot read-only, and any write there exits 1 and REJECTS the entry
(this killed the sibling NI04 v2).
"""

import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("entry.png not found beside main.py", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
