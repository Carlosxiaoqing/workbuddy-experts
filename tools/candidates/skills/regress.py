"""Run existing behavioral suites in a temporary workspace pointed to the new package IDs and hashes."""

from pathlib import Path
import hashlib, json, shutil, re, sys, subprocess, tempfile, os, concurrent.futures
from zipfile import ZipFile

here = Path(__file__).resolve().parent
repo = here.parents[2]
scratch = tempfile.TemporaryDirectory(prefix="offline-", dir=here)
work = Path(scratch.name)


def read(p):
    return json.loads(p.read_text())


meta = read(here / "metadata.json")
idx = read(repo / "index.json")
old = {r["slug"]: r for r in idx["skills"]}
tgt = work / "tools"
tgt.mkdir()
for name in ("batch", "decks"):
    shutil.copytree(repo / "tools" / name, tgt / name)
shutil.copytree(
    repo / "skills/exact-duplicate-files", work / "skills/exact-duplicate-files"
)
for row in meta:
    if row["source_slug"] != row["slug"]:
        continue
    slug = row["slug"]
    prev = old[slug].copy()
    if slug == "course-progress-companion":
        continue
    path = work / "skills" / slug / (slug + "-" + row["version"] + ".zip")
    path.parent.mkdir(parents=True)
    shutil.copy2(repo / "candidates" / row["file"], path)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
    old[slug].update(
        sha256=row["sha256"],
        version=row["version"],
        file=str(path.relative_to(work)),
        display_name_zh=row["title"],
    )
    dest = tgt / "qa" / slug
    if not (repo / "tools/qa" / slug).is_dir():
        continue
    shutil.copytree(repo / "tools/qa" / slug, dest)
    for p in [*dest.glob("verify*.py"), *(dest / "expected").glob("*.md")]:
        txt = p.read_text()
        txt = (
            txt.replace(prev["version"], row["version"])
            .replace(prev["sha256"], row["sha256"])
            .replace(prev["display_name_zh"], row["title"])
        )
        p.write_text(txt.replace("Local EML Evidence Index", row["display_name_en"]))
    if slug == "excel-merge-review":
        with ZipFile(path) as z:
            for rel in ("SKILL.md", "release.json"):
                (dest / "src" / rel).write_bytes(z.read(slug + "/" + rel))
(work / "index.json").write_text(json.dumps(idx, ensure_ascii=False))
jobs = [
    ("decks/test_workflows.py", "Restyle"),
    ("batch/test_packages.py",),
    ("qa/rewrite-chinese/verify_voice.py", "--personal"),
]
jobs += [
    (str(p.relative_to(tgt)),)
    for p in sorted((tgt / "qa").glob("*/*.py"))
    if p.name.startswith("verify") and p.name != "verify_accounts.py"
]
jobs += [("qa/rewrite-chinese/verify_accounts.py",)]


def job(cmd):
    test = [sys.executable, "-IB", str(tgt / cmd[0]), *cmd[1:]]
    res = subprocess.run(
        test,
        cwd=work,
        env={**os.environ, "TMPDIR": str(work)},
        text=True,
        capture_output=True,
        timeout=180,
    )
    result = res.stdout + res.stderr
    (work / ("-".join(cmd).replace("/", "_") + ".log")).write_text(result)
    counts = re.findall(r"Ran (\d+) tests", result)
    line = {
        "test": " ".join(cmd),
        "checks": int(counts[0]) if counts else 0,
        "result": res.returncode,
    }
    print(line, result[-270:] if res.returncode else "", flush=True)
    return line


with concurrent.futures.ThreadPoolExecutor(4) as pool:
    stats = list(pool.map(job, jobs))
print(
    sum(t["checks"] for t in stats),
    "tests",
    sum(1 for t in stats if t["result"]),
    "failing suites",
)
assert sum(t["checks"] for t in stats) >= 429, "Missing tests"
assert not any(t["result"] for t in stats)
