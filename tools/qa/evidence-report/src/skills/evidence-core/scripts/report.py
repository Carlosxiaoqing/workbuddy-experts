"""Build a local evidence index and validate a host-written report against originals."""

import argparse
import hashlib
import html
import io
import json
import os
import re
import sys
import unicodedata
import zipfile
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

REF = Path(__file__).resolve().parents[1] / "references"
SOURCES = ["站点月报.pdf", "值班交接.docx", "试点访谈.md"]
NUM = r"[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
TOKEN = re.compile(
    NUM
    + r"\s*(?:个百分点|亿元|万元|分钟|小时|人次|元|人|次|册|份|页|台|项|分|秒|万|亿|%|％|天|月|日|年|件|名|场|户|套)?"
)
META = {"title", "sources", "evidence", "findings", "comparisons"}


class Invalid(ValueError):
    pass


def check(ok, msg):
    if not ok:
        raise Invalid(msg)


def text(s, n=320):
    check(type(s) is str and 0 < len(s) <= n and s.strip() == s, "字段缺失、过长或含首尾空白。")
    check(
        all(unicodedata.category(c) not in {"Cf", "Cs", "Cc", "Zl", "Zp"} for c in s),
        "字段含控制字符，请核对文字。",
    )
    return s


def unique(pairs):
    check(len(pairs) == len(dict(pairs)), "JSON 含重复字段。")
    return dict(pairs)


def decode(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def source(p, cap=16 << 20):
    check(not p.is_symlink() and p.is_file(), "请输入本地普通文件，不能使用链接或目录。")
    check(0 < p.stat().st_size <= cap, f"文件为空或太大，请拆分 {p.name}。")
    with p.open("rb") as f:
        data = f.read(cap + 1)
    check(len(data) <= cap, "读取时文件变化，请重新核对。")
    return data


def docx_rows(data):
    from docx import Document
    from docx.table import Table

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        items = z.infolist()
        check(
            len(items) <= 1000
            and sum(i.file_size for i in items) <= 48 << 20
            and all(i.file_size <= 16 << 20 and not (i.flag_bits & 1) for i in items)
            and len(set(z.namelist())) == len(items),
            "Word 包过大、重复或加密，请先另存精简版。",
        )
        check(
            "word/document.xml" in z.namelist()
            and not any(n.lower().endswith("vbaproject.bin") for n in z.namelist()),
            "仅支持无宏 DOCX。",
        )
        for entry in items:
            if entry.filename.endswith((".xml", ".rels")):
                content = z.read(entry)
                check(
                    b"<!DOCTYPE" not in content and b"<!ENTITY" not in content,
                    "Word 中有外部声明，请另存为普通 DOCX。",
                )
    doc = Document(io.BytesIO(data))
    check(
        not doc.element.xpath(".//w:ins | .//w:del | .//w:moveFrom | .//w:moveTo"),
        "Word 有未接受的修订，请先确认应采用哪个版本。",
    )
    hidden = ".//w:vanish[not(@w:val='0' or @w:val='false' or @w:val='off')]"
    check(not doc.element.xpath(hidden), "Word 含显式隐藏文字，请另存核对后的可见内容。")
    p = t = 0
    for block in doc.iter_inner_content():
        if isinstance(block, Table):
            t += 1
            for r, row in enumerate(block.rows, 1):
                check(len(row.cells) <= 100, "Word 表格列过多。")
                check(not any(c.tables for c in row.cells), "请另存含嵌套表格的内容，逐行核对。")
                cells = [" ".join(c.text.split()) for c in row.cells]
                if any(cells):
                    yield f"表 {t} 第 {r} 行", " ｜ ".join(cells)
        else:
            p += 1
            yield f"正文第 {p} 段", block.text


def pdf_rows(data):
    import pypdf

    check(
        tuple(int(x) for x in pypdf.__version__.split(".")[:3]) >= (7, 4, 2),
        "请使用 pypdf 7.4.2 或更新兼容版本。",
    )
    pdf = pypdf.PdfReader(io.BytesIO(data))
    check(not pdf.is_encrypted, "PDF 已加密，请由持有人提供获准使用的未加密副本。")
    check(1 <= len(pdf.pages) <= 240, "PDF 应为 1–240 页，请拆分。")
    for i, page in enumerate(pdf.pages, 1):
        s = page.extract_text() or ""
        check(s.strip() and "\ufffd" not in s, f"PDF 第 {i} 页没有可靠文字，请核实原页并另行提供转录。")
        yield f"第 {i} 页", s


def web_rows(data, doc):
    raw = decode(data)
    check(
        type(raw) is dict and set(raw) == {"title", "url", "paragraphs"},
        "网页摘录需要 title、url、paragraphs。",
    )
    doc["title"] = text(raw["title"], 90)
    url = text(raw["url"], 500)
    u = urlsplit(url)
    check(
        u.scheme == "https"
        and u.hostname
        and not u.username
        and not u.password
        and u.netloc == u.hostname
        and not u.query
        and not u.fragment
        and re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,24}", u.hostname)
        and not u.hostname.endswith((".local", ".internal", ".localhost"))
        and not re.search(r'[\s\\<>"\']', url),
        "网页仅使用已核实的公开 HTTPS 地址，去除参数、端口和私密信息。",
    )
    doc["url"] = url
    rows = raw["paragraphs"]
    check(type(rows) is list and 1 <= len(rows) <= 2000, "网页摘录须提供段落列表。")
    for i, row in enumerate(rows, 1):
        yield f"摘录第 {i} 段", text(row, 4000)


