"""Check the staged expert archives. By default only read JSON and ZIP files."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOLDERS = {"enterprise": "企业版", "personal": "个人版"}


def require(value, context):
    if not value:
        raise SystemExit(f"Expert candidate validation failed for {context}")


def verify():
    records = json.loads((HERE / "metadata.json").read_text(encoding="utf-8"))
    seen, titles = set(), set()
    counts = {key: 0 for key in FOLDERS}
    for row in records:
        slug, version, account = row["slug"], row["version"], row["account"]
        folder = FOLDERS[account]
        path = Path(row["file"])
        require(len(path.parts) == 2 and path.parts[0] == folder, slug)
        require(path.name == f"{row['title']}-{version}-{folder}.zip", slug)
        require(row["kind"] == "expert" and slug not in seen and row["title"] not in titles, slug)
        require((slug == row["source_slug"]) == (account == "enterprise"), slug)
        require(0 < len(row["title"].encode("utf-16-le")) <= 30, slug)
        require(40 <= len(row["description"]) <= 50, slug)
        package = ROOT / "candidates" / path
        require(package.is_file() and not package.is_symlink(), path)
        require(package.stat().st_size == row["size_bytes"], path)
        require(hashlib.sha256(package.read_bytes()).hexdigest() == row["sha256"], path)
        with ZipFile(package) as z:
            names = z.namelist()
            require(z.testzip() is None and len(names) == len(set(names)), path)
            require(
                all(
                    x.startswith(slug + "/") and ".." not in Path(x).parts and "\\" not in x
                    for x in names
                ),
                path,
            )
            manifest = json.loads(z.read(f"{slug}/.codebuddy-plugin/plugin.json"))
            require(manifest["name"] == manifest["plugin"] == manifest["agentName"] == slug, slug)
            require(
                manifest["version"] == version and manifest["categoryId"] == row["categoryId"], slug
            )
            for label, field in (
                ("displayName", "display_name"),
                ("displayDescription", "description"),
            ):
                require(
                    all(manifest[label][lang] == row[f"{field}_{lang}"] for lang in ("zh", "en")),
                    slug,
                )
            require(
                manifest["displayName"]["zh"] == row["title"]
                and manifest["displayDescription"]["zh"] == row["description"],
                slug,
            )
            require(manifest["defaultInitPrompt"] == manifest["quickPrompts"][0], slug)
            require(manifest["keywords"] == row["keywords"], slug)
            for key, field in (("tags", "tags"), ("quickPrompts", "examples")):
                require([x["zh"] for x in manifest[key]] == row[field], slug)
                require(len(set(row[field])) == 3 and len(manifest[key]) == 3, slug)
                require(all(x["en"].strip() for x in manifest[key]), slug)
            require(f'{slug}/{manifest["avatar"]}' in names, slug)
            require(
                manifest["agents"] == [f"./agents/{slug}.md"]
                and f"{slug}/agents/{slug}.md" in names,
                slug,
            )
            require(
                manifest["skills"]
                and all(
                    f"{slug}/{x.removeprefix('./')}/SKILL.md" in names for x in manifest["skills"]
                ),
                slug,
            )
        seen.add(slug)
        titles.add(row["title"])
        counts[account] += 1
    require(counts == {"enterprise": 11, "personal": 9}, counts)
    print("20 expert candidates passed ZIP, SHA-256, identity and listing checks.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run the builder and isolated demonstration scripts from trusted candidates.",
    )
    args = parser.parse_args()
    verify()
    if args.full:
        for tool in ("build.py", "smoke.py", "test_personal.py"):
            python = (
                os.environ.get("DOCUMENT_PYTHON", sys.executable)
                if tool == "test_personal.py"
                else sys.executable
            )
            subprocess.run([python, "-IB", str(HERE / tool)], check=True)
