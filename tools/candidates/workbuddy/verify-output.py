"""Read-only, offline check of the 13 demo artifacts. Python 3.10+, standard library."""
from pathlib import Path
from xml.etree import ElementTree as ET
from decimal import Decimal
from zipfile import ZipFile
import argparse
import json
import re

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", nargs="?", type=Path, help="包含五个产品目录的实测产物文件夹")
args = parser.parse_args()
root = args.directory or next((p for p in (base / "实测产物", base.parent / "实测产物",
    base.parent / "wb/trial/实测产物") if p.is_dir()), None)
if root is None or not root.is_dir():
    parser.error("未找到实测产物，请在命令后指定产物目录。")
if not __debug__:
    parser.error("请不要使用 -O 或 -OO，防止关闭断言。")
used = set()


def path(rel):
    file = root / rel
    assert file.is_file() and file.stat().st_size and file.resolve().is_relative_to(root.resolve()), rel
    used.add(rel)
    return file


def text(rel):
    return path(rel).read_text(encoding="utf-8")


def office(rel):
    with ZipFile(path(rel)) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist()), rel
        assert "[Content_Types].xml" in z.namelist() and "_rels/.rels" in z.namelist()
        return {k: z.read(k) for k in z.namelist()}


def workbook(rel, names):
    data = office(rel)
    tree = ET.fromstring(data["xl/workbook.xml"])
    assert [s.get("name") for s in tree.findall(".//{*}sheet")] == names
    sheets = []
    for i in range(1, len(names) + 1):
        tab = ET.fromstring(data[f"xl/worksheets/sheet{i}.xml"])
        cells = {c.get("r"): c for c in tab.findall(".//{*}c")}
        sheets.append({key: "".join(value.itertext()) for key, value in cells.items()})
        if i == 1 and names[0] == "表格明细":
            styles = ET.fromstring(data["xl/styles.xml"])
            fill = styles.find("{*}cellXfs")[int(cells["B4"].get("s"))].get("fillId")
            colour = styles.find("{*}fills")[int(fill)].find(".//{*}fgColor")
            assert colour.get("rgb").endswith("FFF1BC")
            assert all(cells[f"A{n}"].get("t") == "inlineStr" for n in (2, 3, 4))
    return sheets


def quiz():
    folder = "lesson-plan-deck/科学练习/"
    teacher, student, handout, notes = [text(folder + n + ".html") for n in
        ("课堂互动答题（含答案）", "学生自主答题（无答案）", "学生练习卷", "教师讲评")]
    a, b = [json.loads(re.search(r'id="quiz">(.+?)</script>', t, re.S)[1]) for t in (teacher, student)]
    questions = a["questions"]
    assert [v["label"] for v in questions] == ["7", "9", "12", "15"]
    assert [v["answer"] for v in questions] == ["A", "AC", "空气中的水蒸气。", None]
    assert questions[1]["multi"] and "不计分" in notes
    assert b["student"] and b["questions"] == [
        {k: v for k, v in q.items() if k in ("label", "prompt", "choices", "multi")} for q in questions]
    for q in questions:
        assert q["prompt"] in notes and q["prompt"] in handout
        if q["explain"]:
            assert q["explain"] in notes and q["explain"] not in student + handout
    assert questions[2]["answer"] not in student + handout


