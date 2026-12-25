"""Append value-only Excel/CSV exports, keeping every source row and duplicate."""
import argparse
import csv
import io
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import defusedxml  # Required for parsing XML with openpyxl.
from openpyxl import Workbook, load_workbook
from openpyxl.cell import Cell
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

META = ["核对结果", "来源文件", "来源工作表", "原行号"]
MAX_CELLS = 300000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path, sheet):
    require(not path.is_symlink() and path.is_file(), "需要明确指定普通本地文件")
    require(path.stat().st_size <= 12000000, "单个文件上限 12 MB")
    suffix = path.suffix.lower()
    data = path.read_bytes()
    if suffix == ".csv":
        reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        while True:
            start = reader.line_num + 1
            row = next(reader, None)
            if row is None:
                break
            yield "CSV", start, row
        return
    require(suffix == ".xlsx", "只支持 .xlsx 和 UTF-8 .csv")
    with ZipFile(io.BytesIO(data)) as z:
        require(len(z.infolist()) <= 500 and sum(f.file_size for f in z.infolist()) <= 32000000,
                "工作簿解压后过大")
        require(not any(n.lower().endswith("vbaproject.bin") for n in z.namelist()), "请改用无宏纯值表")
    book = load_workbook(io.BytesIO(data), keep_links=False, data_only=False)
    require(sheet is not None or len(book.sheetnames) == 1, "多个工作表时请用 --sheet 指定共同表名")
    name = sheet if sheet is not None else book.sheetnames[0]
    require(name in [s.title for s in book.worksheets], "未找到指定工作表")
    ws = book[name]
    require(ws.sheet_state == "visible" and not ws.merged_cells.ranges, "请提供可见且不含合并单元格的表")
    require(ws.max_column <= 100 and ws.max_row * ws.max_column <= MAX_CELLS, "表格范围超限")
    require(not any(c.hidden for c in ws.column_dimensions.values()), "存在隐藏列，请确认后另存")
    for n, cells in enumerate(ws.iter_rows(), 1):
        require(not ws.row_dimensions[n].hidden, f"第 {n} 行隐藏，请确认后另存")
        require(all(c.data_type not in ("f","e") for c in cells), f"第 {n} 行有公式或错误，请另存纯值表")
        yield name, n, [c.value for c in cells]


def collect(paths, key, sheet):
    require(2 <= len(paths) <= 30, "请选择 2 至 30 份导出")
    seen, fields, records, totals = set(), [], [], []
    for path in paths:
        st = path.stat()
        identity = (st.st_dev, st.st_ino)
        require(identity not in seen, "输入重复，检查文件清单")
        seen.add(identity)
        source = f"{len(seen):02d} · {path.name}"
        stream = rows(path, sheet)
        first = next(stream, None)
        require(first and 1 <= len(first[2]) <= 100, "首行必须为 1 至 100 列的表头")
        columns = [v.strip() if isinstance(v, str) else "" for v in first[2]]
        require(all(columns) and len(set(columns)) == len(columns)
                and not set(columns).intersection(META), "表头为空、重复或与溯源列重名")
        require(key in columns, "文件缺少指定查重列")
        fields.extend(c for c in columns if c not in fields)
        require(len(fields) <= 100 and (len(records)+1)*len(fields) <= MAX_CELLS, "总表超过容量")
        before = len(records)
        for name, n, values in stream:
            if all(v in ("",None) for v in values):
                continue
            require(len(values) == len(columns), f"第 {n} 行列数不匹配")
            obj = dict(zip(columns, values))
            k = obj[key]
            require(k is None or isinstance(k,str), f"第 {n} 行的编号须为文本，请先核对前导零并另存文本编号")
            require(not k or not k.strip() or k.strip() == k, f"第 {n} 行编号两端有空格，请核实")
            require((len(records)+1)*len(fields) <= MAX_CELLS, "总表超过容量")
            records.append((k if k and k.strip() else "", source, name, n, obj))
        require(len(records) > before, "存在无明细的表")
        totals.append((source, first[0], len(records)-before, columns))
    return fields, records, totals


def append(ws, values):
    cells = []
    for v in values:
        if isinstance(v, str):
            require(len(v) <= 32767, "字段过长")
        cell = Cell(ws, value=v)
        if isinstance(v, str):
            cell.data_type = "s"  # Never emit formulas from CSV or formula-like text.
        cells.append(cell)
    ws.append(cells)


def merge(paths, key, output, sheet=None):
    require(output.suffix.lower()==".xlsx" and not output.exists(), "请指定新的 .xlsx 文件名")
    fields, records, totals = collect(paths, key, sheet)
    counts = Counter(r[0] for r in records)
    book = Workbook()
    summary = book.active
    summary.title = "汇总"
    detail = book.create_sheet("合并明细")
    review = book.create_sheet("重复与缺号")
    append(summary, ["来源文件","工作表","明细行数","重复涉及行","缺号行","缺少的列"])
    for ws in (detail,review):
        append(ws, META + fields)
    dup, missing = Counter(), Counter()
    for k, source, name, n, obj in records:
        state = "唯一"
        if not k:
            state = "缺号"
            missing[source] += 1
        elif counts[k] > 1:
            state = "重复"
            dup[source] += 1
        row = [state,source,name,n] + [obj.get(c) for c in fields]
        append(detail,row)
        if state != "唯一":
            append(review,row)
    for source,name,total,cols in totals:
        absent = "、".join(c for c in fields if c not in cols)
        require(len(absent) <= 32767, "列名过长")
        append(summary,[source,name,total,dup[source],missing[source],absent or "无"])
    append(summary,["合计","全部",len(records),sum(dup.values()),sum(missing.values()),"按列名对齐"])
    for ws in book:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        ws.sheet_view.showGridLines = False
        ws.row_dimensions[1].height = 26
        for col,c in enumerate(ws[1],1):
            c.font = Font(bold=True,color="FFFFFF")
            c.fill = PatternFill("solid",fgColor="15675F" if ws != review else "994621")
            ws.column_dimensions[get_column_letter(col)].width = 32 if col in (1,2,6) else 18
    for cell in summary[summary.max_row]:
        cell.font = Font(bold=True,color="14584B")
        cell.fill = PatternFill("solid",fgColor="E0F2EE")
    buffer = io.BytesIO()
    book.save(buffer)
    with output.open("xb") as dest:
        dest.write(buffer.getvalue())
    return len(records), sum(dup.values()), sum(missing.values())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("inputs",type=Path,nargs="*")
    p.add_argument("--key")
    p.add_argument("--sheet")
    p.add_argument("--demo",action="store_true")
    p.add_argument("--out",type=Path,required=True)
    a = p.parse_args()
    if a.demo:
        if a.inputs or a.key is not None or a.sheet is not None:
            p.error("演示不能混用实际文件或参数")
        a.key = "订单号"
        a.inputs = [Path(__file__).parent.parent/"references"/f for f in ("east.csv","west.csv")]
    if not a.key:
        p.error("指定查重列 --key")
    try:
        print("合并 %d 行，重复涉及 %d 行，缺号 %d 行。原行全部保留。" %
              merge(a.inputs,a.key,a.out,a.sheet))
    except (UnicodeError,csv.Error):
        p.error("请核实 CSV 为 UTF-8 且使用逗号分隔")
    except ValueError as exc:
        p.error(str(exc))
    except Exception:
        p.error("读取或写入失败，请核实文件格式、访问权限和输出位置")
