"""Build the personal WorkBuddy package from the indexed enterprise skill."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[3]
SOURCE = "rewrite-chinese"
TARGET = "rewrite-in-my-voice"
TITLE = "按我的口吻改写去AI味"
EN = "Rewrite Chinese in My Voice"
SUMMARY = "把文章、随笔和工作汇报改得像你自己写的。参考你的旧稿和亲自修改的句子，去掉套话，核对原意。"
FIELDS = {
    "name": TARGET,
    "display_name": TITLE,
    "display_name_en": EN,
    "description": "改写中文文章、随笔、汇报和文案，去AI味，保留原意。按用途参考本人的旧作和亲改稿，按需学习、暂停或撤销写作习惯。支持多稿选择和独立审读。 Rewrite Chinese drafts in my own voice.",
    "description_zh": SUMMARY,
    "description_en": "Use my past writing and edits to remove stock phrasing from Chinese drafts while keeping the meaning.",
    "examples_zh": [
        "这是两篇我写的旧稿。帮我把下面这篇文章改得像我写的，去掉套话。",
        "这段随笔结尾太像在讲道理。帮我改自然些，别删掉我当时的感受。",
        "开启我的周报档案。对照初稿和我亲自改过的定稿，记住我怎么写周报。",
    ],
    "examples_en": [
        "Here are two pieces I wrote. Rewrite this article in my voice and cut stock phrases.",
        "Make this essay ending sound less preachy without losing what I felt at the time.",
        "Enable my weekly report profile. Learn from the draft and my own final edits.",
    ],
}


def build(out):
    import yaml

    rows = json.loads((ROOT / "index.json").read_text())["skills"]
    row = next(r for r in rows if r["slug"] == SOURCE)
    package = ROOT / row["file"]
    if row["release"]["account"] != "enterprise" or hashlib.sha256(package.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError("Enterprise source mismatch")
    dest = out / f"{TARGET}-{row['version']}.zip"
    with ZipFile(package) as src:
        files = {n.removeprefix(SOURCE + "/"): src.read(n) for n in src.namelist()}
    meta = json.loads(files["release.json"])
    parts = files["SKILL.md"].decode().split("---\n", 2)
    header = yaml.safe_load(parts[1])
    if header["name"] != meta["name"] or meta["name"] != SOURCE or header["version"] != row["version"]:
        raise ValueError("Inconsistent source metadata")
    body = parts[2].replace("# " + header["display_name"] + "\n", "# " + TITLE + "\n", 1)
    header.update(FIELDS)
    meta.update(name=TARGET, displayName={"zh": TITLE, "en": EN})
    files["release.json"] = (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode()
    files["SKILL.md"] = ("---\n" + yaml.safe_dump(header, allow_unicode=True, sort_keys=False, width=1024)
                         + "---\n" + body).encode()
    for path in ("scripts/profile.py", "references/learn.md"):
        files[path] = files[path].replace(b".rewrite-chinese", b".rewrite-in-my-voice")
    with ZipFile(dest, "x") as z:
        for path, data in sorted(files.items()):
            if SOURCE.encode() in data:
                raise ValueError(f"Stale enterprise ID in {path}")
            entry = ZipInfo(f"{TARGET}/{path}", (2026, 12, 26, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED)
    return dest


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
