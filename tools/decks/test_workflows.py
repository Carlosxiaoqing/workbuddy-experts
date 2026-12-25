"""Run the shipped scripts with -IB in empty temporary directories."""

import io, json, os, re, runpy, subprocess, sys, tempfile, unittest
from pathlib import Path
from zipfile import ZipFile
from pptx import Presentation
from pptx.util import Inches
from openpyxl import Workbook, load_workbook
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def visible(slide):
    return "\n".join(s.text for s in slide.shapes if s.has_text_frame)


def notes(deck):
    return [s.notes_slide.notes_text_frame.text for s in deck.slides]


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.out = self.tmp / "可编辑 结果.pptx"
        override = os.getenv("DECK_CANDIDATES")
        package = (
            Path(override) / (self.slug + ".zip")
            if override
            else next((ROOT / self.kind / self.slug).glob("*.zip"))
        )
        with ZipFile(package) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            self.assertTrue(
                all(
                    x.startswith(self.slug + "/") and ".." not in x
                    for x in z.namelist()
                )
            )
            z.extractall(self.tmp)
        self.root = self.tmp / self.slug
        self.script = next(self.root.rglob(self.stem + ".py"))
        self.assertEqual(
            self.script.read_bytes(),
            (HERE / "common.py").read_bytes()
            + b"\n"
            + (HERE / self.script.name).read_bytes(),
        )
        self.refs = self.script.parents[1] / "references"

    def invoke(self, *args, fail=False):
        p = subprocess.run(
            [sys.executable, "-IB", self.script, *args, "--out", self.out],
            cwd=self.tmp,
            text=True,
            capture_output=True,
            timeout=20,
        )
        if fail:
            self.assertNotEqual(p.returncode, 0)
            self.assertNotIn("Traceback", p.stderr)
            self.assertFalse(self.out.exists())
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        self.deck = Presentation(str(self.out))
        return json.loads(p.stdout)

    def metadata(self):
        f = next(self.root.rglob("SKILL.md"))
        fm = yaml.safe_load(f.read_text().split("---\n")[1])
        if self.kind == "experts":
            m = json.loads((self.root / ".codebuddy-plugin/plugin.json").read_bytes())
            a = yaml.safe_load(
                (self.root / m["agents"][0]).read_text().split("---\n")[1]
            )
            self.assertEqual(a["skills"], [fm["name"]])
            for k in ["name", "displayName", "profession"]:
                self.assertEqual(a[k], m[k])
            self.assertEqual(m["quickPrompts"][0], m["defaultInitPrompt"])
            self.assertEqual(len(m["quickPrompts"]), 3)
        else:
            m = json.loads((self.root / "release.json").read_bytes())
            self.assertEqual(len(fm["examples_zh"]), 3)
        self.assertEqual(m["version"], fm["version"])
        self.assertEqual(m["name"], self.slug)
        self.assertEqual(fm["display_name"], m["displayName"]["zh"])

    def reject(self, *args):
        self.invoke(*args, fail=True)


