"""Extract simple tables locally. Unsupported layouts fail the batch before writing."""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent.parent
META = ["来源文件", "原页码", "表内行", "提取方式"]
TOTALS = {"合计", "总计", "总金额", "total", "grandtotal"}
SUBS = {"小计", "本页合计", "本页小计", "subtotal", "pagetotal"}
OTHER_TOTALS = {"价税合计", "含税合计", "不含税合计", "税额合计", "合计金额", "合计(小写)", "总金额(含税)"}
CARRY = {"结转", "承前页", "上页结转", "转下页", "累计", "本页累计", "本期累计"}
IDS = {"货号", "编号", "序号", "商品编码", "物料编码", "订单号", "sku", "id", "code", "item code"}
QUANTITY = {"数量", "件数", "qty", "quantity"}
PRICE = {"单价", "单价(元)", "price", "unit price"}
AMOUNT = {"金额", "金额(元)", "总价", "总价(元)", "amount"}
NUMBER = QUANTITY | PRICE | AMOUNT
CELL_LIMIT = 50000


class Stop(ValueError):
    pass


def check(ok, reason):
    if not ok:
        raise Stop(reason)


def label(value):
    return value.strip().lower().translate(str.maketrans("（）", "()"))


def classify(data, kinds):
    """Match a whole cell anywhere. Never demote a numbered item on a note alone."""
    hits = []
    for j, cell in enumerate(data):
        key = "".join(label(cell).split()).rstrip(":：")
        if key in TOTALS | SUBS | OTHER_TOTALS | CARRY:
            hits.append((j, key))
    if not hits:
        return "", None
    check(len(hits) == 1, "一行有多个汇总标记，请核实范围后拆表")
    pos, key = hits[0]
    check(key not in CARRY, "出现结转或累计行，请先核对口径并拆表")
    # An explicit item key or description outside the marker makes this a
    # possible detail row. Keep it visible and withhold arithmetic clearance.
    if any(i != pos and value and (kind in IDS or (kind not in NUMBER and
            kind not in {"备注", "说明", "note", "notes"} and number(value) is None))
           for i, (kind, value) in enumerate(zip(kinds, data))):
        return "", pos
    return key, pos


def number(value):
    # Never reinterpret codes, date-like strings, units or malformed thousands groups.
    if (re.fullmatch(r"-?(?:0|[1-9][0-9]*|[1-9][0-9]{0,2}(?:,[0-9]{3})+)(?:\.[0-9]{1,6})?", value)
            and sum(ch.isdigit() for ch in value) <= 15):
        return Decimal(value.replace(",", ""))
    return None


def lines(image, horizontal):
    """Find dark, straight ruling bands by projection, excluding cell text."""
    from PIL import Image
    proj = image.resize((1, image.height) if horizontal else (image.width, 1), Image.Resampling.BOX)
    scores = proj.tobytes()
    threshold = max(40, max(scores) * 0.83)
    spans = []
    for pos, score in enumerate(scores):
        if score >= threshold:
            if spans and pos == spans[-1][1] + 1:
                spans[-1][1] = pos
            else:
                spans.append([pos, pos])
    check(3 <= len(spans) <= (501 if horizontal else 41), "未找到完整直线网格，请用逐格转录模式")
    check(all(b[0] - a[1] >= 12 for a, b in zip(spans, spans[1:])), "表格过密或有多余边线，请核对原图")
    return spans


def read_tile(tile, lang, exe, psm, height=None):
    from PIL import ImageOps
    if height or tile.height < 32:
        scale = min(3, (height or 40)/tile.height)
        tile = tile.resize((max(1,int(tile.width*scale)), max(1,int(tile.height*scale))))
    stream = io.BytesIO()
    ImageOps.expand(tile, border=14, fill="white").save(stream, "PNG")
    command = [exe, "stdin", "stdout", "-l", lang, "--psm", psm, "-c", "tessedit_create_tsv=1"]
    data = subprocess.run(command, input=stream.getvalue(), capture_output=True, timeout=12)
    check(data.returncode == 0, "本地 OCR 失败，请检查所选语言包")
    parts = [s.split("\t", 11) for s in data.stdout.decode().splitlines() if s.startswith("5\t")]
    words = [x for x in parts if len(x)==12 and x[-1].strip()]
    value = re.sub(r"(?<=[\u3400-\u9fff]) +(?=[\u3400-\u9fff])", "", " ".join(x[-1] for x in words))
    return value, min((float(x[-2]) for x in words), default=-1)


