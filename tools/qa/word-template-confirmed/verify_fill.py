#!/usr/bin/env python3
"""Run standalone tests from the actual released WorkBuddy ZIP."""
import hashlib
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as E

QA=Path(__file__).resolve().parent
SLUG="word-template-confirmed"
ZIP=QA.parents[2]/"skills"/SLUG/(SLUG+"-1.1.0.zip")
MAKE=runpy.run_path(str(QA/"fixture.py"))["make"]
SHA="a8019c235f16cb2c71e9bfcc737a6561bb9fc7eaa5ac7300a41b73ff23759db2"
W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class TestFill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==10
            assert set(z.namelist())=={SLUG+"/"+u for u in ["scripts/batch.py","references/roster.xlsx","references/notice.docx","references/requirements.txt","SKILL.md","release.json","scripts/fill.py","references/fields.md","references/demo.docx","references/demo_values.json"]}
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.ctl=cls.pkg/"scripts/fill.py"
        cls.demo=cls.pkg/"references/demo.docx"
        cls.values=(cls.pkg/"references/demo_values.json").read_bytes()
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.source=self.dir/"合成 模板.docx"
        self.mapping=self.dir/"确认 数据.json"
        self.out=self.dir/"新 文档.docx"
        self.report=self.dir/"字段 报告.json"
    def call(self,raw=None,flags=(),data=None,scan=False,error=False,blocked=False):
        raw=MAKE(*flags) if raw is None else raw
        self.source.write_bytes(raw)
        if data is None:data=self.values
        if isinstance(data,dict):data=json.dumps(data,ensure_ascii=False).encode("utf-8")
        self.mapping.write_bytes(data)
        before=self.out.read_bytes() if self.out.is_file() else None
        existing_report=self.report.read_bytes() if self.report.is_file() else None
        cmd=[sys.executable,"-I","-B",str(self.ctl),str(self.source),"--report",str(self.report)]
        if not scan:cmd+=["--mapping",str(self.mapping),"--out",str(self.out)]
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=12)
        self.assertNotIn("Traceback",p.stderr)
        self.assertEqual(raw,self.source.read_bytes())
        self.assertEqual(data,self.mapping.read_bytes())
        if error or blocked:
            self.assertEqual(p.returncode,2,p.stdout)
            self.assertEqual(before,self.out.read_bytes() if self.out.is_file() else None)
            if error:
                self.assertEqual(existing_report,self.report.read_bytes() if self.report.is_file() else None)
                return p.stderr
        else:self.assertEqual(p.returncode,0,p.stderr)
        doc=json.loads(self.report.read_text(encoding="utf-8"))
        self.assertEqual(doc["status"],"blocked" if blocked else "scan" if scan else "filled")
        if not blocked and not scan:
            with zipfile.ZipFile(self.out) as out:
                self.assertIsNone(out.testzip())
                self.assertEqual(E.fromstring(out.read("word/document.xml")).tag,W+"document")
        return doc
    def test_01_demo(self):
        self.assertEqual(self.demo.read_bytes(),MAKE())
        self.assertEqual((QA/"demo_values.json").read_bytes(),self.values)
        self.assertEqual(self.call(raw=self.demo.read_bytes()),json.loads((QA/"expected.json").read_text(encoding="utf-8")))
    def test_02_scan_only(self):
        d=self.call(scan=True)
        self.assertEqual(d["missing_values"],["项目名","验收日"])
        self.assertEqual([(f["name"],f["occurrences"]) for f in d["fields"]],[("项目名",2),("验收日",1)])
        self.assertFalse(self.out.exists())
    def test_03_parts_and_styles(self):
        self.call()
        with zipfile.ZipFile(self.source) as src,zipfile.ZipFile(self.out) as out:
            self.assertEqual(src.namelist(),out.namelist())
            self.assertEqual([n for n in out.namelist() if src.read(n)!=out.read(n)],["word/document.xml","word/header1.xml"])
            marks=out.read("word/document.xml").decode()
            self.assertIn("<w:b/>",marks)
            self.assertIn('<w:i/></w:rPr><w:t xml:space="preserve"> · 固定文字</w:t>',marks)
            self.assertIn("验收日：2026-12-17",marks)
            self.assertIn("青鹭演示项目",out.read("word/header1.xml").decode())
            self.assertNotIn("{{",marks)
    def test_04_special_chars(self):
        ob=json.loads(self.values)
        ob["项目名"]["value"]="甲 & 乙 <中文>"
        self.call(data=ob)
        with zipfile.ZipFile(self.out) as z:
            self.assertIn("甲 &amp; 乙 &lt;中文&gt;",z.read("word/header1.xml").decode())
    def test_05_report_no_value(self):
        self.call()
        self.assertNotIn("青鹭演示项目",self.report.read_text(encoding="utf-8"))
    def test_06_missing_field(self):
        ob=json.loads(self.values)
        del ob["验收日"]
        self.assertEqual(self.call(data=ob,blocked=True)["missing_values"],["验收日"])
    def test_07_extra_field(self):
        ob=json.loads(self.values)
        ob["无此字段"]={"value":"不猜","evidence":"纯模拟"}
        self.assertEqual(self.call(data=ob,blocked=True)["unused_values"],["无此字段"])
    def test_08_malformed_marker(self):
        self.assertTrue(self.call(flags=["bad-name"],blocked=True)["unparsed_markers"])
    def test_09_missing_provenance(self):
        ob=json.loads(self.values)
        del ob["验收日"]["evidence"]
        self.call(data=ob,error=True)
    def test_10_empty_value(self):
        ob=json.loads(self.values)
        ob["项目名"]["value"]=""
        self.call(data=ob,error=True)
    def test_11_new_marker_in_value(self):
        ob=json.loads(self.values)
        ob["项目名"]["value"]="{{测试}}"
        self.call(data=ob,error=True)
    def test_12_duplicate_json_key(self):
        self.assertIn("重复键",self.call(data=b'{"x":{},"x":{}}',error=True))
    def test_13_multiline_value(self):
        ob=json.loads(self.values)
        ob["项目名"]["value"]="甲\n乙"
        self.call(data=ob,error=True)
    def test_14_external_link(self):
        self.assertIn("外部引用",self.call(flags=["external"],error=True))
    def test_15_field_control(self):
        self.call(flags=["field"],error=True)
    def test_16_revision_requires_stop(self):
        self.call(flags=["edit"],error=True)
    def test_17_signature_requires_stop(self):
        self.call(flags=["signature"],error=True)
    def test_18_tab_breaks_placeholder(self):
        self.assertTrue(self.call(flags=["tab"],blocked=True)["unparsed_markers"])
    def test_19_comment_marker_blocks(self):
        x=self.call(flags=["comments"],blocked=True)
        self.assertIn({"part":"word/comments.xml","paragraph":None},x["unparsed_markers"])
    def test_20_broken_docpart(self):
        self.call(flags=["broken-xml"],error=True)
    def test_21_bad_package(self):
        self.call(raw=b"no docx",error=True)
    def test_22_no_overwrite_docx(self):
        self.out.write_bytes(b"keep me")
        self.call(error=True)
    def test_23_no_overwrite_report(self):
        self.report.write_bytes(b"keep me")
        self.call(error=True)
    def test_24_reject_macro_extension(self):
        self.source=self.source.with_suffix(".docm")
        self.call(error=True)
    def test_25_reject_nonutf_mapping(self):
        self.call(data=b"\xff\xfe",error=True)


if __name__=="__main__":
    unittest.main(verbosity=2)
