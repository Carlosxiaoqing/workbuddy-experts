from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import hashlib, subprocess, sys, json, re, os, runpy, concurrent.futures

here = Path(__file__).resolve().parent
cases = runpy.run_path(str(here / "personal/catalog.py"))["ITEMS"]
meta = json.loads((here / "metadata.json").read_text())
repo = here.parents[2]
out = Path(os.environ["PERSONAL_EXAMPLES"]) if os.getenv("PERSONAL_EXAMPLES") else None
if out:
    out.mkdir(exist_ok=False, parents=True)


def go(row):
    name = cases[row["source_slug"]][0]
    py = (
        os.getenv("WORD_PYTHON", sys.executable)
        if name in ("style", "cost")
        else sys.executable
    )
    with TemporaryDirectory(dir=here) as t:
        wd = Path(t)
        p = repo / "candidates" / row["file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row["sha256"]
        with ZipFile(p) as z:
            z.extractall(wd)
        entry = wd / row["slug"] / ("scripts/" + name + ".py")

        def call(*args):
            return subprocess.run(
                [py, "-IB", entry, *args],
                capture_output=True,
                text=True,
                cwd=wd,
                timeout=75,
                env={**os.environ, "TMPDIR": str(wd)},
            )

        target = wd / "data.html"
        r = call("--demo", "--out", target)
        if r.returncode:
            print(name, "FAILED", r.stderr[-250:], flush=True)
            return False
        page = target.read_text()
        assert "<title>" in page and "<h1>" in page
        if out:
            (out / (row["title"] + ".html")).write_bytes(target.read_bytes())
        assert (
            call("--demo", "--out", target).returncode != 0
            and target.read_text() == page
        )
        assert (
            call("--input", "missing", "--out", wd / "no.html").returncode != 0
            and not (wd / "no.html").exists()
        )
        assert (
            call("--input", target, "--demo", "--out", wd / "mixed.html").returncode
            != 0
        )
        refs = entry.parent.parent / "references"
        paths = []
        if name == "mail":
            paths = [refs / "demo-inquiry.eml", refs / "demo-reply.eml"]
        if name == "time":
            data = json.loads((refs / "demo.json").read_text())["cases"][0]
            for v in data["views"]:
                v.pop("expected", None)
            source = wd / "zones.json"
            source.write_text(
                json.dumps(
                    {
                        "schema": 1,
                        "cases": [data, dict(data, local_start="2026-12-24T10:00")],
                    }
                )
            )
            paths = [source]
        if name == "photos":
            paths = [refs / "demo-alpha.png"]
        if name in ("list", "badges"):
            source = wd / "姓名.csv"
            source.write_text("姓名,编号\n王先生,001\n<q>,002\n")
            paths = [source] + (
                ["--key", "编号", "--name-column", "姓名"] if name == "list" else []
            )
        if name == "talk":
            from pptx import Presentation

            doc = Presentation()
            for i in range(3):
                s = doc.slides.add_slide(doc.slide_layouts[0])
                s.shapes.title.text = f"页面 {i+1}"
                s.notes_slide.notes_text_frame.text = "CONFIDENTIAL"
                if i == 1:
                    s._element.set("show", "0")
            source = wd / "3.pptx"
            doc.save(source)
            paths = [source, "--minutes", "5"]
        if name == "travel":
            paths = [refs / "sample-1.pdf", refs / "sample-2.pdf"]
        if name == "verifyfiles":
            f = wd / "1.txt"
            g = wd / "2.txt"
            f.write_bytes(b"same")
            g.write_bytes(b"same")
            paths = [f, "--copies", g]
        if name == "style":
            subprocess.run(
                [
                    py,
                    "-IB",
                    entry.parent / "format_docx.py",
                    "--demo",
                    "--out",
                    wd / "doc",
                ],
                check=True,
                capture_output=True,
            )
            paths = [wd / "doc/模拟原稿.docx", wd / "doc/模拟样稿.docx"]
        if name == "cost":
            paths = [repo / "tools/qa/image-pdf-to-excel/分店报价.pdf"]
        actual = wd / "actual.html"
        before = [
            (v, hashlib.sha256(v.read_bytes()).hexdigest())
            for v in paths
            if isinstance(v, Path)
        ]
        result = call("--input", *paths, "--out", actual)
        assert result.returncode == 0, (name, result.stderr)
        page = actual.read_text()
        assert (
            "模拟材料" not in page and "<q>" not in page and "CONFIDENTIAL" not in page
        )
        expected = {
            "mail": "E001 → E002",
            "time": "M01",
            "photos": "data:image/png",
            "list": "签到表 2 人",
            "badges": "生成 2 张",
            "talk": "05:00",
            "travel": "480.50",
            "verifyfiles": "已改名，内容一致",
            "style": "7 处属性差异",
            "cost": "行金额偏差",
        }[name]
        assert expected in page, (name, page[-590:])
        for path, digest in before:
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        if name == "talk":
            assert "第 2 页" not in page and "第 3 页" in page
        if name == "cost":
            scan = wd / "scanned.html"
            result = call(
                "--input", paths[0].parent / "扫描.pdf", "--ocr", "--out", scan
            )
            assert (
                result.returncode == 0 and "行金额偏差" in scan.read_text()
            ), result.stderr
        return True


with concurrent.futures.ThreadPoolExecutor(4) as pool:
    result = list(pool.map(go, [r for r in meta if r["change"] == "new"]))
assert len(result) == 10 and all(result)

print("10 personal packages passed 51 scenarios, including scan OCR.")
