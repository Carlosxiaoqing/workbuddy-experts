import csv
from decimal import Decimal, ROUND_HALF_UP
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION


def table(path, sheet):
    data = safe_file(path, {".csv", ".xlsx"})
    if path.suffix.lower() == ".csv":
        check(not sheet, "CSV 不需要工作表名。")
        yield from csv.reader(
            io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True
        )
        return
    import defusedxml
    from openpyxl import load_workbook

    wb = load_workbook(io.BytesIO(data), data_only=False, keep_links=False)
    check(sheet or len(wb.sheetnames) == 1, "请用 --sheet 明确指定工作表。")
    check(
        (sheet or wb.sheetnames[0]) in [w.title for w in wb.worksheets],
        "找不到指定工作表。",
    )
    ws = wb[sheet or wb.sheetnames[0]]
    check(
        ws.max_row <= 100
        and ws.max_column <= 100
        and not ws.merged_cells.ranges
        and ws.sheet_state == "visible",
        "仅支持可见的纯值汇总表，最多 100 行、100 列，无合并单元格。",
    )
    check(
        not any(x.hidden for x in ws.column_dimensions.values()), "请核对隐藏列后另存。"
    )
    for n, row in enumerate(ws.iter_rows(), 1):
        check(
            not ws.row_dimensions[n].hidden
            and not any(c.data_type in {"f", "e"} for c in row),
            f"第 {n} 行隐藏或含公式、错误值，请另存纯值表。",
        )
        yield [c.value for c in row]


def number(v, n, integer=False):
    s = str(v).strip()
    check(
        re.fullmatch(r"[0-9]{1,9}" if integer else r"[0-9]{1,9}(?:\.[0-9]{1,2})?", s),
        f"第 {n} 行缺数或数值格式错误，请核实。",
    )
    return Decimal(s)


def read_data(args):
    rows = table(args.input, args.sheet)
    fields = [args.store, args.period, args.sales, args.orders]
    header = [str(c).strip() for c in next(rows, [])]
    check(
        len(set(fields)) == 4 and all(header.count(k) == 1 for k in fields),
        "缺少指定列或列名重复，请明确门店、期间、销售额和订单量四列。",
    )
    idx = [header.index(k) for k in fields]
    pairs = {}
    for n, row in enumerate(rows, 2):
        if all(x is None or x == "" for x in row):
            continue
        check(n <= 100 and len(row) == len(header), f"第 {n} 行列数不符或行数超限。")
        store, period, sales, orders = [row[i] for i in idx]
        store = short(store, 10, "门店")
        check(
            store[0] not in "=+-@" and store not in {"合计", "汇总", "总计", "小计"},
            "请排除公式式标签与汇总行。",
        )
        check(period is not None, f"第 {n} 行缺少期间。")
        period = str(period).strip()
        check(
            period in (args.before, args.after),
            f"第 {n} 行期间不匹配，请先提取指定两期。",
        )
        key = (store, period)
        check(key not in pairs, f"第 {n} 行门店与期间重复，请提供每店每期一行的汇总。")
        v, q = number(sales, n), number(orders, n, True)
        check(q or not v, f"第 {n} 行订单为零但有销售额。")
        pairs[key] = (v, q, n)
    stores = sorted(set(k[0] for k in pairs))
    check(
        1 <= len(stores) <= 8 and len(pairs) == 2 * len(stores),
        "需要 1–8 家门店，每家两期齐全，缺值不补零。",
    )
    return stores, [[pairs[s, p] for s in stores] for p in (args.before, args.after)]


def fmt(v):
    return (
        f"{v.quantize(Decimal('.01'),rounding=ROUND_HALF_UP):,.2f}"
        if v is not None
        else "待核"
    )


def delta(old, new):
    if not old or new is None:
        return "基期不可比"
    v = ((new - old) * 100 / old).quantize(Decimal(".1"), rounding=ROUND_HALF_UP)
    return f"{v:+.1f}%"


