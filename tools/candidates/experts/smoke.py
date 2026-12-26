"""Run offline end-to-end examples through released CLI entry points."""

import sys, os, json, subprocess, hashlib, tempfile, re
from pathlib import Path as P
from zipfile import ZipFile

BASE = P(__file__).resolve().parent
ROOT = BASE.parents[2]
CASES = {
    "xhs-tool-promoter": ("make_cards.py", "examples/cards.json --output OUT"),
    "ashare-daily-recap": ("fetch_recap.py", "--offline --list"),
    "requirement-companion": ("test_package.py", "-v"),
    "xhs-review-planner": ("review_notes.py", "examples/review-input.json --output OUT"),
    "supplier-quote-reviewer": ("review.py", "--demo --out OUT.html"),
    "douyin-account-recut-coach": ("analyze.py", "--demo --output-dir OUT"),
    "markdown-link-handoff": ("check_links.py", "--demo --output-dir OUT"),
    "duplex-scan-assembler": ("assemble.py", "--demo --output-dir OUT"),
    "csv-list-reconciliation": ("reconcile.py", "--demo --out OUT"),
    "decision-brief-deck": ("operations.py", "--demo --out OUT.pptx"),
    "office-handoff-auditor": ("audit.py", "--full-demo --out OUT.html"),
}


def smoke(r):
    s = r["slug"]
    package = ROOT / "candidates" / r["file"]
    assert r["sha256"] == hashlib.sha256(package.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(dir=BASE) as t:
        d = P(t)
        with ZipFile(package) as z:
            z.extractall(d)
        script, args = CASES[s]
        (f,) = list((d / s).rglob(script))
        cwd = f.parents[1]
        py = (
            os.environ.get("DUPLEX_PYTHON", sys.executable)
            if s == "duplex-scan-assembler"
            else sys.executable
        )
        if s == "requirement-companion":
            py = os.environ.get("DOCUMENT_PYTHON", sys.executable)
        env = {**os.environ, "HOME": t, "TMPDIR": t, "ASHARE_RECAP_CACHE": str(d / "cache")}
        args = [x.replace("OUT", str(d / "outputs")) for x in args.split()]
        p = subprocess.run(
            [py, "-IB", f, *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=60
        )
        logs = (p.stdout + p.stderr).replace(t, "[tmp]")
        if p.returncode:
            print(s, p.returncode, logs[:550], logs[-380:])
        files = [
            g.name
            for g in d.rglob("*")
            if g.is_file() and g.relative_to(d).parts[0].startswith("outputs")
        ]
        ok = not p.returncode and (
            bool(files) or s in ("ashare-daily-recap", "requirement-companion") and logs
        )
        print(s, bool(ok), files[:6], logs[-135:].strip(), flush=True)
        return {
            "slug": s,
            "entry": script,
            "files": files,
            "ok": bool(ok),
            "sha256": r["sha256"],
            "log": logs[-2000:],
        }


if __name__ == "__main__":
    rows = [
        smoke(r)
        for r in json.loads((BASE / "metadata.json").read_text())
        if r["account"] == "enterprise"
    ]
    assert len(rows) == 11 and all(x["ok"] for x in rows)
    print(len(rows), "enterprise release tests passed")
