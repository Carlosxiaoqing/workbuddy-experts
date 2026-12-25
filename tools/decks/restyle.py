"""Restyle simple native text slides and copy every unrelated part unchanged."""

from lxml import etree as ET
from zipfile import ZIP_DEFLATED
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.shapes import PP_PLACEHOLDER


def demo():
    d = new_deck()
    for title, lines in [
        ("秋季会员活动复盘", ["北街店与西园店联合试点", "模拟数据   /   运营组"]),
        (
            "本期新增会员 320 人",
            [
                "北街店新增 180 人，西园店新增 140 人。",
                "新会员首周复购 64 人，占比 20%。",
                "下期建议按门店分别记录复购商品。",
            ],
        ),
    ]:
        slide = d.slides.add_slide(d.slide_layouts[6])
        for j, content in enumerate([title, *lines]):
            text(
                slide,
                content,
                1 + j * 0.22,
                1 + j * 1.1,
                10,
                0.8,
                22 if j == 0 else 16,
                ["9F3157", "177BBB", "324114", "AD5C36"][j],
                j == 0,
            )
        slide.notes_slide.notes_text_frame.text = "模拟演示稿。保留这条讲者备注。"
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def simple(slide):
    # Avoid changing z-order, complex templates, media, equations or timing.
    root = slide._element
    if root.get("show") in ("0", "false") or root.xpath(
        ".//p:timing|.//p:transition|.//a:fld|.//a:hlinkClick|.//a:hlinkMouseOver|.//a:br|.//a:blip|.//p:graphicFrame"
    ):
        return False
    if root.xpath(
        ".//*[local-name()='AlternateContent' or local-name()='oMath' or local-name()='oleObj']"
    ):
        return False
    if not 1 <= len(slide.shapes) <= 6:
        return False
    if any(not s.is_placeholder for s in slide.slide_layout.shapes) or any(
        not s.is_placeholder for s in slide.slide_layout.slide_master.shapes
    ):
        return False
    for shape in slide.shapes:
        if (
            shape.shape_type
            not in (MSO_SHAPE_TYPE.TEXT_BOX, MSO_SHAPE_TYPE.PLACEHOLDER)
            or shape.top is None
            or shape.left is None
            or shape.rotation
            or not shape.has_text_frame
        ):
            return False
        if shape.is_placeholder and shape.placeholder_format.type not in (
            PP_PLACEHOLDER.TITLE,
            PP_PLACEHOLDER.CENTER_TITLE,
            PP_PLACEHOLDER.SUBTITLE,
            PP_PLACEHOLDER.BODY,
            PP_PLACEHOLDER.OBJECT,
        ):
            return False
        if (
            shape.text_frame._txBody.bodyPr.get("vert", "horz") != "horz"
            or not shape.text.strip()
            or any(not p.text.strip() or p.level for p in shape.text_frame.paragraphs)
        ):
            return False
    return True


