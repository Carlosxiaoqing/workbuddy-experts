"""Check paired packages in an isolated home and replay the archived ballots."""

import json
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
rows = {r["slug"]: r for r in json.loads((ROOT / "index.json").read_text())["skills"]}
with ZipFile(HERE / "trio/evaluation.zip") as archive:
    ballots = json.loads(archive.read("selection.json"))
assert len(ballots) == 30


def profile(script, op):
    command = [sys.executable, "-IB", str(script), op, "--author", "me", "--scene", "周报"]
    return json.loads(subprocess.check_output(command, env={**os.environ, "HOME": str(home)}))


with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    scripts = []
    titles = set()
    for slug, account in (("rewrite-chinese", "enterprise"), ("rewrite-in-my-voice", "personal")):
        row = rows[slug]
        assert row["release"]["account"] == account
        titles.add(row["display_name_zh"])
        with ZipFile(ROOT / row["file"]) as z:
            scripts.append(z.extract(slug + "/scripts/profile.py", home))
            resolve = runpy.run_path(z.extract(slug + "/scripts/select_draft.py", home))["resolve"]
            for case, record in ballots.items():
                assert resolve(record["input"]) == record["result"], (account, case)
    assert len(titles) == 2
    profile(scripts[0], "enable")
    assert profile(scripts[0], "use")["enabled"] and not profile(scripts[1], "use")["enabled"]
    profile(scripts[1], "enable")
    profile(scripts[0], "pause")
    assert not profile(scripts[0], "use")["enabled"] and profile(scripts[1], "use")["enabled"]
    print("Two independent profiles. Both packages replayed all 30 selections.")