def extract(path, data, entry):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return pdf_rows(data)
    if suffix == ".docx":
        return docx_rows(data)
    if path.name.endswith(".web.json"):
        return web_rows(data, entry)
    check(suffix in {".md", ".txt"}, "仅支持文字 PDF、DOCX、Markdown、TXT 和 .web.json 摘录。")
    return ((f"第 {i} 行", s) for i, s in enumerate(data.decode("utf-8-sig").splitlines(), 1))


def collect(paths):
    check(1 <= len(paths) <= 20, "请选择 1–20 个文件。")
    docs, units = {}, {}
    nbytes = chars = 0
    for i, path in enumerate(paths, 1):
        text(path.name, 200)
        key = "S" + str(i)
        data = source(path)
        nbytes += len(data)
        check(nbytes <= 64 << 20, "原件总和超出 64 MiB。")
        sha = hashlib.sha256(data).hexdigest()
        check(
            all(d["sha256"] != sha and d["file"] != path.name for d in docs.values()),
            "有同名或内容重复的原件，请去重或先区分文件名。",
        )
        doc = docs[key] = {"file": path.name, "sha256": sha}
        n = 0
        try:
            for loc, raw in extract(path, data, doc):
                s = " ".join(raw.split())
                if not s:
                    continue
                text(s, 50000)
                n += 1
                chars += len(s)
                check(
                    chars <= 800000 and len(units) < 20000, "合计超出 80 万字符或 2 万个片段，请拆批。"
                )
                units[f"{key}.{n}"] = {"loc": loc, "text": s}
        except Invalid as exc:
            raise Invalid(f"{path.name}　{exc}") from None
        except ImportError:
            raise
        except Exception:
            raise Invalid(f"无法解析 {path.name}，请核对格式、编码及文件是否损坏。") from None
        check(n, f"{path.name} 未找到可提取的正文。")
        if "url" in doc:
            check(
                all(other is doc or other.get("url") != doc["url"] for other in docs.values()),
                "同一网页的摘录需按原顺序合成一份，不能当作多个来源。",
            )
    return {"documents": docs, "units": units}


def sequence(items, size, minimum=1):
    check(type(items) is list and minimum <= len(items) <= size, "列表为空、过长或格式不符。")
    return items


def fields(item, keys):
    check(
        type(item) is dict and set(item) == set(keys),
        "字段和草稿范例不符，请按 references/plan.json 核对。",
    )


def no_extra_numbers(summary, quotes):
    def tokens(sentence):
        return {re.sub(r"\s+", "", token) for token in TOKEN.findall(sentence)}

    available = set().union(*(tokens(s) for s in quotes))
    check(tokens(summary) <= available, "表述含缺少直接出处的数字或单位，请逐一核对原句。")


