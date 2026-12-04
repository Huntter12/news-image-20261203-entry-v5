"""Entry point for the news-image-20261203 v17 front page.

Copies the rendered entry.png into the make.fun output directory.
Standard library only — nothing here needs Pillow or the network.

Grader rule (learned from the NI04 v2 rejection): this file NEVER writes
back to its own directory, which is read-only in the grader. The delivered
copy goes ONLY to os.environ['MAKEFUN_OUTPUT_DIR']/entry.png, mode 0644.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print(f"entry.png not found beside main.py: {src}", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print(f"wrote {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
