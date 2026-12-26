"""Restyle only approved paragraphs in an existing DOCX. No field execution or remote calls."""

from collections import Counter
from io import BytesIO
import argparse
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED, BadZipFile

try:
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Inches
    from lxml import etree as ET
except ImportError:
    sys.exit("请先在当前 Python 环境中安装 python-docx 1.2.0 和 lxml，未改动文件。")

MiB = 1024**2
MAIN = "word/document.xml"
NAMES = {"title": "Title", "h1": "Heading 1", "h2": "Heading 2", "h3": "Heading 3", "body": "Normal"}
LABEL = {"title": "文档标题", "h1": "一级标题", "h2": "二级标题", "h3": "三级标题", "body": "正文"}
SIDES = ("top", "bottom", "left", "right")


class Stop(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise Stop(message)


def w(tag):
    return qn("w:" + tag)


def value(el, key="val"):
    return None if el is None else el.get(w(key))


def parts(raw):
    """Keep all original part bytes available. Fail before python-docx loads the package."""
    result, keys, total = {}, set(), 0
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.infolist()) <= 2048, "包内文件太多，请先拆分。")
        for i in z.infolist():
            name, k = i.filename, i.filename.casefold()
            total += i.file_size
            need(total <= 96 * MiB and i.file_size <= 32 * MiB, "文档展开后过大，请先拆分。")
            need(
                k not in keys
                and not i.flag_bits & 1
                and not k.startswith("/")
                and "\\" not in k
                and ".." not in k.split("/"),
                "文档加密或包内路径异常。",
            )
            keys.add(k)
            need(
                not any(s in k for s in ("vbaproject", "activex/", "embeddings/", "_xmlsignatures/")),
                "请提供无宏、无嵌入对象及无数字签名的可编辑副本。",
            )
            data = z.read(i)
            if k.endswith((".xml", ".rels")):
                parser = ET.XMLParser(no_network=True, resolve_entities=False, load_dtd=False)
                root = ET.fromstring(data, parser=parser)
                need(not root.getroottree().docinfo.doctype, "不处理带 DTD 的 XML。")
                if k == "[content_types].xml":
                    need(
                        not re.search(
                            rb"macroenabled|vbaproject|activex|oleobject|digital-signature", data, re.I
                        ),
                        "请提供无宏、无签名的 DOCX。",
                    )
                if k.endswith(".rels"):
                    for r in root:
                        if not isinstance(r.tag, str):
                            continue
                        dest, rel = r.get("Target", ""), r.get("Type", "")
                        need(
                            not rel.lower().endswith(
                                ("/afchunk", "/oleobject", "/attachedtemplate", "/vbaproject")
                            ),
                            "存在嵌入对象、外部模板或其他活动部件。",
                        )
                        if r.get("TargetMode", "").lower() == "external":
                            need(
                                rel.endswith("/hyperlink") and re.match(r"(?i)^(?:https?://|mailto:)", dest),
                                "文档引用外部资源或本机文件，请先嵌入所需图片并移除外部依赖。",
                            )
                if k.startswith("word/"):
                    for tag in (
                        "ins",
                        "del",
                        "moveFrom",
                        "moveTo",
                        "altChunk",
                        "rPrChange",
                        "pPrChange",
                        "sectPrChange",
                        "tblPrChange",
                        "object",
                        "documentProtection",
                    ):
                        if any(
                            tag != "documentProtection"
                            or value(x, "enforcement") not in ("0", "false", "off")
                            for x in root.iter(w(tag))
                        ):
                            raise Stop("检测到修订、保护或嵌入内容，请先提供清理后的副本。")
                    codes = "".join(x.text or "" for x in root.iter(w("instrText")))
                    codes += " " + " ".join(value(x, "instr") or "" for x in root.iter(w("fldSimple")))
                    need(
                        not re.search(
                            r"(?i)DDE|INCLUDETEXT|INCLUDEPICTURE|\bLINK\s|MACROBUTTON|DATABASE", codes
                        ),
                        "检测到可执行或外部引用域，未处理。",
                    )
            result[name] = data
    need(MAIN in result and "word/styles.xml" in result, "缺少 Word 正文或样式表。")
    return result