def scan(image, lang, budget):
    from PIL import ImageOps
    check(lang, "图片和扫描页需要 --ocr 及本地语言包，或改用逐格转录模式")
    exe = shutil.which("tesseract")
    check(exe, "本机缺少 Tesseract，请用逐格转录模式")
    available = subprocess.run([exe, "--list-langs"], capture_output=True, timeout=10)
    check(set(lang.split("+")) <= set(available.stdout.decode().splitlines()), "本机缺少所选 OCR 语言包")
    gray = ImageOps.exif_transpose(image).convert("L")
    ink = gray.point(lambda v: 255 if v < 150 else 0)
    ys = lines(ink, True)
    xs = lines(ink.crop((0, ys[0][0], ink.width, ys[-1][1]+1)), False)
    budget["ocr"] += (len(xs)-1)*(len(ys)-1)
    check(budget["ocr"] <= 600, "OCR 一批最多 600 格，请拆分")
    # Require each edge to cross every adjacent cell, including outer borders.
    for vertical, bands, cross in [(True, xs, ys), (False, ys, xs)]:
        for start, end in bands:
            mid = (start + end)//2
            for a, b in zip(cross, cross[1:]):
                lo, hi = a[1]+1, b[0]
                strip = ink.crop((mid, lo, mid+1, hi) if vertical else (lo, mid, hi, mid+1))
                check(strip.histogram()[255] >= (hi-lo)*.9, "边线不连续或有合并格，请核对并逐格转录")
    grid, unsure = [], {}
    for i, (top, bottom) in enumerate(zip(ys, ys[1:]), 1):
        row = []
        for j, (left, right) in enumerate(zip(xs, xs[1:]), 1):
            tile = gray.crop((left[1]+2, top[1]+2, right[0]-1, bottom[0]-1))
            bounds = tile.point(lambda v: 255 if v < 170 else 0).getbbox()
            value = ""
            if bounds:
                tile = tile.crop(bounds)
                check(tile.width*tile.height <= 2000000, "单格过大，请确认网格边界")
                value, confidence = read_tile(tile, lang, exe, "7")
                if confidence < 85:
                    note = "OCR 低把握"
                    # A short isolated word can disappear under line segmentation.
                    if confidence < 40:
                        other, score = read_tile(tile, lang.split("+")[0] if not value else lang,
                                                 exe, "13" if not value else "7", 56 if not value else 35)
                        if other and score > confidence:
                            other, value = value, other
                        if other and other != value:
                            note += "，另一候选 " + other[:50]
                    unsure[i, j] = note
            row.append(value)
        grid.append(row)
    return grid, unsure


def auto(path, lang, budget):
    if path.suffix.lower() == ".pdf":
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            check(not pdf.doc.encryption, "不处理加密 PDF")
            check(1 <= len(pdf.pages) <= 50, "PDF 应有 1 至 50 页")
            for n, page in enumerate(pdf.pages, 1):
                try:
                    tables = page.extract_tables()
                    check(len(tables) <= 1, "每页限一张表，请先分开")
                    if tables and any(cell for row in tables[0] for cell in row):
                        yield n, "PDF 文字", tables[0], {}
                    else:
                        check(lang, "没有可直接提取的网格文字，请使用 --ocr 或逐格转录")
                        check(page.width*page.height*(240/72)**2 <= 20000000, "扫描页分辨率超限")
                        image = page.to_image(resolution=240).original
                        yield n, "本地 OCR", *scan(image, lang, budget)
                except Stop as e:
                    raise Stop(f"第 {n} 页，{e}") from e
                finally:
                    page.close()
    else:
        from PIL import Image
        check(path.suffix.lower() in {".png", ".jpg", ".jpeg"}, "仅支持 PNG、JPEG 和 PDF")
        with Image.open(path, formats=["PNG", "JPEG"]) as im:
            check(im.width*im.height <= 20000000 and im.n_frames == 1, "仅支持不超过 2000 万像素的单张图片")
            if "A" in im.getbands() or "transparency" in im.info:
                rgba = im.convert("RGBA")
                im = Image.new("RGB", rgba.size, "white")
                im.paste(rgba, mask=rgba.getchannel("A"))
            yield 1, "本地 OCR", *scan(im, lang, budget)