def audit(plan, idx):
    fields(plan, META)
    docs, units = idx["documents"], idx["units"]
    text(plan["title"], 68)
    check(
        plan["sources"] == {k: d["sha256"] for k, d in docs.items()},
        "原件发生变化或顺序不符，请重建摘录并重新核对。",
    )
    evidence, seen = {}, set()
    for i, row in enumerate(sequence(plan["evidence"], 100), 1):
        fields(row, ["at", "quote"])
        at, q = text(row["at"], 25), text(row["quote"], 520)
        check(at in units, f"引用 E{i} 的位置不存在。")
        loc = units[at]
        check(len(q) >= 4 and q in loc["text"], f"引文 E{i} 与原件不符，请从同一片段逐字摘录。")
        check((at, q) not in seen, "引文重复，请复用证据编号。")
        seen.add((at, q))
        check(loc["text"].count(q) == 1, f"E{i} 在片段中出现多次，请加上前后文。")
        start = loc["text"].index(q)
        end = start + len(q)
        before, after = loc["text"][:start], loc["text"][end:]
        check(
            not (
                re.search(r"(?:不|尚未|未|无|没有|并非|否认|约|近|超过|不足)$", before.rstrip())
                or (q[0].isdigit() and re.search(r"[\d.,+−-]$", before))
                or (q[-1].isdigit() and re.match(r"[\d.％%人元万亿年月日册个件次]|,\d", after))
            ),
            "引文可能截断限定词或数字，请引用完整表述。",
        )
        origin = docs[at.split(".")[0]]
        evidence[f"E{i}"] = dict(source=origin, loc=loc["loc"], quote=q)
    no_extra_numbers(plan["title"], [r["quote"] for r in evidence.values()])
    used = set()
    for f in sequence(plan["findings"], 40):
        fields(f, ["text", "refs"])
        refs = sequence(f["refs"], 12)
        check(
            all(type(k) is str and k in evidence for k in refs) and len(set(refs)) == len(refs),
            "结论须引用存在且不重复的 E 编号。",
        )
        no_extra_numbers(text(f["text"], 540), [evidence[k]["quote"] for k in refs])
        used.update(refs)
    reports = []
    for c in sequence(plan["comparisons"], 28, 0):
        fields(c, ["metric", "values"])
        metric = text(c["metric"], 50)
        values, bases, cited = [], set(), set()
        for row in sequence(c["values"], 12, 2):
            fields(row, ["ref", "period", "scope", "number", "unit"])
            k = text(row["ref"], 10)
            check(k in evidence and k not in cited, "同一比较须引用不同的有效证据。")
            q = evidence[k]["quote"]
            period = text(row["period"], 40)
            scope = text(row["scope"], 55)
            unit = text(row["unit"], 14)
            number = text(row["number"], 24)
            check(
                re.fullmatch(NUM, number) and not re.search(r"[\d\s.,+−-]", unit),
                "请使用原文十进制数和单位。",
            )
            check(
                all(t in q for t in (metric, scope))
                and re.search(r"(?<!\d)" + re.escape(period) + r"(?!\d)", q)
                and re.search(
                    r"(?<![\d.,+−-])"
                    + re.escape(number)
                    + r"\s*"
                    + re.escape(unit)
                    + r"(?![A-Za-z次元册%％])",
                    q,
                ),
                "比较项的指标、范围、期间、数值和单位均须能在所引原句找到。",
            )
            bases.add((period, scope, unit))
            values.append(Decimal(number.replace(",", "").replace("−", "-")))
            cited.add(k)
        used.update(cited)
        status = (
            "口径差异，分开列示"
            if len(bases) > 1
            else "数值冲突，待核原表" if len(set(values)) > 1 else "数字相同，仍须核实来源"
        )
        reports.append((metric, c["values"], status))
    check(used == set(evidence), "存在未使用的引文，请引用或移除。")
    covered = {r["source"]["file"] for r in evidence.values()}
    skipped = [d["file"] for d in docs.values() if d["file"] not in covered]
    return evidence, reports, skipped


def label(row):
    d = row["source"]
    return d.get("title", d["file"]) + "　" + row["loc"]


def note_list(skipped):
    notices = []
    if skipped:
        notices.append("未引用的输入文件为 " + "、".join(skipped) + "。")
    notices.append(
        "文中编号可跳转到引文。数字仅按列出的范围、期间和单位比较，来源是否独立、原文是否支持判断仍需复核。"
    )
    return notices


def table_rows(groups):
    for metric, rows, status in groups:
        for row in rows:
            yield [
                metric,
                row["period"] + " " + row["scope"],
                row["number"] + row["unit"],
                row["ref"],
                status,
            ]


HEAD = ["指标", "期间和范围", "原值", "出处", "核对结果"]