def build(args):
    names, (a, b) = read_data(args)
    periods = (args.before, args.after)

    def metrics(data):
        rev = sum(t[0] for t in data)
        count = sum(t[1] for t in data)
        return rev, count, rev / count if count else None

    old, new = metrics(a), metrics(b)
    changes = [y[0] - x[0] for x, y in zip(a, b)]
    scope = "模拟数据   /   " if args.demo else ""
    label = scope + args.before + "   →   " + args.after
    source = "门店顺序与输入记录序号（表头为第 1 条）\n" + "\n".join(
        f"{s}   {x[2]} → {y[2]}" for s, x, y in zip(names, a, b)
    )
    deck = new_deck()
    slide = page(
        deck,
        "经营复盘     /     " + label,
        source + "\n销售额单位为元。客单价按总销售额除以总订单量。",
        True,
    )
    text(slide, "本期销售额（元）", 0.7, 1.45, 8, 0.5, 23, MINT)
    text(slide, fmt(new[0]), 0.65, 2.05, 11.9, 1.38, 75, PAPER, True)
    text(
        slide, "较上期   " + delta(old[0], new[0]), 0.7, 3.64, 11.7, 0.6, 28, MINT, True
    )
    box(slide, 0.7, 4.75, 11.9, 0.015, MINT)
    for i, (k, v) in enumerate(
        [
            ("门店", f"{len(names)} 家"),
            ("订单量", f"{new[1]:,} 单"),
            ("客单价", fmt(new[2]) + " 元" if new[2] is not None else "无订单"),
        ]
    ):
        text(slide, k, 0.7 + i * 4, 5.12, 3.7, 0.4, 17, MINT)
        text(slide, v, 0.7 + i * 4, 5.72, 3.8, 0.76, 32, PAPER, True)
    slide = page(deck, "门店对比     /     " + label, source)
    text(slide, "各店销售额的两期变化", 0.7, 1.08, 11.8, 0.7, 32, INK, True)
    data = CategoryChartData()
    data.categories = names
    for key, values in zip(periods, (a, b)):
        data.add_series(key, [float(x[0]) for x in values], number_format="#,##0.00")
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(0.65),
        Inches(1.98),
        Inches(12),
        Inches(4.66),
        data,
    ).chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.size = Pt(14)
    chart.category_axis.tick_labels.font.size = Pt(12)
    chart.value_axis.tick_labels.font.size = Pt(12)
    for series, c in zip(chart.series, ("91B9B2", TEAL)):
        series.format.fill.solid()
        series.format.fill.fore_color.rgb = RGBColor.from_string(c)
    text(
        slide,
        "单位为元，图表内嵌两期数据。原表位置见本页备注。",
        0.7,
        6.78,
        12,
        0.3,
        13,
        TEAL,
    )
    slide = page(deck, "变化明细     /     " + label, source)
    text(slide, "按销售额增减排序", 0.7, 1.03, 11, 0.68, 32, INK, True)
    cols = [
        ("门店", 0.7, 2.6),
        (args.before, 3.4, 2.2),
        (args.after, 5.75, 2.2),
        ("增减额（元）", 8.1, 2.3),
        ("变化率", 10.55, 2),
    ]
    for j, (title, x, w) in enumerate(cols):
        text(slide, title, x, 1.93, w, 0.41, 16, TEAL, True, j > 0)
    for rank, i in enumerate(sorted(range(len(names)), key=changes.__getitem__)):
        y = 2.5 + rank * min(0.94, 4.4 / len(names))
        box(slide, 0.7, y, 11.9, 0.012, "B7C9BF")
        vals = [
            names[i],
            fmt(a[i][0]),
            fmt(b[i][0]),
            fmt(changes[i]),
            delta(a[i][0], b[i][0]),
        ]
        for j, (_, x, w) in enumerate(cols):
            text(
                slide,
                vals[j],
                x,
                y + 0.035,
                w,
                0.44,
                16,
                CORAL if j >= 3 and changes[i] < 0 else INK,
                j == 0,
                j > 0,
            )
    slide = page(
        deck,
        "复盘讨论     /     " + label,
        source + "\n没有流量、退单或促销证据时，不归因。",
    )
    text(slide, "哪些变化值得追问？", 0.7, 1.1, 12, 0.74, 34, INK, True)
    i = changes.index(min(changes))
    points = [
        (
            "订单量",
            (
                f"{old[1]:,} 单 → {new[1]:,} 单，变化率为 {delta(old[1],new[1])}。"
                if old[1]
                else f"上期无订单，本期 {new[1]:,} 单。"
            ),
        ),
        (
            "客单价",
            (
                f"{fmt(old[2])} 元 → {fmt(new[2])} 元。请核对两期商品结构。"
                if None not in (old[2], new[2])
                else "至少一期没有订单，无法比较客单价。"
            ),
        ),
        (
            "建议核查",
            (
                f"{names[i]} 销售额减少 {fmt(-changes[i])} 元，建议复核退单和营业天数。"
                if changes[i] < 0
                else "各店销售额均未下降，建议核对活动费用和毛利。"
            ),
        ),
    ]
    for j, (k, v) in enumerate(points):
        y = 2.19 + j * 1.32
        box(slide, 0.7, y, 11.9, 0.018, "AFC6BF")
        text(slide, k, 0.7, y + 0.24, 2.12, 0.66, 20, TEAL, True)
        text(slide, v, 2.86, y + 0.24, 9.72, 0.66, 21, INK)
    text(
        slide,
        "以上为待核问题，销售数据本身无法说明变化原因。",
        0.7,
        6.66,
        12,
        0.34,
        14,
        TEAL,
    )
    save(deck, args.out)
    return dict(
        slides=4,
        stores=len(names),
        sales=fmt(new[0]),
        orders=int(new[1]),
        average=fmt(new[2]),
        change=delta(old[0], new[0]),
    )


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--demo", action="store_true")
    g.add_argument("--input", type=Path)
    p.add_argument("--out", type=Path, required=True)
    for field in ("sheet", "before", "after", "store", "period", "sales", "orders"):
        p.add_argument("--" + field)
    a = p.parse_args()
    if a.demo:
        check(
            not any((a.before, a.after, a.sheet, a.store, a.period, a.sales, a.orders)),
            "演示不混用真实参数。",
        )
        a.input = REF / "stores.csv"
        a.before, a.after = "10月", "11月"
    for k, v in zip(
        ("store", "period", "sales", "orders"), ("门店", "期间", "销售额", "订单量")
    ):
        if getattr(a, k) is None:
            setattr(a, k, v)
    a.before = short(a.before, 10, "上期")
    a.after = short(a.after, 10, "本期")
    check(
        a.before != a.after and all(s[0] not in "=+-@" for s in (a.before, a.after)),
        "两期名称重复或非法。",
    )
    return build(a)


if __name__ == "__main__":
    run_cli(main)
