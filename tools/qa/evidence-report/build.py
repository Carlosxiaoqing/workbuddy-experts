"""Build a reproducible ZIP using only checked-in package assets."""

import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

SOURCE = Path(__file__).resolve().with_name("src")
ROOT = SOURCE.parents[3]
PACKAGE = ROOT / "experts/evidence-report/evidence-report-1.0.0.zip"
ASSETS = [
    ".codebuddy-plugin/plugin.json",
    "README.md",
    "agents/evidence-report.md",
    "skills/evidence-core/SKILL.md",
    "skills/evidence-core/scripts/report.py",
    "skills/evidence-core/references/guide.md",
    "skills/evidence-core/references/plan.json",
    "skills/evidence-core/references/requirements.txt",
    "skills/evidence-core/references/站点月报.pdf",
    "skills/evidence-core/references/值班交接.docx",
    "skills/evidence-core/references/试点访谈.md",
]


def build(path):
    files = {n: (SOURCE / n).read_bytes() for n in ASSETS}
    files["avatars/expert.png"] = (ROOT / "tools/listing/assets/evidence-report.png").read_bytes()
    with ZipFile(path, mode="x") as z:
        for name, data in sorted(files.items()):
            info = ZipInfo("evidence-report/" + name, (2026, 12, 26, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="从固定清单创建发行包，拒绝覆盖。")
    cli.add_argument("output", type=Path, help="尚不存在的目标 ZIP 路径")
    build(cli.parse_args().output)
