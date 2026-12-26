"""Black-box release checks. Only the extracted ZIP entry point can perform formatting."""

import argparse
import base64
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT, CONTENT_TYPE as CT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches

HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parents[2] / "skills/word-template-format/word-template-format-1.0.0.zip"
OUT = "排版结果.docx"
CHECK = "排版核对清单.md"
ENTRY = "word-template-format/scripts/format_docx.py"
MAIN = "word/document.xml"
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
WNS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def make_source(path):
    d = Document()
    d.sections[0].header.paragraphs[0].text = "原件页眉"
    d.sections[0].footer.paragraphs[0].text = "原件页脚"
    d.add_heading("沉浸式阅读活动小结", 0)
    d.add_heading("一、参与情况", 1)
    d.add_heading("（一）下午场", 2)
    d.add_heading("1. 到场时间", 3)
    p = d.add_paragraph("报名 81 人，实际到场 ")
    p.add_run("76 人").bold = True
    p.add_run("，其中首次到访 33 人。")
    p.add_run("2").font.superscript = True
    p.add_run("注意", style="Emphasis")
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), d.part.relate_to("https://example.org/report", RT.HYPERLINK, is_external=True))
    text = OxmlElement("w:t")
    text.text = "活动说明"
    run = OxmlElement("w:r")
    run.append(text)
    link.append(run)
    p._p.append(link)
    ref = OxmlElement("w:footnoteReference")
    ref.set(qn("w:id"), "1")
    p.add_run()._r.append(ref)
    notes = f"""<w:footnotes xmlns:w="{WNS}">
    <w:footnote w:id="-1" w:type="separator"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>
    <w:footnote w:id="0" w:type="continuationSeparator"><w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>
    <w:footnote w:id="1"><w:p><w:r><w:footnoteRef/></w:r><w:r><w:t>测试数据来自模拟登记表。</w:t></w:r></w:p></w:footnote>
    </w:footnotes>"""
    d.part.relate_to(
        Part(PackURI("/word/footnotes.xml"), CT.WML_FOOTNOTES, notes.encode(), d.part.package), RT.FOOTNOTES
    )
    d.add_table(rows=1, cols=1).cell(0, 0).text = "表格中的 00123"
    d.add_picture(BytesIO(PNG), width=Pt(10))
    d.add_paragraph("这是自动编号", style="List Number")
    d.add_paragraph("保留引文", style="Quote")
    for kind in ("begin", None, "end"):
        p = d.add_paragraph("目录中间段" if not kind else "")
        if kind:
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), kind)
            p.add_run()._r.append(fld)
    d.add_paragraph("重新开始正文。")
    d.save(path)


def make_template(path):
    template = Document()
    sec = template.sections[0]
    sec.left_margin = Inches(1.1)
    sec.top_margin = Inches(0.8)
    sec.header.paragraphs[0].text = "禁止迁入样稿页眉"
    normal = template.styles["Normal"]
    normal.font.name = "Arial"
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "仿宋")
    normal.font.size = Pt(11.5)
    normal.paragraph_format.first_line_indent = Pt(20)
    normal.paragraph_format.space_before = Pt(5)
    normal.paragraph_format.line_spacing = 1.5
    template.add_paragraph("样稿正文")
    template.add_paragraph("样稿普通段落")
    for n in range(4):
        p = template.add_heading("样稿章节", n)
        p.runs[0].font.size = Pt(21 - 2 * n)
        p.paragraph_format.space_after = Pt(25 - n)
        p.paragraph_format.line_spacing = Pt(32 - n)
    template.add_paragraph("指定样段").runs[0].font.size = Pt(17)
    template.save(path)


def files(path):
    with ZipFile(path) as z:
        return {k: z.read(k) for k in z.namelist()}