def read(path):
    p = Path(path)
    need(p.suffix.lower() == ".docx" and p.is_file() and not p.is_symlink(), "需要本地普通 .docx 文件。")
    need(p.stat().st_size <= 32 * MiB, "仅处理 32 MB 内的 DOCX。")
    raw = p.read_bytes()
    archive = parts(raw)
    doc = Document(BytesIO(raw))
    need(
        str(doc.part.partname) == "/" + MAIN and len(doc.paragraphs) <= 8000 and doc.sections,
        "请提供常规结构、最多 8000 段的 DOCX。",
    )
    return archive, doc


def lineage(style):
    nodes, ids = [], set()
    while style is not None:
        need(style.style_id not in ids and len(ids) < 48, "样式继承关系异常。")
        nodes.append(style.element)
        ids.add(style.style_id)
        style = style.base_style
    return nodes[::-1]


def role(p):
    name = re.sub(r"\s+", "", p.style.name or "").lower()
    if name in ("title", "标题", "文档标题", "主标题"):
        return "title"
    h = re.fullmatch(r"(?:heading|标题)([123])", name)
    if h:
        return "h" + h[1]
    if name in ("normal", "正文", "bodytext", "正文文本", "普通", "主体"):
        return "body"
    return "skip"


def excluded(p):
    if p._p.xpath(
        ".//w:drawing | .//w:pict | .//w:sdt | .//w:fldSimple | .//w:fldChar | .//w:instrText | .//w:sym | .//m:oMath"
    ):
        return "含图形、域、公式或控件"
    if not p.text.strip():
        return "空段或无文字"
    if any(el.find(w("pPr") + "/" + w("numPr")) is not None for el in [p._p, *lineage(p.style)]):
        return "列表或自动编号"
    return ""


def classify(doc, mapping):
    paragraphs = doc.paragraphs
    need(all(1 <= i <= len(paragraphs) for i in mapping), "映射中的段号超出实际范围。")
    rows, depth = [], 0
    for n, p in enumerate(paragraphs, 1):
        lock = excluded(p)
        if depth:
            lock = "跨段域或目录"
        for e in p._p.iter(w("fldChar")):
            if value(e, "fldCharType") == "begin":
                depth += 1
            if value(e, "fldCharType") == "end":
                depth = max(0, depth - 1)
        use = mapping.get(n, role(p))
        if lock and use != "skip" and n in mapping:
            raise Stop(f"第 {n} 段属于受保护内容，请勿强制覆盖。")
        rows.append((n, p, "skip" if lock else use, lock or ("保留原样式" if use == "skip" else "")))
    return rows


def mapping_file(path):
    if not path:
        return {}, {}
    need(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 300000, "映射应为小型 JSON 文件。"
    )

    def unique(pairs):
        need(len(dict(pairs)) == len(pairs), "映射存在重复字段。")
        return dict(pairs)

    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    need(isinstance(data, dict) and set(data) <= {"source", "template"}, "映射应含 source 或 template。")
    for key in data:
        need(
            isinstance(data[key], dict)
            and all(
                re.fullmatch("[1-9][0-9]{0,3}", i) and isinstance(r, str) and r in [*NAMES, "skip"]
                for i, r in data[key].items()
            ),
            "请按示例填写段号和段落角色。",
        )
    return tuple({int(k): v for k, v in data.get(key, {}).items()} for key in ("source", "template"))


def normal_profile(kind):
    points = dict(title=19, h1=15, h2=14, h3=13, body=12)[kind]
    head = kind != "body"
    return dict(
        latin="Times New Roman",
        east="黑体" if head else "宋体",
        size=points * 2,
        bold=head,
        color="000000",
        align="center" if kind == "title" else "left",
        before=180 if kind.startswith("h") else 0,
        after=120,
        line=264,
        rule="auto",
        left=0,
        right=0,
        first=0,
    )


