"""Entry point for the news-image-20261203 v12 front page.

Copies the rendered entry.png into the make.fun output directory.
Standard library only — nothing here needs Pillow or the network.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", os.path.join(HERE, "out"))
    os.makedirs(target, exist_ok=True)
    dest = os.path.join(target, "entry.png")
    shutil.copyfile(SOURCE, dest)
    print("copied entry.png to %s" % dest)


if __name__ == "__main__":
    main()