def render_html(plan, evidence, groups, skipped):
    esc = html.escape

    def link(k):
        return f'<a href="#{k}">[{k}]</a>'

    body = [
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none';style-src 'unsafe-inline';base-uri 'none'\">",
        "<title>" + esc(plan["title"]) + "</title>",
        """<style>
    *{box-sizing:border-box}body{background:#f4f6f4;color:#183538;line-height:1.72;font-family:system-ui,sans-serif;margin:0;overflow-wrap:anywhere}
    main{max-width:920px;margin:auto;padding:4vw}h1,h2{line-height:1.4}h1{font-size:clamp(24px,3vw,34px)}h2{font-size:21px;margin-top:1.6em}
    article{border:1px solid #cadcd6;padding:15px 22px;background:white;margin:12px 0;border-radius:10px}article:target{outline:3px solid #dfa73d}
    nav{display:flex;flex-wrap:wrap;gap:18px}a{color:#126453;text-underline-offset:4px}small{color:#49655e}
    span{display:inline-block;margin-left:6px}blockquote{margin:8px 0 0;padding-left:12px;border-left:3px solid #87b7a9}
    table{background:white;border-collapse:collapse;width:100%;text-align:left;font-size:15px}
    th,td{padding:9px 14px;border:1px solid #d4dedc}th{background:#dfece9}td:nth-child(3){text-align:right}
    td:last-child{color:#85451b}aside{overflow:auto}footer{margin-top:25px;padding-top:6px;border-top:1px solid #cadcd6}
    @media(max-width:650px){th,td{padding:7px 5px;font-size:13px}td:nth-child(4){min-width:44px}article{padding:12px}}
    @media print{body{background:white}article,tr{break-inside:avoid}nav{display:none}}
    </style><main id="top">""",
        "<small>原文核对页</small><h1>" + esc(plan["title"]) + "</h1>",
        '<nav><a href="#findings">主要发现</a>'
        + ('<a href="#check">数字核对</a>' if groups else "")
        + '<a href="#sources">原文出处</a></nav><h2 id="findings">主要发现</h2>',
    ]
    for f in plan["findings"]:
        body.append(
            "<p>" + esc(f["text"]) + "".join("<span>" + link(k) + "</span>" for k in f["refs"]) + "</p>"
        )
    if groups:
        body.append(
            '<h2 id="check">数字核对</h2><aside><table><thead><tr>'
            + "".join("<th>" + h + "</th>" for h in HEAD)
            + "</tr></thead><tbody>"
        )
        for row in table_rows(groups):
            body.append(
                "<tr>"
                + "".join("<td>" + (link(v) if i == 3 else esc(v)) + "</td>" for i, v in enumerate(row))
                + "</tr>"
            )
        body.append("</tbody></table></aside>")
    body.append('<h2 id="sources">原文出处</h2>')
    for k, r in evidence.items():
        title = esc(label(r))
        if "url" in r["source"]:
            title = (
                '<a target="_blank" rel="noopener noreferrer" href="'
                + esc(r["source"]["url"])
                + '">'
                + title
                + "</a>"
            )
        body.append(
            f'<article id="{k}"><b>{k}　{title}</b><blockquote>{esc(r["quote"])}</blockquote></article>'
        )
    body.append(
        "<footer>"
        + "".join("<p>" + esc(t) + "</p>" for t in note_list(skipped))
        + '<a href="#top">回到报告开头</a></footer></main></html>'
    )
    return "".join(body).encode()


