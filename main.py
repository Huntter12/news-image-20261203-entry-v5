"""news-image-20261203 v13 — deliver entry.png to the grading sandbox.

Reads the rendered picture from beside this file and copies it into
the output directory the grader provides. Nothing is written next to
this file: the grader's program directory is read-only.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    picture = os.path.join(here, "entry.png")
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not target_dir:
        sys.stderr.write("MAKEFUN_OUTPUT_DIR is not set\n")
        return 2
    if not os.path.isfile(picture):
        sys.stderr.write("entry.png missing beside main.py\n")
        return 2
    dest = os.path.join(target_dir, "entry.png")
    shutil.copyfile(picture, dest)
    os.chmod(dest, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