def number(v, lo, hi):
    need(
        v and re.fullmatch(r"-?\d{1,6}", v) and lo <= int(v) <= hi,
        "字号、缩进或段距超出支持范围，请检查样稿。",
    )
    return int(v)


def theme_fonts(doc):
    theme = next(
        (part for part in doc.part.package.parts if str(part.partname) == "/word/theme/theme1.xml"), None
    )
    if theme is None:
        return {}
    scheme = ET.fromstring(theme.blob, ET.XMLParser(no_network=True, resolve_entities=False))
    fonts = {}
    for group in ("major", "minor"):
        el = scheme.find(".//" + qn("a:" + group + "Font"))
        if el is None:
            continue
        latin = el.find(qn("a:latin"))
        east = el.find(qn("a:ea"))
        if east is None or not east.get("typeface"):
            east = el.find(qn("a:font") + "[@script='Hans']")
        for key, item in (("latin", latin), ("east", east)):
            if item is not None and item.get("typeface"):
                fonts[group, key] = item.get("typeface")
    return fonts


def set_from(profile, parent, fonts):
    """Read formatting values only. Never copy template nodes or relationship identifiers."""
    if parent is None:
        return
    for e in parent:
        v = value(e)
        if e.tag == w("rFonts"):
            for attr, key in (("ascii", "latin"), ("hAnsi", "latin"), ("eastAsia", "east")):
                font = value(e, attr)
                if not font:
                    theme = value(e, attr + "Theme")
                    if theme:
                        font = fonts.get((theme[:5], key))
                if font and len(font) <= 90:
                    profile[key] = font
        if e.tag == w("sz") and v:
            profile["size"] = number(v, 8, 256)
        if e.tag == w("b"):
            profile["bold"] = v not in ("false", "off", "0")
        if e.tag == w("color") and v and re.fullmatch("[a-fA-F0-9]{6}|auto", v):
            profile["color"] = v
        if e.tag == w("jc") and v in ("left", "right", "both", "center", "distribute", "start", "end"):
            profile["align"] = v
        if e.tag == w("spacing") and parent.tag == w("pPr"):
            for k in ("before", "after", "line"):
                if value(e, k):
                    profile[k] = number(value(e, k), 0 if k != "line" else 1, 31680)
            rule = value(e, "lineRule")
            if rule in ("auto", "exact", "atLeast"):
                profile["rule"] = rule
        if e.tag == w("ind"):
            for k in ("left", "right"):
                if value(e, k):
                    profile[k] = number(value(e, k), -31680, 31680)
            for k in ("firstLine", "hanging", "firstLineChars", "hangingChars"):
                if value(e, k):
                    profile["first"] = number(value(e, k), 0, 31680) * (-1 if "hanging" in k else 1)
                    profile["chars"] = k.endswith("Chars")


def get_profile(style, defaults, fonts, p=None):
    # For unexpressed style attributes retain the source font but clear accidental
    # local paragraph geometry. Direct formatting from a representative run wins.
    data = dict(
        align="left",
        before=0,
        after=0,
        line=240,
        rule="auto",
        left=0,
        right=0,
        first=0,
        bold=False,
        color="auto",
    )
    set_from(data, defaults.find(w("pPrDefault") + "/" + w("pPr")), fonts)
    set_from(data, defaults.find(w("rPrDefault") + "/" + w("rPr")), fonts)
    for base in lineage(style):
        for tag in ("pPr", "rPr"):
            set_from(data, base.find(w(tag)), fonts)
    if p is not None:
        set_from(data, p._p.pPr, fonts)
        runs = [r for r in p.runs if r.text.strip() and not r._r.xpath("./w:rPr/w:rStyle")]
        if runs:
            set_from(data, max(runs, key=lambda r: len(r.text))._r.rPr, fonts)
    return data