def verify(package, root):
    tests = []

    def check(condition, label):
        if not condition:
            raise AssertionError(label)
        tests.append(label)

    def run(*args, reason=None):
        res = subprocess.run(
            [sys.executable, "-IB", root / ENTRY, *args], cwd=root, capture_output=True, text=True, timeout=45
        )
        if reason:
            check(
                res.returncode and reason in res.stderr and "Traceback" not in res.stderr,
                "rejected: " + str(args) + " " + reason + " actual=" + res.stderr.strip(),
            )
            return
        if res.returncode:
            raise AssertionError(str(args) + "\n" + res.stderr)
        return json.loads(res.stdout)

    subprocess.run([sys.executable, "-IB", HERE / "build.py", root / "new.zip"], check=True)
    check(package.read_bytes() == (root / "new.zip").read_bytes(), "reproducible build")
    with ZipFile(package) as z:
        check(
            sorted(z.namelist())
            == ["word-template-format/SKILL.md", "word-template-format/release.json", ENTRY],
            "entry allowlist",
        )
        z.extractall(root)

    demo = run("--demo", "--out", "demo")
    check(demo["roles"] == {"title": 1, "h1": 2, "body": 3} and demo["retained"] == 0, "demo role split")
    check(Document(root / "demo" / OUT).tables[0].cell(1, 2).text == "29 人", "demo table")
    run("--demo", "--out", "demo", reason="不覆盖")
    run("--source", "bad.doc", "--out", "unused", reason="普通 .docx")
    src = root / "活动 原稿.docx"
    ref = root / "单位 样稿.docx"
    make_source(src)
    make_template(ref)
    before, reference = src.read_bytes(), ref.read_bytes()
    keys = ["--source", src, "--template", ref]
    info = run(*keys, "--inspect")
    check(
        [item["role"] for item in info["source"]]
        == ["title", "h1", "h2", "h3", "body", *(["skip"] * 6), "body"],
        "inspection and multi-paragraph field",
    )
    check(
        "自动编号" in info["source"][6]["lock"] and "图形" in info["source"][5]["lock"],
        "protected paragraphs",
    )
    meta = run(*keys, "--out", "matched")
    check(meta["retained"] == 6 and meta["formatted"] == 6, "preserve vs apply")
    out = root / "matched" / OUT
    report = (root / "matched" / CHECK).read_text(encoding="utf-8")
    d = Document(out)
    paras = d.paragraphs
    original = Document(src)
    check([p.text for p in paras] == [p.text for p in original.paragraphs], "all top-level text")
    check(d.tables[0].cell(0, 0).text == "表格中的 00123", "table keeps leading zero")
    check([p.runs[0].font.size.pt for p in paras[:4]] == [21, 19, 17, 15], "direct title and heading format")
    check([p.paragraph_format.space_after.pt for p in paras[:4]] == [25, 24, 23, 22], "paragraph spacing")
    check([p.paragraph_format.line_spacing.pt for p in paras[:4]] == [32, 31, 30, 29], "exact line spacing")
    body = paras[4]
    r = body.runs[0]
    check(
        r.font.size.pt == 11.5 and r.font.name == "Arial" and r._r.rPr.rFonts.get(qn("w:eastAsia")) == "仿宋",
        "inherited fonts",
    )
    fmt = body.paragraph_format
    check(
        fmt.first_line_indent.pt == 20 and fmt.space_before.pt == 5 and fmt.line_spacing == 1.5,
        "indent and leading",
    )
    check(
        body.runs[1].bold
        and not r.bold
        and body.runs[3].font.superscript
        and body.runs[4].style.name == "Emphasis",
        "bold emphasis, superscript and character style",
    )
    check(body.hyperlinks[0].url == "https://example.org/report", "hyperlink")
    check(len(d.inline_shapes) == 1 and "1 个绘图对象" in report, "inline image")
    check(d.element.xpath("//w:footnoteReference") and "1 个脚注标记" in report, "footnote marker")
    check(
        d.sections[0].left_margin == Inches(1.1) and d.sections[0].top_margin == Inches(0.8), "page margins"
    )
    check(
        d.sections[0].header.paragraphs[0].text == "原件页眉"
        and d.sections[0].footer.paragraphs[0].text == "原件页脚",
        "header and footer",
    )
    old, new = files(src), files(out)
    check(
        "word/footnotes.xml" in old
        and "word/media/image1.png" in old
        and new.keys() == old.keys()
        and all(new[k] == v for k, v in old.items() if k != MAIN),
        "all non-main parts unchanged",
    )
    check(
        all(a._p.xml == b._p.xml for a, b in zip(paras[5:11], original.paragraphs[5:11])),
        "protected paragraph xml",
    )
    check(
        "样稿章节".encode() not in new[MAIN] and "报名" not in report,
        "no template content or source previews",
    )
    normal = run("--source", src, "--out", "default")
    standard = Document(root / "default" / OUT)
    check(
        normal["formatted"] == 6
        and standard.paragraphs[4].runs[0].font.size == Pt(12)
        and standard.paragraphs[0].alignment == 1,
        "no-template styles",
    )
    mapping = root / "map.json"
    mapping.write_text('{"source":{"8":"h2","12":"skip"},"template":{"7":"body"}}')
    run(*keys, "--map", mapping, "--out", "mapped")
    mapped = Document(root / "mapped" / OUT)
    check(
        mapped.paragraphs[7].style.name == "Heading 2" and mapped.paragraphs[7].runs[0].font.size.pt == 17,
        "map custom style to heading",
    )
    check(
        mapped.paragraphs[4].runs[0].font.size.pt == 17
        and mapped.paragraphs[-1]._p.xml == original.paragraphs[-1]._p.xml,
        "explicit reference overrides majority + skip",
    )
    multi = Document(src)
    multi.add_section().top_margin = Inches(1.15)
    multi.add_paragraph("附录正文")
    multi.save(root / "multi.docx")
    run("--source", "multi.docx", "--template", ref, "--out", "multi")
    multi_out = Document(root / "multi" / OUT)
    check(
        [s.top_margin for s in multi_out.sections] == [s.top_margin for s in multi.sections]
        and "多节文件" in (root / "multi" / CHECK).read_text(encoding="utf-8"),
        "multi-section margin retention",
    )
    run("--source", src, "--template", src, "--out", "unused", reason="不同文件")
    for invalid, reason in [
        ('{"source":{"7":"body"}}', "受保护"),
        ('{"source":{"9":"h1","9":"h2"}}', "重复字段"),
        ('{"source":{"99":"title"}}', "超出"),
        ('{"source":{"1":"trash"}}', "段落角色"),
    ]:
        mapping.write_text(invalid)
        run(*keys, "--map", mapping, "--out", "unused", reason=reason)
    for name, update, reason in (
        ("macro", {"word/vbaProject.bin": b"test"}, "无宏"),
        ("traversal", {"../noop": b""}, "路径异常"),
        ("dtd", {"word/extra.xml": b"<!DOCTYPE x><x/>"}, "DTD"),
        ("revision", {MAIN: old[MAIN].replace(b"<w:body>", b"<w:body><w:ins/>")}, "修订"),
        (
            "external",
            {
                "word/_rels/document.xml.rels": old["word/_rels/document.xml.rels"].replace(
                    b"https://example.org/report", b"file:///tmp/demo"
                )
            },
            "外部资源",
        ),
        (
            "protected",
            {
                "word/settings.xml": old["word/settings.xml"].replace(
                    b"</w:settings>", b'<w:documentProtection w:enforcement="1"/></w:settings>'
                )
            },
            "保护",
        ),
    ):
        fixture = root / (name + ".docx")
        with ZipFile(fixture, "w") as z:
            for k, v in {**old, **update}.items():
                z.writestr(k, v)
        run("--source", fixture, "--out", "unused", reason=reason)
    check(
        not (root / "unused").exists() and src.read_bytes() == before and ref.read_bytes() == reference,
        "inputs unchanged on all paths",
    )
    print(f"PASS {len(tests)} checks against {package.name}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("zip", type=Path, nargs="?", default=PACKAGE)
    ap.add_argument("--keep", type=Path, help="New directory to retain synthetic test fixtures")
    args = ap.parse_args()
    if args.keep:
        args.keep.mkdir(mode=0o700)
        verify(args.zip.resolve(), args.keep.resolve())
    else:
        with TemporaryDirectory() as tmp:
            verify(args.zip.resolve(), Path(tmp))
