"""Build only the reviewed distribution files, reproducibly, outside the index."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

SRC = Path(__file__).resolve().parent / "src"
FILES = ("SKILL.md", "release.json", "references/east.csv", "references/west.csv", "scripts/merge.py")
if __name__ == "__main__":
    with ZipFile(sys.argv[1], "x") as z:
        for name in FILES:
            info = ZipInfo("excel-merge-review/" + name)
            info.create_system = 3
            z.writestr(info, (SRC / name).read_bytes(), compress_type=ZIP_DEFLATED)