def render_docx(plan, evidence, groups, skipped):
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.opc.constants import RELATIONSHIP_TYPE as RT

    def child(elem, tag, **attrs):
        item = OxmlElement("w:" + tag)
        for key, val in attrs.items():
            item.set(qn("w:" + key), str(val))
        elem.append(item)
        return item

    def hyperlink(p, title, anchor=None, url=None):
        if url:
            item = child(p._p, "hyperlink")
            item.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
        else:
            item = child(p._p, "hyperlink", anchor=anchor)
        r = child(item, "r")
        style = child(r, "rPr")
        child(style, "color", val="135F57")
        child(style, "u", val="single")
        child(r, "t").text = title

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)
    doc.core_properties.title = plan["title"]
    doc.core_properties.author = ""
    doc.core_properties.comments = ""
    for style_name, size in [
        ("Normal", 12),
        ("Title", 18),
        ("Heading 1", 15),
        ("Caption", 10),
        ("Footer", 10),
    ]:
        st = doc.styles[style_name]
        st.font.name = "Times New Roman"
        st.font.color.rgb = RGBColor.from_string("000000")
        st.font.size = Pt(size)
        st.font.italic = False
        st.font.bold = style_name in {"Title", "Heading 1"}
        fonts = st.element.get_or_add_rPr().rFonts
        for key in list(fonts.attrib):
            if "theme" in key.lower():
                del fonts.attrib[key]
        fonts.set(qn("w:eastAsia"), "宋体")
        for border in st.element.xpath("./w:pPr/w:pBdr/w:bottom"):
            border.set(qn("w:val"), "nil")
        fmt = st.paragraph_format
        fmt.line_spacing = 1.1
        fmt.space_before = Pt(12 if style_name == "Heading 1" else 0)
        fmt.space_after = Pt(6)
        fmt.keep_with_next = style_name in {"Title", "Heading 1"}
        fmt.widow_control = True
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    child(footer._p, "fldSimple", instr="PAGE")
    doc.add_paragraph(plan["title"], "Title")
    for f in plan["findings"]:
        p = doc.add_paragraph(f["text"])
        for k in f["refs"]:
            p.add_run(" ")
            hyperlink(p, "[" + k + "]", anchor="Source" + k)
    if groups:
        doc.add_heading("数字核对", 1)
        table = doc.add_table(rows=0, cols=len(HEAD))
        table.autofit = False
        widths = [1.12, 1.6, 0.93, 0.66, 2.19]
        for col, width in zip(table.columns, widths):
            col.width = Inches(width)
        props = table._tbl.tblPr
        borders = child(props, "tblBorders")
        for b in ("top", "bottom", "left", "right", "insideH", "insideV"):
            child(borders, b, val="single", sz=5, color="D9D9D9")
        for n, row in enumerate([HEAD, *table_rows(groups)]):
            tr = table.add_row()
            trPr = tr._tr.get_or_add_trPr()
            child(trPr, "cantSplit")
            if n == 0:
                child(trPr, "tblHeader")
            for j, (cell, s) in enumerate(zip(tr.cells, row)):
                cell.width = Inches(widths[j])
                if not n:
                    child(cell._tc.get_or_add_tcPr(), "shd", fill="E2E9ED")
                p = cell.paragraphs[0]
                p.style = doc.styles["Caption"]
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.keep_with_next = not n
                if j == 2:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                if j == 3 and n:
                    hyperlink(p, s, anchor="Source" + s)
                else:
                    p.add_run(s).bold = not n
    doc.add_heading("原文出处", 1)
    for i, (k, r) in enumerate(evidence.items(), 1):
        p = doc.add_paragraph()
        child(p._p, "bookmarkStart", id=i, name="Source" + k)
        p.add_run(k + "　").bold = True
        if "url" in r["source"]:
            hyperlink(p, label(r), url=r["source"]["url"])
        else:
            p.add_run(label(r)).bold = True
        child(p._p, "bookmarkEnd", id=i)
        p.add_run("\n" + r["quote"])
        if len(r["quote"]) < 140:
            p.paragraph_format.keep_together = True
    for s in note_list(skipped):
        doc.add_paragraph(s, "Caption")
    f = io.BytesIO()
    doc.save(f)
    return f.getvalue()


def deliver(dest, files):
    check(not os.path.lexists(dest), "请另选新输出路径，不能覆盖已有文件。")
    dest.mkdir(mode=0o700)
    created = []
    try:
        for name, data in files.items():
            path = dest / name
            with path.open("xb") as f:
                created.append(path)
                f.write(data)
    except OSError:
        for path in created:
            path.unlink(missing_ok=True)
        if not any(dest.iterdir()):
            dest.rmdir()
        raise


def run():
    cli = argparse.ArgumentParser(description="索引资料或按可核对的原句生成报告")
    commands = cli.add_subparsers(dest="op", required=True)
    for cmd in ("index", "write", "demo"):
        p = commands.add_parser(cmd)
        p.add_argument("--out", type=Path, required=True)
        if cmd != "demo":
            p.add_argument("sources", nargs="+", type=Path)
        if cmd != "index":
            p.add_argument("--html-only", action="store_true")
        if cmd == "write":
            p.add_argument("--plan", required=True, type=Path)
    a = cli.parse_args()
    paths = [REF / n for n in SOURCES] if a.op == "demo" else a.sources
    check(not os.path.lexists(a.out) and a.out.parent.is_dir(), "请选择已有目录下的新输出路径。")
    idx = collect(paths)
    if a.op == "index":
        with os.fdopen(
            os.open(a.out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w", encoding="utf-8"
        ) as f:
            json.dump(idx, f, ensure_ascii=False, indent=2)
        return {"files": len(paths), "units": len(idx["units"])}
    plan = decode(source(REF / "plan.json" if a.op == "demo" else a.plan, 1 << 20))
    reviewed = audit(plan, idx)
    files = {"原文核对.html": render_html(plan, *reviewed)}
    if not a.html_only:
        files["调研报告.docx"] = render_docx(plan, *reviewed)
    deliver(a.out, files)
    e, groups, skipped = reviewed
    return {
        "files": list(files),
        "citations": len(e),
        "comparisons": [r[2] for r in groups],
        "unused": skipped,
    }


if __name__ == "__main__":
    try:
        print(json.dumps(run(), ensure_ascii=False))
    except ImportError as exc:
        sys.exit("缺少本机 Python 依赖 " + str(exc.name) + "，请核对 references/requirements.txt。")
    except Invalid as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit("核对失败，请检查草稿格式、依赖版本、输入文件及输出位置。未交付完整报告。")
