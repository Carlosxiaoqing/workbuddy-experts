"""Replay accepted synthetic evidence with the shipped skill, using an isolated HOME."""

import sys, json, subprocess, os, tempfile, hashlib
from pathlib import Path
from zipfile import ZipFile

base = Path(__file__).resolve().parent
read = lambda p: json.loads((base / p).read_text())
with tempfile.TemporaryDirectory() as temp:
    folder = Path(temp)
    pkg = Path(sys.argv[1])
    digest = hashlib.sha256(pkg.read_bytes()).hexdigest()
    examples = (
        digest == "5ad6f278c6ac18897716f3144176ad04bdcac9e683c5fa6f3895e427af6d2e85"
    )
    assert (
        examples
        or digest == (base / "freeze.txt").read_text().splitlines()[-1].split()[0]
    )
    with ZipFile(pkg) as z:
        script = z.extract("rewrite-chinese/scripts/profile.py", folder)

    def call(op, i=None, ev=None):
        args = [
            sys.executable,
            "-IB",
            script,
            op,
            "--author",
            letter,
            "--scene",
            h["genre"],
        ]
        if i:
            args += ["--doc", str(i)]
        return json.loads(
            subprocess.run(
                args,
                env={**os.environ, "HOME": str(folder)},
                input=json.dumps(ev, ensure_ascii=False),
                text=True,
                capture_output=True,
                check=True,
            ).stdout
        )

    for h in read("history.json"):
        letter = h["author"]
        call("enable")
        if examples:
            call("examples-on")
        for i, ev in enumerate(read("events.json")[letter], 1):
            assert all(h["pairs"][i - 1][k] == ev[k] for k in ("before", "after"))
            call("learn", i, ev)
            state = call("show")
            if examples:
                assert state.pop("example_ids") == [str(x) for x in range(1, i + 1)]
                assert call("use")["examples"] == h["pairs"][:i]
            assert state == read("curves.json")[letter][i - 1]
        print(letter, len(call("use")["rules"]))