def arrange(slide, width, height, theme, edits):
    shapes = sorted(slide.shapes, key=lambda x: (x.top, x.left))
    if slide.shapes.title is not None:
        shapes.sort(key=lambda x: x.shape_id != slide.shapes.title.shape_id)
    if len(shapes[0].text_frame.paragraphs) != 1:
        return False
    paragraphs = [p for obj in shapes for p in obj.text_frame.paragraphs]
    for old, new in edits:
        matches = [p for p in paragraphs if p.text == old]
        check(len(matches) == 1, "找不到唯一的原段落，请提供页码和完整原句。")
        matches[0].text = new
    count = len(paragraphs) - 1
    w = width / 914400
    h = height / 914400
    left = w * 0.075
    usable = w * 0.85
    offset = h * (0.34 if count else 0.1)
    slot = min(h * 0.174, h * 0.55 / max(count, 1))
    title_size = size_for(paragraphs[0].text, usable, min(43, h * 6))
    body_size = min(
        (size_for(p.text, usable - 0.25, min(25, slot * 43)) for p in paragraphs[1:]),
        default=20,
    )
    if title_size < 23 or body_size < 15 or count > 7:
        return False
    bg, fg, accent = (
        (INK, PAPER, MINT) if theme == "forest" else ("FAF6ED", "172B47", "9A3F23")
    )
    paint(slide.background, bg)
    slide._element.set("showMasterSp", "0")
    for i, obj in enumerate(shapes):
        title = i == 0
        tf = obj.text_frame
        n = len(tf.paragraphs)
        obj.left = Inches(left)
        obj.width = Inches(usable)
        obj.top = Inches((0.082 if count else 0.32) * h if title else offset)
        obj.height = Inches((0.184 if count else 0.35) * h if title else n * slot)
        obj.fill.background()
        obj.line.fill.background()
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for p in tf.paragraphs:
            size = title_size if title else body_size
            p.alignment = PP_ALIGN.LEFT
            p.space_before = p.space_after = Pt(0)
            p.line_spacing = Pt(size * 1.25)
            pp = p._p.get_or_add_pPr()
            for k in ("marL", "marR", "indent"):
                pp.set(k, "0")
            for child in list(pp):
                if ET.QName(child).localname.startswith("bu"):
                    pp.remove(child)
            pp.insert_element_before(
                OxmlElement("a:buNone"), "a:tabLst", "a:defRPr", "a:extLst"
            )
            for run in p.runs:
                font(run, size, accent if title else fg, title)
                run.font.italic = False
                run.font.underline = False
        if not title:
            offset += slot * n
    if count:
        box(slide, left, h * 0.285, usable, 0.028, accent)
        for j in range(1, count):
            if j < len(shapes) - 1:
                y = (
                    h * 0.34
                    + sum(len(s.text_frame.paragraphs) for s in shapes[1 : j + 1])
                    * slot
                )
                box(
                    slide,
                    left,
                    y,
                    usable,
                    0.012,
                    "426067" if theme == "forest" else "D9CCBA",
                )
    return True


def main():
    parser = argparse.ArgumentParser()
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--demo", action="store_true")
    g.add_argument("--input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--theme", choices=["forest", "linen"], default="forest")
    parser.add_argument("--pages", nargs="+", type=int)
    parser.add_argument("--edits", type=Path)
    a = parser.parse_args()
    check(not a.demo or a.edits is None, "演示不混入真实改稿。")
    raw = demo() if a.demo else safe_file(a.input, {".pptx"})
    deck = Presentation(io.BytesIO(raw))
    selected = a.pages or list(range(1, len(deck.slides) + 1))
    check(
        len(set(selected)) == len(selected) > 0
        and min(selected) >= 1
        and max(selected) <= len(deck.slides),
        "页码重复或越界。",
    )
    edits = {}
    if a.edits:
        rows = json.loads(safe_file(a.edits, {".json"}).decode("utf-8-sig"))
        check(
            isinstance(rows, list) and 1 <= len(rows) <= 100,
            "请提供 1–100 条已确认的改稿。",
        )
        for r in rows:
            check(
                isinstance(r, dict)
                and set(r) == {"page", "old", "new"}
                and type(r["page"]) == int
                and r["page"] in selected,
                "改稿页码或字段错误。",
            )
            old = short(r["old"], 300, "原文")
            new = short(r["new"], 120, "新文")
            changes = edits.setdefault(r["page"], [])
            check(
                not any(old in pair or new == pair[0] for pair in changes),
                "有重复或连续替换，请合并修改。",
            )
            changes.append((old, new))
    changed = {}
    skipped = []
    applied = []
    for n, s in enumerate(deck.slides, 1):
        if n not in selected:
            continue
        if simple(s) and arrange(
            s, deck.slide_width, deck.slide_height, a.theme, edits.get(n, [])
        ):
            changed[str(s.part.partname).lstrip("/")] = s.part.blob
            applied.append(n)
        else:
            check(n not in edits, f"第 {n} 页版式复杂或文字过长，未应用改稿。")
            skipped.append(n)
    check(changed, "所选页均含复杂对象或文本过密，未生成假改稿。")
    result = io.BytesIO()
    with ZipFile(io.BytesIO(raw)) as z, ZipFile(result, "w", ZIP_DEFLATED) as dst:
        check(set(changed) <= set(z.namelist()), "幻灯片路径不标准，未重写。")
        for name in z.namelist():
            dst.writestr(name, changed[name] if name in changed else z.read(name))
    write_new(a.out, result.getvalue())
    return dict(changed=applied, skipped=skipped, edits=sum(map(len, edits.values())))


if __name__ == "__main__":
    run_cli(main)
