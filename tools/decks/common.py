"""Shared, offline slide primitives. Included verbatim in standalone releases."""

import argparse
import io
import json
import re
import sys
import unicodedata
from pathlib import Path
from zipfile import ZipFile
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN, MSO_AUTO_SIZE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

INK, PAPER, MINT, TEAL, CORAL = "102F35", "F6F5EF", "BAF1CF", "00695B", "BE4E31"
W, H = 13 + 1 / 3, 7.5
REF = Path(__file__).resolve().parents[1] / "references"


class Invalid(ValueError):
    pass


def check(ok, message):
    if not ok:
        raise Invalid(message)


def safe_file(path, suffixes):
    check(
        path.suffix.lower() in suffixes and not path.is_symlink() and path.is_file(),
        "请指定支持的本地普通文件。",
    )
    check(path.stat().st_size <= 32_000_000, "文件超过 32 MB。")
    data = path.read_bytes()
    if path.suffix.lower() in {".xlsx", ".pptx"}:
        with ZipFile(io.BytesIO(data)) as z:
            names = z.namelist()
            check(
                len(names) == len(set(names)) <= 3000
                and sum(x.file_size for x in z.infolist()) <= 100_000_000,
                "压缩包重复条目或解压体积超限。",
            )
            check(
                not any(
                    n.lower().endswith(("vbaproject.bin", ".sigs", ".vba"))
                    or n.startswith("_xmlsignatures/")
                    for n in names
                ),
                "不处理含宏或签名的文件。",
            )
    return data


def short(value, limit, label):
    check(
        isinstance(value, str)
        and value.strip()
        and len(value.strip()) <= limit
        and not any(ord(c) < 32 for c in value),
        f"{label}需为 1–{limit} 字的单行文字。",
    )
    return value.strip()


def size_for(s, w, cap):
    units = sum(1.02 if unicodedata.east_asian_width(c) in "WFA" else 0.65 for c in s)
    return min(cap, int(w * 69 / max(units, 1)))


def font(run, size, color, bold=False):
    f = run.font
    f.name = "Microsoft YaHei"
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = RGBColor.from_string(color)
    rp = run._r.get_or_add_rPr()
    ea = rp.find(qn("a:ea"))
    if ea is None:
        ea = OxmlElement("a:ea")
        rp.insert_element_before(
            ea, "a:cs", "a:sym", "a:hlinkClick", "a:hlinkMouseOver", "a:extLst"
        )
    ea.set("typeface", f.name)


def paint(shape, c):
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(c)


def box(slide, x, y, w, h, c, kind=MSO_SHAPE.RECTANGLE):
    obj = slide.shapes.add_shape(kind, *map(Inches, (x, y, w, h)))
    paint(obj, c)
    obj.shadow.inherit = False
    obj.line.fill.background()
    return obj


def text(slide, s, x, y, w, h, size=24, color=INK, bold=False, right=False):
    obj = slide.shapes.add_textbox(*map(Inches, (x, y, w, h)))
    tf = obj.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT if right else PP_ALIGN.LEFT
    r = p.add_run()
    r.text = str(s)
    pts = size_for(str(s), w, size)
    check(pts >= 11, "文字过长，请精简后重试。")
    font(r, pts, color, bold)
    return obj


def new_deck():
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(W), Inches(H)
    return deck


def page(deck, label, notes, dark=False):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    bg = INK if dark else PAPER
    fg = MINT if dark else TEAL
    paint(slide.background, bg)
    text(slide, label, 0.7, 0.31, 10, 0.35, 15, fg, True)
    text(slide, f"{len(deck.slides):02}", 11.75, 0.31, 0.85, 0.35, 15, fg, True, True)
    box(slide, 0.7, 0.85, 11.9, 0.025, fg)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def write_new(dest, data):
    check(
        dest.suffix.lower() == ".pptx" and not dest.exists() and dest.parent.is_dir(),
        "请指定已有目录下的新 .pptx 路径，不覆盖旧稿。",
    )
    Presentation(io.BytesIO(data))
    with dest.open("xb") as f:
        f.write(data)


def save(deck, dest):
    buffer = io.BytesIO()
    deck.save(buffer)
    write_new(dest, buffer.getvalue())


def run_cli(fn):
    try:
        print(json.dumps(fn(), ensure_ascii=False))
    except Invalid as exc:
        sys.exit(str(exc))
    except Exception as exc:
        sys.exit(
            "未能完成，请检查文件格式、依赖、权限和输出位置。错误类型 "
            + type(exc).__name__
        )
