"""Offline checks against the actual distributable, not a source checkout."""

import json
import re
import runpy
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

try:
    import pypdf
    from docx import Document
    from docx.oxml import OxmlElement
except ImportError as exc:
    raise SystemExit(
        "缺少依赖 "
        + str(exc.name)
        + "，请按 src/skills/evidence-core/references/requirements.txt 准备隔离环境。"
    ) from None

if tuple(int(s) for s in pypdf.__version__.split(".")[:3]) < (7, 4, 2):
    raise SystemExit("本地验收须使用 pypdf 7.4.2 或更新兼容版本。")

builder = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("build.py"))))


def dump(dst, value):
    dst.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return dst


class ShippedExpert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        home = tempfile.TemporaryDirectory()
        cls.addClassCleanup(home.cleanup)
        cls.tmp = Path(home.name)
        cls.folder = cls.tmp / "evidence-report"
        cls.skill = cls.folder / "skills/evidence-core"
        cls.script = cls.skill / "scripts/report.py"
        cls.ref = cls.skill / "references"
        rebuilt = cls.tmp / "rebuilt.zip"
        builder.build(rebuilt)
        with ZipFile(builder.PACKAGE) as package, ZipFile(rebuilt) as expected:
            if package.namelist() != expected.namelist() or any(
                package.read(n) != expected.read(n) for n in expected.namelist()
            ):
                raise AssertionError("资产或代码与实际发行包不一致")
            package.extractall(cls.tmp)
        cls.app = SimpleNamespace(**runpy.run_path(str(cls.script)))
        cls.src = [cls.ref / s for s in cls.app.SOURCES]
        cls.idx = cls.app.collect(cls.src)
        cls.demo = cls.tmp / "演示"
        cls.log = json.loads(cls.cli("demo", "--out", cls.demo).stdout)

    @classmethod
    def cli(cls, *args, success=True):
        proc = subprocess.run(
            [sys.executable, "-IB", cls.script, *args],
            cwd=cls.tmp,
            capture_output=True,
            text=True,
            timeout=25,
        )
        if (proc.returncode == 0) != success or "Traceback" in proc.stderr:
            raise AssertionError(proc)
        return proc

    def setUp(self):
        self.work = self.tmp / self._testMethodName
        self.work.mkdir()
        self.plan = self.app.decode((self.ref / "plan.json").read_bytes())
        self.rows = self.plan["comparisons"][0]["values"]

    def rejected(self, reason):
        with self.assertRaisesRegex(self.app.Invalid, reason):
            self.app.audit(self.plan, self.idx)

    def test_metadata(self):
        info = self.app.decode((self.folder / ".codebuddy-plugin/plugin.json").read_bytes())
        self.assertEqual(info["name"], "evidence-report")
        self.assertEqual(info["version"], "1.0.0")
        self.assertEqual(info["displayName"], info["profession"])
        self.assertEqual(info["displayName"]["zh"], "多文档汇总与调研报告生成")
        self.assertTrue(40 <= len(info["displayDescription"]["zh"]) <= 50)
        self.assertEqual(len(info["tags"]), 3)
        self.assertEqual(len(info["quickPrompts"]), 3)
        self.assertTrue({"来源核对", "报告生成", "多份PDF汇总", "文档对比"} <= set(info["keywords"]))
        self.assertTrue((self.folder / info["avatar"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(self.log["comparisons"], ["数值冲突，待核原表", "口径差异，分开列示"])
        self.assertEqual(self.log["citations"], 6)
        self.assertFalse(self.log["unused"])

    def test_actual_sources(self):
        ids = self.idx["units"]
        self.assertEqual(ids["S1.1"]["loc"], "第 1 页")
        self.assertEqual(ids["S2.4"]["loc"], "正文第 4 段")
        self.assertEqual(ids["S3.3"]["loc"], "第 5 行")
        self.assertIn("428人次", ids["S1.1"]["text"])
        self.assertIn("412人次", ids["S2.4"]["text"])

    def test_html_anchors_and_quotes(self):
        page = (self.demo / "原文核对.html").read_text()
        self.assertNotIn("<script", page)
        self.assertNotIn(str(self.tmp), page)
        self.assertEqual(
            set(re.findall(r'id="([^"]+)"', page)), set(re.findall(r'href="#([^"]+)"', page))
        )
        for i, quote in enumerate(self.plan["evidence"], 1):
            self.assertIn(f'<article id="E{i}">', page)
            self.assertIn(f'<blockquote>{quote["quote"]}</blockquote>', page)

    def test_docx_bookmarks_and_quotes(self):
        report = Document(self.demo / "调研报告.docx")
        xml = report.element
        keys = [f"SourceE{i}" for i in range(1, 7)]
        self.assertEqual(xml.xpath(".//w:bookmarkStart/@w:name"), keys)
        destinations = xml.xpath(".//w:hyperlink/@w:anchor")
        self.assertEqual(set(destinations), set(keys))
        self.assertEqual(len(destinations), 10)
        self.assertNotIn(str(self.tmp), xml.xml)
        for quote in self.plan["evidence"]:
            self.assertIn(quote["quote"], xml.xml)
        self.assertEqual(len(report.tables[0].rows), 5)
        self.assertEqual(report.tables[0].cell(1, 2).text, "428人次")
        self.assertEqual(report.tables[0].cell(4, 4).text, "口径差异，分开列示")

    def test_html_only(self):
        d = self.work / "review"
        self.cli("write", "--out", d, "--plan", self.ref / "plan.json", "--html-only", "--", *self.src)
        self.assertEqual(list(d.iterdir()), [d / "原文核对.html"])
        self.assertEqual((d / "原文核对.html").read_bytes(), (self.demo / "原文核对.html").read_bytes())

    def test_fresh_mixed_sources(self):
        web = dump(
            self.work / "公告.web.json",
            {
                "title": "馆方公告（合成）",
                "url": "https://example.org/news",
                "paragraphs": ["西区10月线上预约共1,502人次。", "<script>alert(1)</script>"],
            },
        )
        note = self.work / "补充摘记.md"
        note.write_text("# 模拟会议\n\n西区10月线上预约共1,502人次，内部核对中。")
        other = self.work / "无关.txt"
        other.write_text("本周已安排检修。")
        sources = [web, note, other]
        key = self.work / "索引.json"
        self.cli("index", "--out", key, "--", *sources)
        parsed = self.app.decode(key.read_bytes())
        self.assertFalse(stat.S_IMODE(key.stat().st_mode) & 0o077)
        self.assertEqual(parsed["units"]["S1.2"]["loc"], "摘录第 2 段")
        self.assertEqual(parsed["units"]["S2.2"]["loc"], "第 3 行")
        self.assertNotIn(str(self.work), key.read_text())
        plan = {
            "title": "预约记录复核",
            "sources": {k: v["sha256"] for k, v in parsed["documents"].items()},
            "evidence": [
                {"at": k, "quote": parsed["units"][k]["text"]} for k in ("S1.1", "S2.2", "S1.2")
            ],
            "findings": [
                {"text": "记录均为1,502人次，尚在核对。", "refs": ["E1", "E2"]},
                {"text": "公告末尾夹有标签，建议检查原稿。", "refs": ["E3"]},
            ],
            "comparisons": [
                {
                    "metric": "线上预约",
                    "values": [
                        dict(ref=f"E{i}", period="10月", scope="西区", number="1,502", unit="人次")
                        for i in (1, 2)
                    ],
                }
            ],
        }
        txt = dump(self.work / "提要.json", plan)
        d = self.work / "交付"
        result = json.loads(self.cli("write", "--plan", txt, "--out", d, "--", *sources).stdout)
        self.assertEqual(result["unused"], ["无关.txt"])
        self.assertEqual(result["comparisons"], ["数字相同，仍须核实来源"])
        page = (d / "原文核对.html").read_text()
        self.assertNotIn("<script", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn('rel="noopener noreferrer" href="https://example.org/news"', page)
        self.assertIn("无关.txt", page)
        report = Document(d / "调研报告.docx")
        self.assertEqual(
            [v.target_ref for v in report.part.rels.values() if v.is_external],
            ["https://example.org/news"],
        )
        self.assertIn("摘录第 2 段", report.element.xml)

    def test_bad_web_links(self):
        for url in (
            "file:///tmp/a",
            "javascript:alert(1)",
            "https://localhost/page",
            "https://192.168.0.1/file",
            "https://user:pass@example.org/read",
            "https://site.example.org:8443/page",
            "https://docs.local/read",
            "https://x.example.org/t?k=secret",
            "https://a.org/read#copy",
            "http://example.org/news",
        ):
            with self.subTest(url=url), self.assertRaisesRegex(self.app.Invalid, "HTTPS"):
                p = dump(
                    self.work / "网页.web.json", dict(title="公告", url=url, paragraphs=["公告文字"])
                )
                self.app.collect([p])

    def test_duplicate_web_page(self):
        files = [
            dump(
                self.work / f"摘录{i}.web.json",
                dict(title="同一页", url="https://example.org/article", paragraphs=[f"段落{i}"]),
            )
            for i in (1, 2)
        ]
        with self.assertRaisesRegex(self.app.Invalid, "同一网页"):
            self.app.collect(files)

    def test_hidden_word_run(self):
        path = self.work / "有隐藏文字.docx"
        doc = Document()
        p = doc.add_paragraph("可见的内容")
        p.add_run("隐藏段落").font.hidden = True
        doc.save(path)
        with self.assertRaisesRegex(self.app.Invalid, "隐藏"):
            self.app.collect([path])

    def test_unverified_title(self):
        self.plan["title"] = "五一读者增长99%"
        self.rejected("数字或单位")

    def test_numerical_spaces(self):
        self.app.no_extra_numbers("数量5.6万元。", ["明细共5.6 万元。"])
        with self.assertRaisesRegex(self.app.Invalid, "数字或单位"):
            self.app.no_extra_numbers("数量5.6 元。", ["明细共5.6 万元。"])

    def test_wrong_page(self):
        self.plan["evidence"][0]["at"] = "S1.2"
        self.rejected("位置不存在")

    def test_other_paragraph(self):
        self.plan["evidence"][1]["at"] = "S2.3"
        self.rejected("与原件不符")

    def test_fake_quote(self):
        self.plan["evidence"][0]["quote"] = "北馆5月晚间到馆共418人次"
        self.rejected("与原件不符")

    def test_duplicate_quote(self):
        self.plan["evidence"].append(self.plan["evidence"][0])
        self.rejected("引文重复")

    def test_ambiguous_quote(self):
        self.plan["evidence"][0]["quote"] = "入口计数器"
        self.plan["evidence"][0]["at"] = "S1.1"
        test_index = self.app.decode(json.dumps(self.idx).encode())
        test_index["units"]["S1.1"]["text"] += "入口计数器"
        with self.assertRaisesRegex(self.app.Invalid, "出现多次"):
            self.app.audit(self.plan, test_index)

    def test_cut_negation(self):
        self.plan["evidence"][2]["quote"] = "单独标记。"
        self.rejected("截断")

    def test_cut_number(self):
        for q in ["28人次，人数取自入口计数器。", "北馆5月晚间到馆共428"]:
            with self.subTest(q=q):
                self.plan["evidence"][0]["quote"] = q
                self.rejected("截断")

    def test_invalid_refs(self):
        for refs in [[], ["E8"], ["E2", "E2"], [2]]:
            with self.subTest(refs=refs):
                self.plan["findings"][0]["refs"] = refs
                self.rejected("列表为空|有效|结论须引用")

    def test_extra_numbers_or_units(self):
        for phrase in [
            "首次有341人次",
            "新增428万元",
            "总计428人",
            "降幅428%",
            "约412.1人次",
            "-412人次",
        ]:
            with self.subTest(phrase=phrase):
                self.plan["findings"][0]["text"] = phrase
                self.rejected("数字或单位")

    def test_unsupported_comparison(self):
        for field, value in [
            ("number", "28"),
            ("number", "428.0"),
            ("number", "+428"),
            ("period", "6月"),
            ("scope", "南方"),
            ("unit", "人"),
        ]:
            with self.subTest(field=field):
                old = self.rows[0][field]
                self.rows[0][field] = value
                self.rejected("所引原句")
                self.rows[0][field] = old

    def test_reused_comparison(self):
        self.rows[1] = self.rows[0]
        self.rejected("不同的有效证据")

    def test_unused_quote(self):
        self.plan["findings"].pop()
        self.rejected("未使用的引文")

    def test_extra_json_fields(self):
        self.plan["ignored"] = "do not accept"
        self.rejected("字段")

    def test_duplicate_json(self):
        with self.assertRaisesRegex(self.app.Invalid, "重复字段"):
            self.app.decode(b'{"title":"a","title":"b"}')

    def test_changed_source(self):
        changed = self.work / "修订稿.md"
        changed.write_bytes(self.src[-1].read_bytes() + b"\n")
        d = self.work / "bad"
        result = self.cli(
            "write",
            "--plan",
            self.ref / "plan.json",
            "--out",
            d,
            "--",
            *self.src[:-1],
            changed,
            success=False,
        )
        self.assertIn("原件发生变化", result.stderr)
        self.assertFalse(d.exists())

    def test_order_matters(self):
        with self.assertRaisesRegex(self.app.Invalid, "顺序不符"):
            self.app.audit(self.plan, self.app.collect(self.src[::-1]))

    def test_duplicate_sources(self):
        copy = self.work / "副本.md"
        copy.write_bytes(self.src[-1].read_bytes())
        with self.assertRaisesRegex(self.app.Invalid, "内容重复"):
            self.app.collect([self.src[-1], copy])

    def test_table_order(self):
        path = self.work / "表格.docx"
        doc = Document()
        doc.add_paragraph("起始位置")
        doc.add_paragraph("")
        table = doc.add_table(rows=2, cols=2)
        table.cell(1, 0).text = "上个月"
        table.cell(1, 1).text = "3.2万元"
        doc.add_paragraph("正文收尾")
        doc.save(path)
        units = self.app.collect([path])["units"]
        self.assertEqual(units["S1.2"], {"loc": "表 1 第 2 行", "text": "上个月 ｜ 3.2万元"})
        self.assertEqual(units["S1.3"]["loc"], "正文第 3 段")

    def test_revised_docx(self):
        path = self.work / "修订.docx"
        doc = Document()
        p = doc.add_paragraph("资料")
        p._p.append(OxmlElement("w:ins"))
        doc.save(path)
        with self.assertRaisesRegex(self.app.Invalid, "修订"):
            self.app.collect([path])

    def test_docx_nested_table(self):
        path = self.work / "嵌套.docx"
        doc = Document()
        doc.add_table(rows=1, cols=1).cell(0, 0).add_table(rows=1, cols=1)
        doc.save(path)
        with self.assertRaisesRegex(self.app.Invalid, "嵌套"):
            self.app.collect([path])

    def test_blank_page(self):
        path = self.work / "缺页.pdf"
        pdf = pypdf.PdfWriter()
        pdf.append(str(self.src[0]))
        pdf.add_blank_page(width=600, height=500)
        pdf.write(str(path))
        with self.assertRaisesRegex(self.app.Invalid, "第 2 页没有可靠文字"):
            self.app.collect([path])

    def test_encrypted_pdf(self):
        path = self.work / "受限.pdf"
        pdf = pypdf.PdfWriter()
        pdf.add_blank_page(width=600, height=500)
        pdf.encrypt("synthetic-example")
        pdf.write(str(path))
        with self.assertRaisesRegex(self.app.Invalid, "加密"):
            self.app.collect([path])

    def test_bad_source(self):
        for suffix in ("doc", "docx", "pptx", "zip", "html"):
            p = self.work / f"资料.{suffix}"
            p.write_bytes(b"abc")
            with self.subTest(suffix=suffix), self.assertRaises(self.app.Invalid):
                self.app.collect([p])

    def test_file_limit(self):
        with self.assertRaisesRegex(self.app.Invalid, "20"):
            self.app.collect(self.src * 7)

    def test_empty_file(self):
        path = self.work / "空白.txt"
        path.write_text("  \n  \n")
        with self.assertRaisesRegex(self.app.Invalid, "未找到"):
            self.app.collect([path])

    def test_no_symlink(self):
        link = self.work / "link.md"
        link.symlink_to(self.src[-1])
        with self.assertRaisesRegex(self.app.Invalid, "不能使用链接"):
            self.app.collect([link])

    def test_no_overwrite(self):
        original = self.work / "现存.txt"
        original.write_text("不能覆盖")
        self.cli("index", "--out", original, "--", *self.src, success=False)
        self.cli("demo", "--out", self.work, success=False)
        self.assertEqual(original.read_text(), "不能覆盖")
        self.assertEqual(list(self.work.iterdir()), [original])


if __name__ == "__main__":
    unittest.main()
