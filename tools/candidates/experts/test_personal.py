from pathlib import Path as P
import subprocess, sys, json, hashlib, tempfile, shutil, ast, csv
from zipfile import ZipFile
from pypdf import PdfReader, PdfWriter

BASE = P(__file__).resolve().parent
results = []


def read_csv(d):
    return list(csv.reader(d.read_text(encoding="utf-8-sig").splitlines()))


def check_item(item, d):
    p = BASE.parents[2] / "candidates" / item["file"]
    s = item["slug"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == item["sha256"]
    with ZipFile(p) as z:
        z.extractall(d)
    script = next((d / s).rglob("create.py"))
    obj = next(
        ast.literal_eval(node.value)
        for node in ast.parse(script.read_text()).body
        if isinstance(node, ast.Assign) and node.targets[0].id == "DEMO"
    )
    config = json.loads((BASE / "personal.json").read_text())[item["source_slug"]]
    labels = []

    def run(data="demo", fail=False, dest=None):
        out = dest or d / f"test{len(labels)}"
        if data == "demo":
            args = ["--demo"]
        else:
            src = d / "input.json"
            src.write_text(json.dumps(data, ensure_ascii=False))
            args = ["--input", str(src)]
        r = subprocess.run(
            [sys.executable, "-IB", str(script), *args, "--out", str(out)],
            capture_output=True,
            text=True,
            timeout=20,
            cwd=script.parents[1],
        )
        assert (r.returncode != 0) == fail, (s, r.stderr, r.stdout)
        if fail:
            assert dest or not out.exists()
        else:
            names = json.loads(r.stdout)["files"]
            assert names and all((out / name).stat().st_size > 0 for name in names)
        labels.append("rejected" if fail else "generated")
        return out

    demo = run()
    assert (demo / config[-1]).is_file()
    if s == "folded-booklet-pdf":
        doc = PdfReader(demo / config[-1])
        assert len(doc.pages) == 4
        assert [p.extract_text().count("Sample") for p in doc.pages] == [1, 1, 2, 2]
        assert read_csv(demo / "折页对照.csv")[1] == ["1", "正面", "补白", "1"]
    if s == "purchase-tier-calculator":
        assert read_csv(demo / config[-1])[2][1:4] == ["甲厂", "100", "20"]
    if s == "handoff-receipt-check":
        assert {r[1] for r in read_csv(demo / config[-1])[1:]} == {
            "一致",
            "缺失",
            "多出",
            "内容变动",
        }
    expected = (demo / config[-1]).read_bytes()
    run(dest=demo, fail=True)
    assert (demo / config[-1]).read_bytes() == expected
    run({"unknown": 123}, fail=True)
    extra = {}
    if s == "daily-dependency-plan":
        obj["tasks"][0]["name"] = "<span>样例</span>"
        obj["budget"] = 40
        text = (run(obj) / config[-1]).read_text()
        assert "&lt;span&gt;" in text and "已排 35 分钟" in text and "等待 B" in text
        obj["tasks"][0]["after"] = ["B"]
    if s == "purchase-tier-calculator":
        obj["quotes"][0]["pack"] = 16
        row = read_csv(run(obj) / config[-1])[1]
        assert row[1:4] == ["乙厂", "84", "4"]
        obj["quotes"][0]["tiers"][1][0] = 1
    if s == "markdown-knowledge-map":
        files = [d / f"{i}.md" for i in (1, 2, 3)]
        for f, b in zip(
            files,
            [
                "[two](2.md) [bad](https://example.com/3.md)\n![img](3.md)",
                "[one](1.md)",
                "`[two](2.md)`",
            ],
        ):
            f.write_text(b)
        obj["files"] = list(map(str, files))
        text = (run(obj) / config[-1]).read_text()
        assert (
            text.count("反向引用 1") == 2
            and text.count("反向引用 0") == 1
            and text.count("<line ") == 2
            and "example.com" not in text
        )
        obj["files"].append(str(files[0]))
    if s == "folded-booklet-pdf":
        writer = PdfWriter()
        for i in range(9):
            writer.add_blank_page(width=300, height=400)
        inputpdf = d / "pages.pdf"
        writer.write(inputpdf)
        obj["pdf"] = str(inputpdf)
        out = run(obj)
        assert len(PdfReader(out / config[-1]).pages) == 6
        assert [r[2:] for r in read_csv(out / "折页对照.csv")[1:]] == [
            ["补白", "1"],
            ["2", "补白"],
            ["补白", "3"],
            ["4", "9"],
            ["8", "5"],
            ["6", "7"],
        ]
        writer.pages[0].rotate(90)
        writer.write(inputpdf)
    if s == "installment-payment-check":
        obj["payments"][1]["amount"] = "100"
        lines = read_csv(run(obj) / config[-1])
        assert lines[1][-1] == "多收" and lines[1][-3] == "30" and lines[-1][-1] == "找不到订单"
        obj["payments"][1]["id"] = "R1"
    if s == "store-target-dashboard":
        obj["stores"][0].update({"target": "1", "sales": "0", "days": 3, "elapsed": 0})
        text = (run(obj) / config[-1]).read_text()
        assert "0.34 元" in text and "营业期已结束" in text and "已达标" in text
        obj["stores"][0]["days"] = 0
    if s == "handoff-receipt-check":
        f = d / "资料.txt"
        f.write_text("data")
        obj["files"] = [str(f)]
        init = run(obj)
        assert (init / "交付清单.json").is_file()
        obj["manifest"] = str(init / "交付清单.json")
        f.write_text("date")
        out = run(obj)
        assert read_csv(out / config[-1])[1][1] == "内容变动"
        obj["files"].append(str(f))
    if s == "meeting-calendar-export":
        obj["tasks"][0]["title"] = "复核日程" * 24
        payload = (run(obj) / config[-1]).read_bytes()
        assert (
            payload.count(b"BEGIN:VEVENT") == 1
            and b"20270108" in payload
            and b"20270109" in payload
            and all(len(l) <= 75 for l in payload.split(b"\r\n"))
        )
        obj["tasks"][0]["confirmed"] = False
        assert not (run(obj) / config[-1]).exists()
        obj["tasks"][0].update(date="2027-02-30", confirmed=True)
    if s == "citation-study-cards":
        obj["cards"][0]["quote"] = "</script><script>alert(1)</script>"
        text = (run(obj) / config[-1]).read_text()
        assert text.count("<script>") == 1 and "</script><script>" not in text
        obj["cards"].append(obj["cards"][0])
    run(obj, fail=True)
    if s == "citation-study-cards":
        subprocess.run(
            ["node", str(BASE / "check-cards.cjs"), str(demo / config[-1])], check=True, timeout=10
        )
    return dict(slug=s, count=len(labels), outcomes=labels, sha256=item["sha256"])


if __name__ == "__main__":
    for item in json.loads((BASE / "metadata.json").read_text()):
        if item["account"] != "personal":
            continue
        with tempfile.TemporaryDirectory(dir=BASE) as tmp:
            row = check_item(item, P(tmp))
            results.append(row)
            print(row["slug"], row["count"], "OK", flush=True)
    assert len(results) == 9
    print("passed", sum(r["count"] for r in results))
