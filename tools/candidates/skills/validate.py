"""Rebuild candidates and check ZIPs, search fields, artwork and optional WorkBuddy checks."""

import argparse
from collections import Counter
from pathlib import Path
import hashlib
import json
import os
import runpy
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CANDIDATES = ROOT / "candidates"
DEFAULT_VALIDATOR = Path(
    "/Applications/WorkBuddy.app/Contents/Resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/skill-creator/scripts/quick_validate.py"
)
layout = runpy.run_path(str(ROOT / "tools/sync_package.py"))["validate_skill_layout"]
links = runpy.run_path(str(ROOT / "tools/verify_asset_readmes.py"))[
    "verify_skill_links"
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_icons(manifest):
    seen = set()
    custom = set()
    for row in manifest:
        slug = row["slug"]
        icon = HERE / "icons" / (slug + ".png")
        if icon.is_file():
            custom.add(icon.name)
        else:
            icon = ROOT / "tools/listing/assets" / (slug + ".png")
        assert icon.stat().st_size < 500000, icon
        with Image.open(icon) as image:
            assert image.size == (512, 512) and image.format == "PNG", icon
            image.verify()
        assert sha(icon) not in seen, icon
        seen.add(sha(icon))
    assert (
        custom == {f.name for f in (HERE / "icons").glob("*.png")} and len(custom) == 12
    )


def check_release(row, folder, wb):
    slug = row["slug"]
    suffix = {"enterprise": "企业版", "personal": "个人版"}[row["account"]]
    assert row["file"] == f"{suffix}/{row['display_name_zh']}-{row['version']}-{suffix}.zip"
    archive = CANDIDATES / row["file"]
    assert (
        sha(archive) == row["sha256"] and archive.stat().st_size == row["size_bytes"]
    ), archive
    layout(archive)
    with ZipFile(archive) as z:
        names = z.namelist()
        assert z.testzip() is None and len(names) == len(set(names))
        assert all(
            n.startswith(slug + "/")
            and ".." not in Path(n).parts
            and not stat.S_ISLNK(z.getinfo(n).external_attr >> 16)
            for n in names
        )
        links(z)
        z.extractall(folder)
    home = folder / slug
    if wb:
        ok, msg = wb(home)
        assert ok, (slug, msg)
    fm = yaml.safe_load(
        (home / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]
    )
    release = json.loads((home / "release.json").read_bytes())
    assert fm["name"] == slug == release["name"]
    assert fm["version"] == row["version"] == release["version"]
    assert fm["display_name"] == row["title"] == release["displayName"]["zh"]
    assert (
        fm["display_name_en"] == row["display_name_en"] == release["displayName"]["en"]
    )
    assert (
        fm["description_zh"] == row["description"]
        and 40 <= len(row["description"]) <= 50
    )
    assert len(row["title"].encode("utf-16-le")) <= 30
    assert all(kw in fm["description"] for kw in row["keywords"])
    assert len(set(fm["examples_zh"])) == len(set(fm["examples_en"])) == 3
    assert fm["examples_zh"] == row["examples"]
    for f in home.rglob("*.py"):
        compile(f.read_bytes(), str(f), "exec")
    if slug == "course-progress-companion":
        # This legacy skill is checked statically only. Never start its browser runtime.
        m = json.loads((home / "package-manifest.json").read_bytes())
        assert m["version"] == fm["version"]
        for name, digest in m["files"].items():
            assert sha(home / name) == digest
        for name, digest in json.loads(
            (home / "runtime-manifest.json").read_bytes()
        ).items():
            assert sha(home / "runtime" / name) == digest


def main():
    if not __debug__:
        sys.exit("Assertions are required. Run Python without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run offline behavior tests against the trusted ZIPs, excluding the course runtime.",
    )
    parser.add_argument(
        "--require-workbuddy",
        action="store_true",
        help="Fail when no installed WorkBuddy validator is available.",
    )
    args = parser.parse_args()
    validator = Path(os.environ.get("WB_QUICK_VALIDATE", str(DEFAULT_VALIDATOR)))
    wb = None
    if validator.is_file():
        wb = runpy.run_path(str(validator))["validate_skill"]
    elif args.require_workbuddy or "WB_QUICK_VALIDATE" in os.environ:
        sys.exit(
            "Missing WorkBuddy validator. Set WB_QUICK_VALIDATE to the installed quick_validate.py."
        )
    manifest = json.loads((HERE / "metadata.json").read_bytes())
    assert Counter(r["account"] for r in manifest) == {"enterprise": 11, "personal": 11}
    assert (
        len({r["slug"] for r in manifest}) == len({r["title"] for r in manifest}) == 22
    )
    check_icons(manifest)
    with TemporaryDirectory(dir=HERE) as temp:
        tmp = Path(temp)
        generated = runpy.run_path(str(HERE / "build.py"))["build"](ROOT, tmp / "build")
        assert (
            generated == manifest
        ), "Rebuilt metadata differs from the committed candidate metadata"
        for row in manifest:
            check_release(row, tmp / "check", wb)
            assert (CANDIDATES / row["file"]).read_bytes() == (
                tmp / "build" / row["file"]
            ).read_bytes(), row["file"]
    print(
        "Verified 22 candidate ZIPs, reproducible builds and 22 distinct icons.",
        flush=True,
    )
    print(
        (
            "Installed WorkBuddy validator: 22 passed."
            if wb
            else "Installed WorkBuddy validator: NOT RUN."
        ),
        flush=True,
    )
    if args.full:
        for name in ("regress.py", "test_personal.py"):
            subprocess.run([sys.executable, "-IB", str(HERE / name)], check=True)


if __name__ == "__main__":
    main()
