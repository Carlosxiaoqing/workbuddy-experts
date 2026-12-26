"""Offline tests against the actual shipped script. Only run trusted repository ZIPs."""

import html
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from pptx import Presentation
from pptx.util import Inches

SLUG = "lesson-plan-deck"
FOLDER = Path(__file__).resolve().parents[3] / "experts" / SLUG


class Practice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.base = Path(tmp.name)
        (package,) = FOLDER.glob("*.zip")
        with ZipFile(package) as z:
            assert z.testzip() is None
            z.extractall(cls.base)
        cls.skill = cls.base / SLUG / "skills" / "lesson-core"
        cls.script = cls.skill / "scripts" / "practice.py"
        cls.deck = cls.base / "数学示例.pptx"
        subprocess.run(
            [
                sys.executable,
                "-IB",
                cls.script.with_name("lesson.py"),
                "--demo",
                "--out",
                cls.deck,
            ],
            cwd=cls.base,
            timeout=20,
            capture_output=True,
            check=True,
        )

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=self.base)
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.out = self.tmp / "全班 练习"
        self.quiz = json.loads((self.skill / "references/quiz.json").read_bytes())
        self.first = self.quiz["questions"][0]
        self.source = self.deck

    def call(self, *args, fail=False):
        orig = self.source.read_bytes()
        r = subprocess.run(
            [sys.executable, "-IB", self.script, "--deck", self.source, *args],
            cwd=self.tmp,
            timeout=20,
            capture_output=True,
            text=True,
        )
        self.assertEqual(orig, self.source.read_bytes())
        if fail:
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)
            return r.stderr
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def render(self, fail=False):
        f = self.tmp / "题单.json"
        f.write_text(json.dumps(self.quiz, ensure_ascii=False), encoding="utf-8")
        return self.call("--quiz", f, "--out", self.out, fail=fail)

    def reject(self, **fields):
        self.first.update(fields)
        self.render(fail=True)
        self.assertFalse(self.out.exists())

    def read(self, name):
        return (self.out / (name + ".html")).read_text(encoding="utf-8")

    def custom(self):
        deck = Presentation()
        s = deck.slides.add_slide(deck.slide_layouts[6])
        s._element.set("show", "0")
        s.shapes.add_textbox(0, 0, Inches(1), Inches(1)).text = "隐藏页答案"
        s = deck.slides.add_slide(deck.slide_layouts[6])
        s.notes_slide.notes_text_frame.text = "讲者私密备注"
        s.shapes.add_table(1, 1, 0, 0, Inches(4), Inches(1)).table.cell(
            0, 0
        ).text = "语文课的比喻示例"
        group = s.shapes.add_group_shape()
        group.shapes.add_textbox(0, Inches(1), Inches(4), Inches(1)).text = (
            "春雨如丝，轻轻飘落。"
        )
        hidden = s.shapes.add_textbox(0, 0, Inches(1), Inches(1))
        hidden.text = "隐藏元素"
        hidden._element.xpath("./*/p:cNvPr")[0].set("hidden", "1")
        s.shapes.add_textbox(Inches(-3), 0, Inches(1), Inches(1)).text = "画布外内容"
        empty = deck.slides.add_slide(deck.slide_layouts[6])
        empty.shapes.add_picture(
            str(self.skill.parents[1] / "avatars" / "expert.png"), 0, 0, Inches(2)
        )
        self.source = self.tmp / "新的 语文课件.pptx"
        deck.save(self.source)

    def test_demo_file_separation(self):
        result = self.render()
        self.assertEqual((result["questions"], result["pages"]), (4, [3, 4, 8, 6]))
        self.assertEqual({f.name for f in self.out.iterdir()}, set(result["files"]))
        student = self.read("学生练习卷")
        teacher = self.read("教师讲评")
        screen = self.read("课堂互动答题（含答案）")
        data = json.loads(re.search(r'id="quiz">(.*?)</script>', screen).group(1))
        self.assertEqual(data, self.quiz)
        self.assertNotRegex(student, r"<script|<aside|参考答案|讲评|原课件|<!--")
        for q in data["questions"]:
            for name in ("explain", "quote"):
                self.assertNotIn(q[name], student)
                self.assertIn(q[name], teacher)
            self.assertIn(q["prompt"], student)
            self.assertIn(q["prompt"], teacher)
            self.assertIn(f"课件第 {q['page']} 页", teacher)
            self.assertIn(q["answer"], teacher)
        self.assertNotIn(data["questions"][-1]["answer"], student)

    def test_hidden_and_picture_pages(self):
        self.custom()
        slides = self.call()["slides"]
        self.assertEqual([s["page"] for s in slides], [1, 2, 3])
        self.assertEqual(
            [s["lines"] for s in slides],
            [[], ["语文课的比喻示例", "春雨如丝，轻轻飘落。"], []],
        )
        self.assertTrue(slides[0]["warnings"])
        self.assertTrue(slides[2]["warnings"])

    def test_language_from_group(self):
        self.custom()
        self.quiz = dict(
            title="语文随堂练习",
            questions=[
                dict(
                    page=2,
                    quote="春雨如丝",
                    prompt="春雨像什么？",
                    answer="丝线",
                    explain="细密的雨丝像一缕缕丝线。",
                )
            ],
        )
        self.render()
        self.assertIn("丝线", self.read("教师讲评"))
        self.assertNotIn("丝线", self.read("学生练习卷"))

    def test_hidden_source(self):
        self.custom()
        self.reject(quote="隐藏页答案", page=1)

    def test_incorrect_page(self):
        self.reject(page=4)

    def test_missing_quote(self):
        self.reject(quote="并不存在的原文")

    def test_malformed_page(self):
        self.reject(page=True)

    def test_missing_answer(self):
        self.first.pop("answer")
        self.reject()

    def test_invalid_answer(self):
        self.reject(answer="E")

    def test_repeated_option(self):
        self.reject(choices=["相同", "相 同"])

    def test_repeat_question(self):
        self.quiz["questions"].append(self.first)
        self.reject()

    def test_clue_in_public_fields(self):
        self.reject(prompt="参考答案：B")

    def test_markup_as_literal(self):
        payload = "</script><img src=x onerror=alert(1)>"
        self.first["prompt"] = payload
        self.render()
        for f in self.out.iterdir():
            self.assertNotIn("<img", f.read_text(encoding="utf-8"))
        self.assertIn(html.escape(payload), self.read("学生练习卷"))
        self.assertIn(r"\u003c/script>", self.read("课堂互动答题（含答案）"))

    def test_no_overwrite(self):
        self.out.mkdir()
        old = self.out / "学生练习卷.html"
        old.write_bytes(b"prior copy")
        self.render(fail=True)
        self.assertEqual([old], list(self.out.iterdir()))
        self.assertEqual(old.read_bytes(), b"prior copy")


if __name__ == "__main__":
    unittest.main()
