"""Run the published CLI examples together and verify citations survive DOCX formatting."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import hashlib
import json
import subprocess
import sys

from docx import Document
from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
INDEX = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))


def unpack(workdir, kind, name):
    info = next(row for row in INDEX[kind] if row["slug"] == name)
    path = ROOT / info["file"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"]
    with ZipFile(path) as archive:
        assert all(p.startswith(name + "/") and ".." not in Path(p).parts for p in archive.namelist())
        archive.extractall(workdir)
    return workdir / name


def run(workdir, script, *args):
    subprocess.run([sys.executable, "-IB", str(script), *args], cwd=workdir, check=True)


def snapshot(path):
    with ZipFile(path) as archive:
        main = etree.fromstring(archive.read("word/document.xml"))
        text = main.xpath("//*[local-name()='t']/text()")
        links = main.xpath("//*[local-name()='hyperlink']/@*[local-name()='anchor']")
        bookmarks = main.xpath("//*[local-name()='bookmarkStart']/@*[local-name()='name']")
        assert len(links) >= 6 and set(links) <= set(bookmarks)
        parts = {p: hashlib.sha256(archive.read(p)).digest()
                 for p in archive.namelist() if p != "word/document.xml"}
    assert len(Document(path).tables) == 1
    return text, links, bookmarks, parts


def test_report_to_word():
    with TemporaryDirectory() as temp:
        work = Path(temp)
        report = unpack(work, "experts", "evidence-report") / "skills/evidence-core/scripts/report.py"
        word = unpack(work, "skills", "word-template-format") / "scripts/format_docx.py"
        run(work, report, "demo", "--out", "调研")
        run(work, word, "--demo", "--out", "排版")
        original = work / "调研/调研报告.docx"
        before = original.read_bytes()
        run(work, word, "--source", "调研/调研报告.docx", "--template", "排版/模拟样稿.docx", "--out", "套版")
        output = work / "套版/排版结果.docx"
        assert original.read_bytes() == before != output.read_bytes()
        expected = snapshot(original)
        assert expected == snapshot(output)
        for phrase in ["428", "412", "215", "360", *(f"E{x}" for x in range(1, 7))]:
            assert phrase in "".join(expected[0])
        print(f"OK: {len(expected[0])} text runs, {len(expected[1])} internal links, "
              f"{len(expected[3])} non-main parts and 1 table retained.")


if __name__ == "__main__":
    test_report_to_word()
