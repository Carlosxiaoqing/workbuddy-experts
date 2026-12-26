"""Reproducibly package the Word skill. Refuse to replace an existing file."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import sys

SOURCE = Path(__file__).resolve().parent / "src"
FILES = ("SKILL.md", "release.json", "scripts/format_docx.py")
if __name__ == "__main__":
    with ZipFile(sys.argv[1], "x") as archive:
        for filename in FILES:
            info = ZipInfo("word-template-format/" + filename)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (SOURCE / filename).read_bytes(), compress_type=ZIP_DEFLATED)