def transcript(path):
    """Data-only transcription, never open any file named in the JSON."""
    pages = json.loads(path.read_text("utf-8-sig"))
    check(type(pages) is list and 1 <= len(pages) <= 50, "转录需要 1 至 50 个页面对象")
    seen = {}
    for page in pages:
        check(isinstance(page, dict) and set(page)=={"file","page","rows","unsure"}, "转录字段不全")
        name, n, grid = page["file"], page["page"], page["rows"]
        check(isinstance(name,str) and name.strip() and not re.search(r"[/\\:\n\r]", name), "转录只填文件名")
        check(type(n) is int and n == seen.get(name,0) + 1, "请按每份文件从第 1 页起连续转录")
        seen[name] = n
        check(len(seen) <= 30, "最多 30 份原件")
        check(type(grid) is list and grid and type(grid[0]) is list and type(page["unsure"]) is list, "转录表格式有误")
        flags = {}
        for coord in page["unsure"]:
            check(type(coord) is list and len(coord)==2 and all(type(t) is int for t in coord)
                  and 1 <= coord[0] <= len(grid) and 1 <= coord[1] <= len(grid[0]), "待核坐标越界")
            flags[tuple(coord)] = "转录存疑"
        yield name, n, "逐格转录", grid, flags


def collect(args):
    if args.demo or args.transcript:
        check(not args.files and not args.ocr, "演示、转录、原件提取三种输入需分开")
        src = HERE/"references/demo.json" if args.demo else args.transcript
        check(src.is_file() and not src.is_symlink() and src.stat().st_size <= 8000000, "转录需为本地小于 8 MB 的 JSON")
        yield from transcript(src)
        return
    check(1 <= len(args.files) <= 30, "请选择 1 至 30 个原件")
    if args.ocr:
        check(re.fullmatch(r"[a-zA-Z_]{2,20}(\+[a-zA-Z_]{2,20}){0,2}", args.ocr), "语言参数示例 chi_sim+eng")
    ids, names, budget = set(), set(), {"ocr":0}
    for i, path in enumerate(args.files, 1):
        check(path.is_file() and not path.is_symlink() and path.stat().st_size <= 20000000, f"第 {i} 份原件不是本地常规文件或超过 20 MB")
        key = (path.stat().st_dev, path.stat().st_ino)
        check(key not in ids and path.name not in names, "原件重复或同名，请核对来源")
        ids.add(key)
        names.add(path.name)
        try:
            for page in auto(path, args.ocr, budget):
                yield path.name, *page
        except Stop as e:
            raise Stop(f"第 {i} 份原件，{e}") from e


def column(n):
    out = ""
    while n:
        n, rem = divmod(n-1, 26)
        out = chr(65 + rem) + out
    return out