class Teaching(Workflow):
    kind, slug, stem = "experts", "lesson-plan-deck", "lesson"
    test_metadata = Workflow.metadata

    def test_demo(self):
        self.assertEqual(self.invoke("--demo"), dict(slides=9, exercises=2, minutes=40))
        plan = json.loads((self.refs / "lesson.json").read_bytes())
        self.assertEqual(len(self.deck.slides), 9)
        self.assertTrue(all(notes(self.deck)))
        self.assertEqual(
            sum(
                int(v)
                for v in re.findall("建议 (\\d+) 分钟", " ".join(notes(self.deck)))
            ),
            40,
        )
        for n, ex in zip([4, 6], plan["exercises"]):
            self.assertNotIn(ex["answer"], visible(self.deck.slides[n]))
            self.assertIn(ex["answer"], visible(self.deck.slides[n + 1]))
            self.assertIn(ex["answer"], notes(self.deck)[n])
        self.assertIn("2 / 4", visible(self.deck.slides[3]))

    def custom(self, fail=True, **kw):
        plan = json.loads((self.refs / "lesson.json").read_bytes())
        plan.update(kw)
        f = self.tmp / "输入.json"
        f.write_text(json.dumps(plan))
        return self.invoke("--plan", f, fail=fail)

    def test_language(self):
        r = self.custom(
            False,
            title="春天的比喻",
            grade="三年级语文",
            opening="春天像什么？",
            goal="学会打比方",
            steps=[
                dict(
                    title="观察",
                    idea="找到相似处",
                    example="春雨如丝",
                    note="请学生说说形状",
                )
            ],
            exercises=[dict(question="春雨像什么？", answer="丝线", note="说明理由")],
            exit="给春风写一个比喻。",
        )
        self.assertEqual(r["slides"], 6)
        self.assertIn("春雨如丝", visible(self.deck.slides[2]))

    def test_invalid_bar(self):
        self.custom(
            steps=[dict(title="甲", idea="乙", note="丙", example="丁", bars=[[5, 4]])]
        )

    def test_invalid_duration(self):
        self.custom(minutes=5)

    def test_long_title(self):
        self.custom(title="标题" * 15)

    def test_no_answer(self):
        self.custom(exercises=[dict(question="?", note="test")])

    def test_overwrite(self):
        self.invoke("--demo")
        data = self.out.read_bytes()
        p = subprocess.run(
            [sys.executable, "-IB", self.script, "--demo", "--out", self.out],
            capture_output=True,
        )
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(data, self.out.read_bytes())


class Sales(Workflow):
    kind, slug, stem = "experts", "decision-brief-deck", "operations"
    test_metadata = Workflow.metadata

    def test_demo(self):
        self.assertEqual(
            self.invoke("--demo"),
            dict(
                slides=4,
                stores=4,
                sales="448,000.00",
                orders=5600,
                average="80.00",
                change="+12.0%",
            ),
        )
        self.assertEqual(len(self.deck.slides), 4)
        chart = next(s.chart for s in self.deck.slides[1].shapes if s.has_chart)
        self.assertEqual([sum(x.values) for x in chart.series], [400000, 448000])
        with ZipFile(self.out) as z:
            wb = load_workbook(
                io.BytesIO(z.read(next(k for k in z.namelist() if k.endswith(".xlsx"))))
            )
            self.assertIn(("南站店", 92500, 80000), list(wb.active.values))
        self.assertIn("南站店   4 → 7", notes(self.deck)[1])
        self.assertIn("南站店 销售额减少 12,500.00", visible(self.deck.slides[3]))

    def excel(self, mode=""):
        w = Workbook()
        ws = w.active
        ws.title = "门店"
        ws.append(["门店", "期间", "收入", "订单量"])
        ws.append(["甲", "A", 0, 0])
        ws.append(["甲", "B", 10.99, 3])
        w.create_sheet("说明")
        if mode == "formula":
            ws["C3"] = "=42"
        if mode == "hide":
            ws.row_dimensions[2].hidden = True
        f = self.tmp / "月报.xlsx"
        w.save(f)
        original = f.read_bytes()
        r = self.invoke(
            "--input",
            f,
            "--before",
            "A",
            "--after",
            "B",
            "--sales",
            "收入",
            *([] if mode == "sheet" else ["--sheet", "门店"]),
            fail=bool(mode)
        )
        self.assertEqual(original, f.read_bytes())
        return r

    def test_xlsx_and_zero(self):
        r = self.excel()
        self.assertEqual((r["average"], r["change"]), ("3.66", "基期不可比"))

    def test_formula(self):
        self.excel("formula")

    def test_hidden(self):
        self.excel("hide")

    def test_multisheet(self):
        self.excel("sheet")

    def bad_csv(self, lines):
        f = self.tmp / "s.csv"
        f.write_text("门店,期间,销售额,订单量\n甲,A,2,1\n" + lines)
        self.reject("--input", f, "--before", "A", "--after", "B")

    def test_duplicate(self):
        self.bad_csv("甲,A,3,1\n甲,B,4,1")

    def test_missing(self):
        self.bad_csv("乙,B,4,1")

    def test_total(self):
        self.bad_csv("甲,B,2,1\n合计,A,2,1\n合计,B,2,1")

    def test_invalid_orders(self):
        self.bad_csv("甲,B,4,0")

    def test_injection(self):
        self.bad_csv("甲,B,=4,3")


