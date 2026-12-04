#!/usr/bin/env python3
"""news-image-20261203 v15 — grader-safe entrypoint (stdlib only).

Reads entry.png from beside this file and copies it, byte-identical, to
os.environ["MAKEFUN_OUTPUT_DIR"]/entry.png with mode 0644. It NEVER
writes back to its own directory: in the grader sandbox /bot is
read-only, and writing there exits 1 and rejects the entry (the NI04 v2
lesson). If MAKEFUN_OUTPUT_DIR is unset, falls back to a local ./out
directory so the file still runs standalone.
"""

import hashlib
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(here, "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    with open(dst, "rb") as f:
        print("entry.png md5 %s bytes %d" % (hashlib.md5(f.read()).hexdigest(),
                                             os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
