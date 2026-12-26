"""Exercise the archived worksheet-to-quiz CLI using synthetic, local-only inputs."""

import json, os, re, runpy, subprocess, sys, tempfile, unittest
from pathlib import Path
from zipfile import ZipFile
from docx import Document

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SLUG = "lesson-plan-deck"
PACKAGE = ROOT / "experts" / SLUG
FONT = os.getenv(
    "PAPER_TEST_FONT", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
)
sample = runpy.run_path(str(HERE / "sample_papers.py"))


class Paper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        (package,) = PACKAGE.glob("*.zip")
        with ZipFile(package) as z:
            assert z.testzip() is None
            z.extractall(cls.root)
        cls.skill = cls.root / SLUG / "skills" / "lesson-core"
        cls.script = cls.skill / "scripts" / "paper.py"
        cls.science = cls.skill / "references" / "science.txt"
        cls.samples = cls.root / "samples"
        sample["make"](cls.samples, FONT, cls.science)
        cls.photo = cls.samples / "计算题_模拟拍照.jpg"
        cls.scan = cls.samples / "计算题_模拟扫描.pdf"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.out = self.tmp / "新练习 甲"
        self.source = self.tmp / "原题.txt"
        self.source.write_text(
            "09. 从 A、B 两个选项中选出正确答案。\nA. 一 B. 二", encoding="utf-8"
        )

    def cli(self, *args, fail=False):
        old = self.source.read_bytes()
        r = subprocess.run(
            [sys.executable, "-IB", self.script, "--source", self.source, *args],
            cwd=self.tmp,
            text=True,
            capture_output=True,
            timeout=60,
        )
        self.assertEqual(old, self.source.read_bytes())
        if fail:
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)
            return r.stderr
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def build(self, *args):
        return self.cli(*args, "--out", self.out)

    def reject(self, *args):
        err = self.cli(*args, "--out", self.out, fail=True)
        self.assertFalse(self.out.exists())
        return err

    def text(self, s):
        self.source.write_text(s, encoding="utf-8")

    def read(self, filename):
        return (self.out / (filename + ".html")).read_text(encoding="utf-8")

    def payload(self, name="课堂互动答题（含答案）"):
        return json.loads(
            re.search(r'id="quiz">(.*?)</script>', self.read(name)).group(1)
        )

    def test_pdf_deck(self):
        self.source = self.samples / "科学试卷.pdf"
        info = self.build()
        self.assertEqual(info["order"], ["7", "9", "12", "15"])
        self.assertEqual(info["pages"], [1, 1, 2, 2])
        self.assertEqual(info["ungraded"], ["15"])
        q = self.payload()["questions"]
        self.assertEqual(
            [x["answer"] for x in q], ["A", "AC", "空气中的水蒸气。", None]
        )
        self.assertTrue(q[1]["multi"])
        self.assertEqual(q[1]["choices"], ["湿衣服晾干", "水结成冰", "地上的水洼变小"])
        self.assertIn("PDF第 2 页", self.read("教师讲评"))

    def test_student_payload_contains_no_keys(self):
        self.source = self.science
        info = self.build("--student-web")
        self.assertEqual(len(info["files"]), 4)
        student = "学生自主答题（无答案）"
        data = self.payload(student)
        self.assertTrue(data["student"])
        for q in data["questions"]:
            self.assertLessEqual(set(q), {"prompt", "label", "choices", "multi"})
        for name in ("学生练习卷", student):
            self.assertNotRegex(
                self.read(name), r"空气中的水蒸气|液态水变为|冰吸热后|材料第|电子题第"
            )
        self.assertNotIn("<script", self.read("学生练习卷"))

    def test_word(self):
        self.source = self.samples / "语文试卷.docx"
        b = self.build()
        self.assertEqual(b["order"], ["3", "5", "8"])
        self.assertEqual(b["pages"], [2, 6, 9])
        self.assertIn("答案见Word第 4 段", self.read("教师讲评"))
        self.assertNotIn("池塘", self.read("学生练习卷"))

    def test_pptx_original(self):
        self.source = self.samples / "语文随堂题.pptx"
        self.assertEqual(self.build()["pages"], [1, 2, 3])
        self.assertEqual(
            self.payload()["questions"][2]["prompt"], sample["WORD"][-1][2:]
        )

    def test_online_excerpt_and_end_keys(self):
        self.source = self.samples / "在线文档摘录_从第21段开始.txt"
        b = self.build("--online", "--start", "21")
        self.assertEqual(b["pages"], [22, 24])
        self.assertIn(
            "在线文档第 22 段 · 答案见在线文档第 27 段", self.read("教师讲评")
        )
        self.assertEqual([q["answer"] for q in self.payload()["questions"]], ["A", "C"])

    def test_no_key_at_all(self):
        self.source = self.samples / "粘贴电子题_不含答案.txt"
        self.assertEqual(self.build()["ungraded"], ["11", "13"])
        q = self.payload("课堂互动答题（未附答案）")["questions"]
        self.assertEqual([x["answer"] for x in q], [None, None])

    def test_given_key_file(self):
        self.source = self.samples / "粘贴电子题_不含答案.txt"
        keys = self.tmp / "答案.txt"
        keys.write_text("13. C\n11. A", encoding="utf-8")
        self.assertEqual(self.build("--keys", keys)["ungraded"], [])
        self.assertEqual([q["answer"] for q in self.payload()["questions"]], ["A", "C"])

    def test_no_personal_detail(self):
        self.text(
            "姓名：赵小云 学号：0713\n班级：六年级乙班\n08. 雨水是液体吗？\nA. 是 B. 否\n答案：A"
        )
        self.assertNotIn("赵小云", json.dumps(self.cli(), ensure_ascii=False))
        self.assertEqual(self.build("--student-web")["order"], ["08"])
        for f in self.out.iterdir():
            self.assertNotRegex(
                f.read_text(encoding="utf-8"), r"赵小云|0713|六年级乙班"
            )

    def test_docx_hidden_text_and_headers(self):
        self.source = self.tmp / "试卷.docx"
        doc = Document()
        doc.sections[0].header.paragraphs[0].text = "机密页眉"
        para = doc.add_paragraph("8. 雨水是液体吗？")
        para.add_run("不公开内容").font.hidden = True
        doc.add_paragraph("答案：是")
        doc.save(self.source)
        self.build()
        for f in self.out.iterdir():
            self.assertNotRegex(f.read_text(encoding="utf-8"), r"机密页眉|不公开内容")

    def test_unlabeled_paste(self):
        self.text("冰融化后变成了什么？\nA. 水 B. 冰\n答案：A")
        self.assertEqual(self.build()["order"], ["1"])

    def test_author_new_question_from_fact(self):
        self.text("水在常温下为液态。")
        q = self.tmp / "新题.json"
        q.write_text(
            json.dumps(
                dict(
                    title="基础知识",
                    questions=[
                        dict(
                            page=1,
                            quote="水在常温下为液态",
                            prompt="水在常温下是什么状态？",
                            answer="液态",
                            explain="观察水的流动性。",
                        )
                    ],
                )
            ),
            encoding="utf-8",
        )
        self.build("--quiz", q)
        self.assertIn("拟题", self.read("教师讲评"))

    def reviewed(self, source, ocr=False):
        self.source = source
        review = self.tmp / "复核稿.json"
        result = self.cli("--draft", review, *(["--ocr"] if ocr else []))
        self.assertEqual(len(result["review"]), 1)
        draft = json.loads(review.read_bytes())
        if ocr:
            lines = " ".join(draft["parts"][0]["lines"])
            self.assertRegex(lines, r"31\s*[.．]")
            self.assertIn("27", lines)
        self.reject("--review", review)
        # In this synthetic fixture, the direct rendering source serves as the
        # checked transcript. This is not a claim of perfect OCR.
        draft["checked"] = True
        draft["parts"][0]["lines"] = sample["PHOTO"]
        review.write_text(json.dumps(draft), encoding="utf-8")
        self.assertEqual(self.build("--review", review)["ungraded"], ["32"])
        self.assertEqual(
            [q["answer"] for q in self.payload()["questions"]], ["B", None, "C"]
        )
        self.assertIn("6 × 8", self.read("学生练习卷"))
        self.assertIn("核对稿", self.read("教师讲评"))

    def test_photo_review(self):
        self.reviewed(self.photo)

    def test_scanned_pdf_review(self):
        self.reviewed(self.scan)

    @unittest.skipUnless(
        os.getenv("TEST_PAPER_OCR") == "1",
        "set TEST_PAPER_OCR=1 with chi_sim and eng installed",
    )
    def test_photo_ocr(self):
        self.reviewed(self.photo, True)

    @unittest.skipUnless(
        os.getenv("TEST_PAPER_OCR") == "1",
        "set TEST_PAPER_OCR=1 with chi_sim and eng installed",
    )
    def test_scan_ocr(self):
        self.reviewed(self.scan, True)

    def test_source_mismatch(self):
        self.source = self.photo
        data = self.cli()
        data.update(checked=True)
        self.source = self.scan
        f = self.tmp / "复核.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("原件", self.reject("--review", f))

    def test_no_raw_photo(self):
        self.source = self.photo
        self.assertIn("--review", self.reject())

    def test_image_question(self):
        self.text("1. 如图所示，求三角形的面积。")
        self.assertIn("--review", self.reject())

    def test_conflict(self):
        self.text("1. 结果？ A. 一 B. 二\n答案：A\n答案：B")
        self.assertIn("重复答案", self.reject())

    def test_unknown_number(self):
        self.text("1. 结果？ A. 一 B. 二\n参考答案\n9. A")
        self.reject()

    def test_duplicate_numbers(self):
        self.text("1. 结果？ A. 一 B. 二\n1. 另一题？")
        self.reject()

    def test_invalid_choices(self):
        self.text("1. 结果？ A. 一 C. 二")
        self.reject()

    def test_invalid_key(self):
        self.text("1. 结果？ A. 一 B. 二\n答案：C")
        self.reject()

    def test_embedded_key(self):
        self.text("1. 结果？（B） A. 一 B. 二")
        self.reject()

    def test_literal_html(self):
        self.text("7. </script><img src=x>怎么显示？\n答案：文本")
        self.build("--student-web")
        for f in self.out.iterdir():
            self.assertNotIn("<img", f.read_text(encoding="utf-8"))

    def test_url_file_not_fetched(self):
        self.text("https://example.invalid/private?token=123")
        self.reject("--online")

    def test_explicit_mark(self):
        self.text("12. 选择正确答案。 A. 红色 B. 蓝色（正确）")
        self.reject()

    def test_short_form_correct(self):
        self.text("12. 选择正确答案。 A. 红色 B. 蓝色\n正确答案：B")
        self.build()
        self.assertEqual(self.payload()["questions"][0]["answer"], "B")

    def test_single_vs_multiple(self):
        self.text("5. 单选。请选择颜色。 A. 红 B. 蓝\n答案：AB")
        self.reject()

    def test_hidden_draft_stale(self):
        self.text("5. 含有数学符号 √4 的式子等于几？")
        data = self.cli()
        self.assertTrue(data["parts"][0]["review"])
        data["checked"] = True
        data["parts"][0]["source"] = "电子题第 5 段"
        other = self.tmp / "来自其他段落.json"
        other.write_text(json.dumps(data), encoding="utf-8")
        self.reject("--review", other)

    def test_ocr_unreadable(self):
        self.source = self.photo
        proof = self.cli()
        proof["checked"] = True
        proof["parts"][0]["lines"] = ["2. 数字是多少？[模糊]"]
        f = self.tmp / "无法核对.json"
        f.write_text(json.dumps(proof), encoding="utf-8")
        self.reject("--review", f)

    def test_decimal_answer_not_reassigned(self):
        self.text(
            "1. 判断题：水是液体。\n2. 选择？ A. 冰 B. 水\n3. 半桶0.75千克，整桶多少？\n答案：\n1. 未提供\n2. B\n3. 1.5 千克"
        )
        self.assertEqual(self.build()["ungraded"], ["1"])
        self.assertEqual(
            [q["answer"] for q in self.payload()["questions"]], [None, "B", "1.5 千克"]
        )

    def test_binary_marks(self):
        self.text(
            "3. 判断题：太阳从东方升起。\n4. 判断题：水是固体。\n答案：\n3. √\n4. ×"
        )
        self.build()
        self.assertEqual([q["answer"] for q in self.payload()["questions"]], ["A", "B"])

    def test_binary_given_order(self):
        self.text("3. 判断题：冰是固体。\nA. 错误 B. 正确\n答案：√")
        self.build()
        q = self.payload()["questions"][0]
        self.assertEqual(q["answer"], "B")
        self.assertEqual(q["choices"], ["错误", "正确"])

    def test_binary_symbols_kept(self):
        self.text("3. 判断题：冰是固体。\nA. √ B. ×\n答案：A")
        self.build()
        self.assertEqual(self.payload()["questions"][0]["choices"], ["√", "×"])

    def test_full_width_number(self):
        self.text("０３．冰是液态水吗？ A. 是 B. 否\n参考答案\n03. B")
        self.assertEqual(self.build()["order"], ["０３"])
        self.assertEqual(self.payload()["questions"][0]["answer"], "B")

    def test_decimal_embedded_in_long_answer(self):
        self.text("1. 计算？\n2. 计算？\n参考答案\n1. 1.5 千克\n2. 2.5 千克")
        self.build()
        self.assertEqual(
            [q["answer"] for q in self.payload()["questions"]], ["1.5 千克", "2.5 千克"]
        )

    def test_manual_answer_not_published(self):
        self.text("3. 简答：举例。\n答：衣服晒干。")
        self.reject("--student-web")

    def test_option_annotation_not_published(self):
        self.text("3. 什么是固体？\nA. 水 B. 冰 C. 蒸气（本题选B）")
        self.reject("--student-web")

    def test_personal_answer_is_not_a_key(self):
        self.text("3. 什么是固体？\nA. 水 B. 冰\n我的答案：A")
        self.reject("--student-web")

    def test_no_clobber(self):
        self.source = self.science
        self.build()
        before = {f.name: f.read_bytes() for f in self.out.iterdir()}
        self.cli("--out", self.out, fail=True)
        self.assertEqual(before, {f.name: f.read_bytes() for f in self.out.iterdir()})


if __name__ == "__main__":
    unittest.main()