class Restyle(Workflow):
    kind, slug, stem = "skills", "pptx-text-restyle", "restyle"
    test_metadata = Workflow.metadata

    def setUp(self):
        super().setUp()
        self.f = self.tmp / "原稿.pptx"
        self.f.write_bytes(runpy.run_path(str(self.script))["demo"]())

    def test_preservation(self):
        orig = self.f.read_bytes()
        r = self.invoke("--input", self.f, "--pages", "2", "--theme", "linen")
        self.assertEqual(r, dict(changed=[2], skipped=[], edits=0))
        self.assertEqual(orig, self.f.read_bytes())
        before = Presentation(str(self.f))
        self.assertEqual(notes(before), notes(self.deck))
        self.assertEqual(
            [visible(s).strip() for s in before.slides],
            [visible(s).strip() for s in self.deck.slides],
        )
        with ZipFile(self.f) as a, ZipFile(self.out) as b:
            self.assertEqual(a.namelist(), b.namelist())
            self.assertEqual(
                [k for k in a.namelist() if a.read(k) != b.read(k)],
                ["ppt/slides/slide2.xml"],
            )

    def test_demo(self):
        self.assertEqual(self.invoke("--demo")["changed"], [1, 2])

    def test_placeholder(self):
        d = Presentation()
        s = d.slides.add_slide(d.slide_layouts[1])
        s.shapes.title.text = "本期目标"
        s.placeholders[1].text = "核对新增会员\n记录首周复购"
        d.save(self.f)
        self.assertEqual(self.invoke("--input", self.f)["changed"], [1])
        self.assertIn("记录首周复购", visible(self.deck.slides[0]))

    def edit(self, old="秋季会员活动复盘", fail=False):
        e = self.tmp / "改稿.json"
        e.write_text(json.dumps([dict(page=1, old=old, new="秋季会员活动回顾")]))
        return self.invoke("--input", self.f, "--edits", e, fail=fail)

    def test_edits(self):
        self.assertEqual(self.edit()["edits"], 1)
        self.assertIn("秋季会员活动回顾", visible(self.deck.slides[0]))
        self.assertIn("320 人", visible(self.deck.slides[1]))

    def test_no_partial_match(self):
        self.edit("秋季", True)

    def test_page_bounds(self):
        self.reject("--input", self.f, "--pages", "3")

    def complex(self, kind):
        d = Presentation(str(self.f))
        s = d.slides[0]
        if kind == "table":
            s.shapes.add_table(1, 1, 0, 0, Inches(3), Inches(1))
        if kind == "long":
            s.shapes[0].text = "数据" * 90
        if kind == "link":
            s.shapes[0].text_frame.paragraphs[0].runs[
                0
            ].hyperlink.address = "https://example.org/"
        if kind == "hidden":
            s._element.set("show", "0")
        d.save(self.f)
        self.assertEqual(self.invoke("--input", self.f)["skipped"], [1])
        with ZipFile(self.f) as a, ZipFile(self.out) as b:
            self.assertEqual(
                a.read("ppt/slides/slide1.xml"), b.read("ppt/slides/slide1.xml")
            )
        self.out.unlink()
        self.edit(fail=True)

    def test_table(self):
        self.complex("table")

    def test_link(self):
        self.complex("link")

    def test_dense(self):
        self.complex("long")

    def test_hidden(self):
        self.complex("hidden")


if __name__ == "__main__":
    unittest.main()