def sample_profiles(doc, rows, want, mapping):
    found, profiles, origins = {}, {}, {}
    fonts = theme_fonts(doc)
    defaults = doc.styles.element.find(w("docDefaults"))
    if defaults is None:
        defaults = OxmlElement("w:docDefaults")
    for n, p, r, _ in rows:
        if r in want and (r not in mapping.values() or n in mapping):
            data = get_profile(p.style, defaults, fonts, p)
            fingerprint = json.dumps(data, ensure_ascii=False, sort_keys=True)
            found.setdefault(r, []).append((fingerprint, n))
    for r in NAMES:
        if r not in want:
            continue
        if found.get(r):
            key = Counter(a for a, _ in found[r]).most_common(1)[0][0]
            profiles[r] = json.loads(key)
            origins[r] = next(n for a, n in found[r] if a == key)
        elif NAMES[r] in doc.styles:
            profiles[r] = get_profile(doc.styles[NAMES[r]], defaults, fonts)
            origins[r] = NAMES[r]
    return profiles, origins


def replace(el, **attrs):
    el.attrib.clear()
    for key, val in attrs.items():
        el.set(w(key), str(val))


def apply_paragraph(doc, p, kind, profile):
    pr = p._p.get_or_add_pPr()
    if role(p) != kind and NAMES[kind] in doc.styles:
        p.style = doc.styles[NAMES[kind]]
    if kind.startswith("h"):
        replace(pr.get_or_add_outlineLvl(), val=int(kind[1]) - 1)
    elif pr.find(w("outlineLvl")) is not None:
        pr.remove(pr.find(w("outlineLvl")))
    if kind != "body":
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
    # Suppress the blue inherited rule in Word's built-in title. Leave explicit
    # borders from the source untouched.
    if kind == "title" and pr.find(w("pBdr")) is None:
        edge = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(w("val"), "nil")
        edge.append(bottom)
        pr.insert_element_before(
            edge, "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc", "w:outlineLvl", "w:rPr", "w:sectPr"
        )
    replace(pr.get_or_add_jc(), val=profile["align"])
    replace(
        pr.get_or_add_spacing(),
        before=profile["before"],
        after=profile["after"],
        line=profile["line"],
        lineRule=profile["rule"],
        beforeAutospacing=0,
        afterAutospacing=0,
    )
    first = profile["first"]
    key = ("firstLine" if first >= 0 else "hanging") + ("Chars" if profile.get("chars") else "")
    replace(pr.get_or_add_ind(), left=profile["left"], right=profile["right"], **{key: abs(first)})
    editable = [
        r
        for r in p.runs
        if r.text.strip()
        and not r._r.xpath(
            "./w:rPr/w:rStyle | ./w:rPr/w:vertAlign | ./w:footnoteReference | ./w:endnoteReference"
        )
    ]
    emphasis = kind == "body" and len({r.bold is True for r in editable}) > 1
    for run in editable:
        props = run._r.get_or_add_rPr()
        if "size" in profile:
            run.font.size = Pt(profile["size"] / 2)
        if "east" in profile or "latin" in profile:
            fonts = props.get_or_add_rFonts()
            for field, attr in (("latin", "ascii"), ("latin", "hAnsi"), ("east", "eastAsia")):
                if field in profile:
                    fonts.attrib.pop(w(attr + "Theme"), None)
                    fonts.set(w(attr), profile[field])
        if not (emphasis and run.bold):
            run.bold = profile["bold"]
        replace(props.get_or_add_color(), val=profile["color"])


def margins(section):
    return {
        name: round(getattr(section, name + "_margin").twips)
        for name in SIDES
        if getattr(section, name + "_margin") is not None
    }