def check_text(v):
    check(isinstance(v, str) and len(v) <= 2000 and not re.search(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", v),
        "每格用不超过 2000 字的文本，空白填空字符串。合并格请先拆开核对")
    return v.strip()


def prepare(pages):
    header = None
    detail = []
    warnings = []
    totals = []
    highlight, total_flags = set(), set()
    ledgers = {}
    count = used = total_chars = 0
    for name, page, mode, grid, flags in pages:
        count += 1
        check(count <= 50, "每批最多 50 页")
        check(len(name) <= 255, "文件名过长")
        check_text(name)
        check(isinstance(grid,list) and len(grid) >= 2 and isinstance(grid[0],list)
              and 2 <= len(grid[0]) <= 40, "每页至少需表头和一行数据，限 2 至 40 列")
        used += len(grid)*len(grid[0])
        check(used <= CELL_LIMIT, "表格超过 5 万格，请分批处理")
        cols = [check_text(x) for x in grid[0]]
        total_chars += sum(map(len, cols))
        where = f"第 {count} 张表"
        check(all(cols) and len(set(cols)) == len(cols) and not set(cols).intersection(META+["待核格数","范围行数","提取时明细和","提取时金额核对"]),
              f"{where}的表头缺失、重复或与定位列重名，请核对")
        if header is None:
            header = cols
        check(set(header) == set(cols), f"{where}的列名与首表不符，未拼接。请核对表头或分批处理")
        order = [cols.index(c) for c in header]
        kinds = list(map(label, header))

        def unique(options):
            indices = [i for i, kind in enumerate(kinds) if kind in options]
            return indices[0] if len(indices) == 1 else None

        qty, price, amount = map(unique, [QUANTITY, PRICE, AMOUNT])
        ledger = ledgers.setdefault(name, {"all":[], "section":[], "totals":[], "sub_issue":False})
        unsure_header = amount is not None and (1, order[amount]+1) in flags
        for j, pos in enumerate(order):
            if (1,pos+1) in flags:
                highlight.add((1,j+1))
                warnings.append([name,page,1,column(j+1)+"1",header[j],header[j],flags[1,pos+1]])
        for n, raw in enumerate(grid[1:], 2):
            check(isinstance(raw, list) and len(raw) == len(header),
                  f"{where}表内第 {n} 行列数不一致，未自动移位")
            src = [name, page, n, mode]
            data = [check_text(raw[x]) for x in order]
            total_chars += sum(map(len, data))
            check(total_chars <= 4000000, "表格超过 400 万字，请拆分")
            check(data != header, f"{where}表内第 {n} 行疑似重复表头，请核实")
            marks = {j: [flags[n,k+1]] for j,k in enumerate(order) if (n,k+1) in flags}
            def flag(j, why):
                marks.setdefault(j, []).append(why)
            values = list(data)
            kind_total, marker = classify(data, kinds)
            if marker is not None and not kind_total:
                flag(marker, "疑似汇总标签与明细字段并存，请核对行类型")
            for j, (kind, value) in enumerate(zip(kinds, data)):
                if not value:
                    if not kind_total:
                        flag(j, "空格需对照原表")
                elif kind in NUMBER and j != marker:
                    num = number(value)
                    if num is None:
                        flag(j, "数值格式不明，保留原文")
                    else:
                        values[j] = num
                if "�" in value or "(cid:" in value or "?" in value or "？" in value:
                    flag(j, "疑似字符缺失")
                if "\n" in value:
                    flag(j, "格内多行，请查是否串行")
            money = values[amount] if amount is not None else None
            if kind_total:
                sub = kind_total in SUBS
                indexes = ledger["section"] if sub else ledger["all"]
                reason = "过往明细不全或金额列不唯一，请核对"
                result = None
                if kind_total in OTHER_TOTALS:
                    reason = "合计口径可能不同，请核对税费及范围"
                elif indexes and all(isinstance(v, Decimal) for v,_ in indexes) and isinstance(money, Decimal):
                    result = sum(v for v,_ in indexes)
                    if len(result.as_tuple().digits) > 15:
                        result, reason = None, "明细和超出安全精度，请人工核对"
                    elif marks or unsure_header or any(risk for _,risk in indexes) or (not sub and ledger["sub_issue"]):
                        reason = "待核对，明细金额、表头或汇总行存疑"
                        if result != money:
                            reason += "且金额不符"
                    else:
                        reason = "算术相符，仍需核对原文" if result == money else "金额不符，请查原表与范围"
                row = [*data,*src,len(indexes),result,reason]
                totals.append(row)
                if kind_total in TOTALS:
                    ledger["totals"].append((len(ledger["all"]), row))
                elif reason != "算术相符，仍需核对原文":
                    ledger["sub_issue"] = True
                if kind_total not in OTHER_TOTALS:
                    ledger["section"] = []
                for j, msg in marks.items():
                    total_flags.add((len(totals)+1,j+1))
                    warnings.append([*src[:3], "原表合计 "+column(j+1)+str(len(totals)+1), header[j],data[j],"、".join(msg)])
                continue
            if None not in (qty, price, amount) and all(isinstance(values[k],Decimal) for k in (qty,price,amount)):
                if values[qty]*values[price] != money:
                    flag(amount, "数量乘单价与金额不同，请查折扣或取整")
            for j, msg in sorted(marks.items()):
                highlight.add((len(detail)+2,j+1))
                warnings.append([*src[:3],column(j+1)+str(len(detail)+2),header[j],data[j],"、".join(msg)])
            entry = (money, unsure_header or amount in marks or marker is not None)
            ledger["section"].append(entry)
            ledger["all"].append(entry)
            detail.append([*values,*src,len(marks)])
    check(detail, "未提取到明细，请核实表头和行数")
    no_final = 0
    for ledger in ledgers.values():
        if not ledger["totals"] or ledger["totals"][-1][0] != len(ledger["all"]):
            no_final += 1
        for k, row in ledger["totals"]:
            if len(ledger["totals"]) != 1 or k != len(ledger["all"]):
                row[-2:] = [None, "合计范围不明，请核对原表"]
    bad = {i for i,r in enumerate(totals,2) if r[-1] != "算术相符，仍需核对原文"}
    sheets = [
        ("表格明细", header + META + ["待核格数"], detail, highlight),
        ("待核对", META[:3]+["提取时位置","列名","识别原文","待核原因"],warnings,set()),
        ("原表合计", header+META+["范围行数","提取时明细和","提取时金额核对"],totals,
         total_flags | {(i,len(header)+7) for i in bad})]
    return sheets, dict(pages=count, details=len(detail), review_cells=len(warnings),
                       total_rows=len(totals), review_totals=len(bad), files_without_final_total=no_final)


# A narrow, data-only XLSX writer for WorkBuddy Python hosts. No formulas, links,
# macros, custom XML, user-controlled sheet names or external relationships.
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def styles():
    fonts = "".join(
        f'<font>{bold}<sz val="10"/><color rgb="FF{color}"/><name val="Helvetica Neue"/></font>'
        for color,bold in [("213844",""),("14494A","<b/>"),("884706","<b/>")])
    colors = "".join(f'<fill><patternFill patternType="solid"><fgColor rgb="FF{x}"/><bgColor indexed="64"/></patternFill></fill>'
                     for x in ["D7EDEB","FFF1BC"])
    base = '<xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>'
    nums = ''.join(f'<numFmt numFmtId="{163+i}" formatCode="#,##0.{"0"*i}"/>' for i in range(1,7))
    xfs = [base]
    for f, b, h, fmt in [(1,2,"center",0), (0,0,"left",49), (2,3,"left",49)] + [
            (f,b,"right",fmt) for f,b in [(0,0),(2,3)] for fmt in [3,*range(164,170)]]:
        xfs.append(f'<xf numFmtId="{fmt}" fontId="{f}" fillId="{b}" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyAlignment="1">'
                   f'<alignment horizontal="{h}" vertical="center" wrapText="1"/></xf>')
    return (f'<styleSheet xmlns="{NS}"><numFmts count="6">{nums}</numFmts><fonts count="3">{fonts}</fonts>'
            '<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
            f'{colors}</fills><borders count="1"><border/></borders><cellStyleXfs count="1">{base}</cellStyleXfs>'
            f'<cellXfs count="{len(xfs)}">{"".join(xfs)}</cellXfs><cellStyles count="1">'
            '<cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')


def worksheet(headers, body, flagged):
    from unicodedata import east_asian_width
    from math import ceil

    def size(line):
        return sum(2 if east_asian_width(c) in {"W","F"} else 1 for c in line)

    cols = []
    widths = []
    data = [headers] + body
    for i, values in enumerate(zip(*data),1):
        width = min(52, max(15, size(headers[i-1])+7, max(size(str(x)) + (5 if isinstance(x,Decimal) else 0) for x in values)+5))
        widths.append(width)
        cols.append(f'<col min="{i}" max="{i}" width="{width}" customWidth="1"/>')
    rows = []
    for i, row in enumerate(data,1):
        cells, height = [], 25 if i == 1 else 22
        for j, value in enumerate(row,1):
            warn = (i,j) in flagged
            addr = column(j)+str(i)
            if isinstance(value,(Decimal,int)):
                scale = max(0,-Decimal(value).as_tuple().exponent)
                style = 4 + scale + 7*warn
                cells.append(f'<c r="{addr}" s="{style}"><v>{Decimal(value):f}</v></c>')
            else:
                txt = value or ""
                height = max(height, 17*sum(max(1,ceil(size(z)/(widths[j-1]-4))) for z in txt.split("\n")) + 5)
                style = 3 if warn else (1 if i == 1 else 2)
                literal = re.sub(r"_(?=x[0-9a-fA-F]{4}_)", "_x005F_", txt)
                cells.append(f'<c r="{addr}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(literal)}</t></is></c>')
        rows.append(f'<row r="{i}" ht="{min(408,height)}" customHeight="1">{"".join(cells)}</row>')
    area = f"A1:{column(len(headers))}{len(data)}"
    return (f'<worksheet xmlns="{NS}"><dimension ref="{area}"/><sheetViews><sheetView workbookViewId="0">'
            '<pane xSplit="1" ySplit="1" topLeftCell="B2" activePane="bottomRight" state="frozen"/>'
            f'</sheetView></sheetViews><cols>{"".join(cols)}</cols><sheetData>{"".join(rows)}</sheetData>'
            f'<autoFilter ref="{area}"/></worksheet>')


def save(sheets, out):
    def relations(items):
        rows = [f'<Relationship Id="rId{i}" Type="{REL}/{typ}" Target="{path}"/>'
                for i,(typ,path) in enumerate(items,1)]
        return '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(rows)+'</Relationships>'
    buf = io.BytesIO()
    with ZipFile(buf,"w",ZIP_DEFLATED) as z:
        tags, items = [], []
        for idx, (tab, *args) in enumerate(sheets,1):
            path = f"worksheets/sheet{idx}.xml"
            items.append(("worksheet",path))
            tags.append(f'<sheet name="{tab}" sheetId="{idx}" r:id="rId{idx}"/>')
            z.writestr("xl/"+path,worksheet(*args))
        items.append(("styles","styles.xml"))
        z.writestr("xl/styles.xml",styles())
        z.writestr("xl/workbook.xml", f'<workbook xmlns="{NS}" xmlns:r="{REL}"><bookViews><workbookView activeTab="0"/></bookViews><sheets>{"".join(tags)}</sheets></workbook>')
        z.writestr("_rels/.rels",relations([("officeDocument","xl/workbook.xml")]))
        z.writestr("xl/_rels/workbook.xml.rels",relations(items))
        types = ''.join(f'<Override PartName="/xl/{p}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.{t}+xml"/>'
                        for t,p in items + [("sheet.main","workbook.xml")])
        z.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   f'<Default Extension="xml" ContentType="application/xml"/>{types}</Types>')
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os,"O_BINARY",0), 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(buf.getvalue())


def main():
    cli = argparse.ArgumentParser(description="规则表格转 Excel，逐格保留来源")
    cli.add_argument("files", type=Path, nargs="*")
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--demo",action="store_true")
    modes.add_argument("--transcript",type=Path)
    cli.add_argument("--ocr",metavar="chi_sim+eng")
    cli.add_argument("--out",required=True,type=Path)
    args = cli.parse_args()
    check(args.out.suffix.lower()==".xlsx" and not args.out.exists() and not args.out.is_symlink(),
          "请指定尚不存在的 .xlsx 输出")
    sheets, summary = prepare(collect(args))
    save(sheets, args.out)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Stop as trouble:
        print(trouble,file=sys.stderr)
    except ImportError as missing:
        print("缺少本地依赖", missing.name,file=sys.stderr)
    except subprocess.TimeoutExpired:
        print("OCR 超时，请按页拆分或逐格转录",file=sys.stderr)
    except Exception as err:
        print("文件、转录内容或输出异常，请检查格式、加密及权限。",type(err).__name__,file=sys.stderr)
    else:
        sys.exit(0)
    sys.exit(2)
