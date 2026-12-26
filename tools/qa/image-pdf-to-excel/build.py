"""Create a deterministic WorkBuddy skill archive from an explicit allowlist."""
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SOURCE = Path(__file__).resolve().parent / "src"
FILES = ("SKILL.md", "release.json", "references/demo.json", "references/transcribe.md", "scripts/tables.py")
if __name__ == "__main__":
    with ZipFile(sys.argv[1], "x") as archive:
        for filename in FILES:
            info = ZipInfo("image-pdf-to-excel/" + filename)
            info.create_system = 3
            archive.writestr(info, (SOURCE / filename).read_bytes(), compress_type=ZIP_DEFLATED)