def apply_margins(doc, ref):
    section = doc.sections[0]
    old = margins(section)
    if len(doc.sections) != 1 or (ref is not None and len(ref.sections) != 1):
        return "多节文件保留各节原页边距。"
    src = ref.sections[0] if ref is not None else None
    target = margins(src) if src is not None else dict.fromkeys(SIDES, 1440)
    if len(target) != 4 or not section.page_width or not section.page_height:
        return "纸张或页边距信息不完整，保留原页边距。"
    if min(target.values()) < 0 or (
        section.page_width.twips - target["left"] - target["right"] < 2160
        or section.page_height.twips - target["top"] - target["bottom"] < 2880
    ):
        return "样稿页边距不适配原稿纸张，保留原值。"
    for name, val in target.items():
        setattr(section, name + "_margin", Pt(val / 20))
    need(margins(section) == target, "页边距写回异常。")
    return (
        ("页边距已核对" if target == old else "已调整页边距")
        + "，上、下、左、右依次为 "
        + "、".join(f"{target[k]*25.4/1440:.1f}" for k in SIDES)
        + " 毫米。"
    )


def protected_content(xml):
    """All non-formatting content, including revisions of text across nested runs."""
    root = ET.fromstring(xml, ET.XMLParser(no_network=True, resolve_entities=False))
    for p in root.find(w("body")).findall(w("p")):
        for run in p.findall(w("r")):
            pr = run.find(w("rPr"))
            if pr is not None:
                for x in list(pr):
                    if x.tag in {w(k) for k in ("rFonts", "b", "sz", "color")}:
                        pr.remove(x)
                if not len(pr):
                    run.remove(pr)
        pp = p.find(w("pPr"))
        if pp is not None:
            for x in list(pp):
                if x.tag in {
                    w(k)
                    for k in ("jc", "pBdr", "pStyle", "keepNext", "keepLines", "spacing", "ind", "outlineLvl")
                }:
                    pp.remove(x)
            if not len(pp):
                p.remove(pp)
    for mar in root.iter(w("pgMar")):
        for side in SIDES:
            mar.attrib.pop(w(side), None)
    return ET.tostring(root, method="c14n")


def output(raw_parts, doc):
    stream = BytesIO()
    xml = doc.part.blob
    need(protected_content(xml) == protected_content(raw_parts[MAIN]), "检测到排版之外的正文变化，已停止。")
    with ZipFile(stream, "w", compression=ZIP_DEFLATED) as z:
        for name, blob in raw_parts.items():
            z.writestr(name, xml if name == MAIN else blob)
    raw = stream.getvalue()
    again = parts(raw)
    need(
        again.keys() == raw_parts.keys() and all(again[k] == v for k, v in raw_parts.items() if k != MAIN),
        "文档部件完整性检查失败。",
    )
    rebuilt = Document(BytesIO(raw))
    need(
        len(doc.paragraphs) == len(rebuilt.paragraphs) and len(doc.tables) == len(rebuilt.tables),
        "文档回读失败。",
    )
    return raw