def word():
    folder = "word-template-format/排版演示/"
    key = "word/document.xml"
    source, sample, out = [office(folder + n + ".docx") for n in ("模拟原稿", "模拟样稿", "排版结果")]
    assert {k: v for k, v in source.items() if k != key} == {k: v for k, v in out.items() if k != key}
    doc, new = [ET.fromstring(o[key]) for o in (source, out)]
    assert [t.text for t in doc.iterfind(".//{*}t")] == [t.text for t in new.iterfind(".//{*}t")]
    tb = [t.findall(".//{*}tbl") for t in (doc, new)]
    assert len(tb[0]) == len(tb[1]) == 1 and ET.tostring(tb[0][0]) == ET.tostring(tb[1][0])
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    sizes = {s.get(w+"styleId"): s.find("{*}rPr/{*}sz").get(w+"val") for s in
             ET.fromstring(sample["word/styles.xml"]).findall("{*}style") if s.get(w+"styleId") in
             {"Title", "Heading1", "Normal"}}
    assert sizes == {"Title":"38", "Heading1":"30", "Normal":"24"}
    paragraphs = new.findall("{*}body/{*}p")
    assert len(paragraphs) == 6
    for para, role in zip(paragraphs, ["Title","Normal","Heading1","Normal","Heading1","Normal"]):
        assert para.find("{*}r/{*}rPr/{*}sz").get(w+"val") == sizes[role]
    assert all(new.find(".//{*}pgMar").get(w+k) == "1440" for k in ("top","bottom","left","right"))
    log = text(folder + "排版核对清单.md")
    assert all(s in log for s in ("已排版 6 段","1 个顶层表格","25.4","样稿第 3 段"))


def report():
    folder = "evidence-report/夜读演示/"
    page = text(folder + "原文核对.html")
    doc = ET.fromstring(office(folder + "调研报告.docx")["word/document.xml"])
    body = "".join(doc.itertext())
    ids = {f"E{i}" for i in range(1,7)}
    refs = re.findall('href="#(E[0-9]+)"', page)
    assert len(refs) == 10 and set(refs) == ids and all(page.count(f'id="{key}"') == 1 for key in ids)
    assert len(doc.findall(".//{*}tbl")) == 1
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    assert [n.get(ns+"anchor") for n in doc.findall(".//{*}hyperlink")] == ["Source"+i for i in refs]
    assert {n.get(ns+"name") for n in doc.findall(".//{*}bookmarkStart")} == {"Source"+i for i in refs}
    for marker in ("428人次","412人次","215册","360册","数值冲突","口径差异","站点月报.pdf","值班交接.docx","试点访谈.md"):
        assert marker in body and marker in page


def excel():
    data, check, total = workbook("image-pdf-to-excel/模拟报价.xlsx", ["表格明细","待核对","原表合计"])
    assert [data[f"A{n}"] for n in range(2,5)] == ["00041","00042","00043"]
    assert [data[f"G{n}"] for n in range(2,5)] == ["1","1","2"]
    assert check["D2"] == "B4" and check["F2"] == data["B4"] == "香蕉"
    assert sum(Decimal(data[f"E{n}"]) for n in range(2,5)) == Decimal(total["K2"]) == Decimal("71.50")
    assert Decimal(total["E2"]) == Decimal("71.60") and "金额不符" in total["L2"]


def meeting():
    folder = "project-change-impact-reviewer/例会演示/"
    page = text(folder + "会议纪要.html")
    tasks, passages = workbook(folder + "待办核对.xlsx", ["行动清单","原文与待核项"])
    assert set(re.findall('data-a="([0-9]+)" data-b="([0-9]+)"', page)) == {
        ("0","3150"),("4000","7300"),("8050","10500"),("10700","13000"),("14200","16800")}
    assert "如果确认有预算" in page and "直播" not in str(tasks)
    assert tasks["J4"] == "方宁" and tasks["K4"] == "下周三"
    assert tasks["J5"] == tasks["K5"] == "待核实"
    for n in (4,5):
        assert tasks[f"C{n}"] == tasks[f"D{n}"] == "待确认"
        assert tasks[f"A{n}"] == passages[f"A{n}"]
        assert tasks[f"B{n}"] in passages[f"G{n}"] and passages[f"G{n}"] in page
        assert tasks[f"I{n}"] in page


for test in (quiz, word, report, excel, meeting):
    test()
    print("OK", test.__name__)
assert len(used) == 13
print("5 项演示，13 份产物回读通过。")