def demo(reference):
    doc = Document()
    for r in NAMES:
        style = doc.styles[NAMES[r]]
        style.font.name = "Times New Roman"
        style.element.get_or_add_rPr().get_or_add_rFonts().set(w("eastAsia"), "宋体")
        style.font.size = Pt(dict(body=12, title=19, h1=15, h2=14, h3=13)[r])
        style.font.color.rgb = RGBColor.from_string("000000")
        style.font.bold = r != "body"
        style.paragraph_format.space_before = Pt(10 if r.startswith("h") else 0)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.1
        if r == "title" and reference:
            style.paragraph_format.alignment = 1
    for edge in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        edge.set(w("val"), "nil")
    for k in SIDES:
        setattr(doc.sections[0], k + "_margin", Inches(1 if reference else 1.25))
    if reference:
        doc.add_heading("项目复盘样稿", 0)
        doc.add_paragraph("用一句话说明项目进展和最重要的变化。")
        doc.add_heading("一、实际情况", 1)
        doc.add_paragraph("交代观察对象、统计周期及变化。")
        doc.add_heading("二、下周安排", 1)
        doc.add_paragraph("写出具体任务、负责人和完成时间。")
    else:
        doc.add_heading("社区书屋延时开放试行小结", 0)
        doc.add_paragraph("试行两周后，工作日晚间平均到访人数从 18 人增至 29 人。")
        doc.add_heading("一、读者最关心的事", 1)
        doc.add_paragraph("晚到的读者希望在下班后借还图书。周三和周五傍晚，门口的归还箱经常装满。")
        table = doc.add_table(rows=0, cols=3)
        table.style = "Table Grid"
        borders = table._tbl.tblPr.find(w("tblBorders"))
        if borders is None:
            borders = OxmlElement("w:tblBorders")
            table._tbl.tblPr.insert_element_before(borders, "w:tblLook")
        for tag in ("top", "bottom", "left", "right", "insideH", "insideV"):
            border = OxmlElement("w:" + tag)
            replace(border, val="single", sz=6, color="D9D9D9")
            borders.append(border)
        for vals in [
            ("指标", "试行前", "试行中"),
            ("工作日晚间日均到访", "18 人", "29 人"),
            ("归还箱清理频次", "每日 1 次", "每日 2 次"),
        ]:
            for cell, txt in zip(table.add_row().cells, vals):
                cell.text = txt
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(5)
                p.paragraph_format.space_after = Pt(5)
                if txt != vals[0]:
                    p.alignment = 2
                for run in p.runs:
                    run.font.size = Pt(11)
                    if vals[0] == "指标":
                        run.bold = True
                if vals[0] == "指标":
                    box = OxmlElement("w:shd")
                    replace(box, fill="E8EDF3", val="clear")
                    cell._tc.get_or_add_tcPr().append(box)
        table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        doc.add_heading("二、下周安排", 1)
        doc.add_paragraph("下周一开始，志愿者每天傍晚再检查一次归还箱。周五闭馆前，值班员汇总到访记录。")
        for i, p in enumerate(doc.paragraphs):
            p.paragraph_format.line_spacing = 1.7
            for r in p.runs:
                r.font.size = Pt(11 if i % 2 == 0 else 14)
                r.font.color.rgb = RGBColor.from_string("735420" if i % 2 else "233657")
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def run(a):
    need(
        (a.demo and not (a.source or a.template or a.inspect or a.mapping)) or (not a.demo and a.source),
        "请仅使用 --demo，或指定 --source 原稿.docx。",
    )
    need((a.out is not None) != a.inspect, "检查时只用 --inspect，排版时提供 --out 新文件夹。")
    if a.out:
        need(
            a.out.parent.is_dir() and not a.out.exists() and not a.out.is_symlink(),
            "请指定已存在目录下的新文件夹，不覆盖原有结果。",
        )
    raw_src = raw_ref = None
    ref = None
    if a.demo:
        raw_src, raw_ref = demo(False), demo(True)
        archive, doc = parts(raw_src), Document(BytesIO(raw_src))
        ref = Document(BytesIO(raw_ref))
    else:
        archive, doc = read(a.source)
        if a.template:
            need(not a.template.samefile(a.source), "原稿与样稿应为两份不同文件。")
            _, ref = read(a.template)
    srcmap, refmap = mapping_file(a.mapping)
    need(not refmap or ref is not None, "指定样稿段落前请提供 --template。")
    rows = classify(doc, srcmap)
    refs = classify(ref, refmap) if ref is not None else []
    if a.inspect:

        def summary(items):
            return [
                {"n": n, "role": r, "style": p.style.name, "preview": p.text.strip()[:32], "lock": why}
                for n, p, r, why in items
            ]

        return dict(source=summary(rows), template=summary(refs))
    want = {r for _, _, r, _ in rows if r != "skip"}
    if ref is not None:
        profiles, origins = sample_profiles(ref, refs, want, refmap)
    else:
        profiles = {r: normal_profile(r) for r in want}
        origins = {r: "通用样式" for r in want}
    changed, skips = Counter(), []
    for n, p, r, why in rows:
        if r not in profiles:
            skips.append(f"第 {n} 段　" + (why or "样稿缺少对应格式"))
            continue
        apply_paragraph(doc, p, r, profiles[r])
        changed[r] += 1
    need(changed, "没有可处理段落，请检查正文样式或提供段号映射。")
    geometry = apply_margins(doc, ref)
    result = output(archive, doc)
    report = [
        "# Word 排版核对清单",
        "",
        "采用" + ("提供的 DOCX 样稿。" if ref is not None else "通用版式。"),
        f"已排版 {sum(changed.values())} 段，保留 {len(skips)} 段。段号只统计主文档顶层段落。",
        geometry,
        "",
        "## 已应用的格式",
        "",
        "| 段落类型 | 数量 | 格式来源 | 中文字体 | 西文字体 | 字号 | 段前 / 段后 | 行距 |",
        "|---|---:|---|---|---|---:|---|---|",
    ]
    for r in NAMES:
        if not changed[r]:
            continue
        data = profiles[r]

        def font(k):
            f = data.get(k)
            return re.sub(r"[^\w .-]", "", f) if f else "沿用原稿"

        size = f"{data['size']/2:g} 磅" if "size" in data else "沿用原稿"
        line = (
            f"{data['line']/240:.2f} 倍"
            if data["rule"] == "auto"
            else ("固定 " if data["rule"] == "exact" else "最小 ") + f"{data['line']/20:g} 磅"
        )
        marker = origins[r]
        origin = f"样稿第 {marker} 段" if isinstance(marker, int) else marker
        report.append(
            f"| {LABEL[r]} | {changed[r]} | {origin} | {font('east')} | {font('latin')} | {size} | "
            f"{data['before']/20:g} / {data['after']/20:g} 磅 | {line} |"
        )
    report += [
        "",
        "## 原稿完整性",
        "",
        f"- 正文结构和文字核对一致，主文档以外 {len(archive)-1} 个部件逐字节一致。",
        f"- 主文档含 {len(doc.tables)} 个顶层表格、{len(doc.element.xpath('//w:drawing'))} 个绘图对象、"
        f"{len(doc.element.xpath('//w:hyperlink'))} 个链接、{len(doc.element.xpath('//w:footnoteReference'))} 个脚注标记。",
        "- 原稿页眉页脚、表格和特殊字符样式保留。段落采用直接格式，未改动共享样式表。"
        "请在 Word 或 WPS 检查字体替代、目录页码、分节和跨页表格。必要时手动更新目录和引用域。",
        "- 输出仍可能含原稿的批注、隐藏信息和作者属性。分享前请自行核对。",
    ]
    if skips:
        report += ["", "## 保留原样的段落", "", *["- " + entry for entry in skips]]
    files = {"排版结果.docx": result, "排版核对清单.md": ("\n".join(report) + "\n").encode()}
    if a.demo:
        files.update({"模拟原稿.docx": raw_src, "模拟样稿.docx": raw_ref})
    a.out.mkdir(mode=0o700)
    for name, data in files.items():
        with (a.out / name).open("xb") as f:
            f.write(data)
    return dict(formatted=sum(changed.values()), retained=len(skips), roles=changed, files=list(files))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="按 DOCX 样稿或通用格式排版 Word，写出新文件。")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--template", type=Path)
    parser.add_argument("--map", dest="mapping", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    try:
        print(json.dumps(run(parser.parse_args()), ensure_ascii=False))
    except Stop as exc:
        sys.exit(str(exc))
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        ET.XMLSyntaxError,
        AttributeError,
        BadZipFile,
        RuntimeError,
        IndexError,
        OverflowError,
        NotImplementedError,
    ):
        sys.exit("文件结构、编码或路径不受支持。请用 Word 另存为常规 DOCX，检查输出路径与权限。")
