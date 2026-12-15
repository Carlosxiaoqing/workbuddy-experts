#!/usr/bin/env python3
"""Run local acceptance tests against the distributed versioned WorkBuddy ZIP."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
import zipfile

BASE=Path(__file__).resolve().parent
SLUG="pptx-handoff-check"
PKG=BASE.parents[2]/"skills"/SLUG/(SLUG+"-1.0.0.zip")
MAKE=runpy.run_path(str(BASE/"fixture.py"))["make"]
HASH="f567c6bf2fce676ab26c48ec7e76b608549d8a357c4a28256406da70da3e9c82"


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        assert hashlib.sha256(PKG.read_bytes()).hexdigest()==HASH
        with zipfile.ZipFile(PKG) as z:
            assert z.testzip() is None
            assert len(z.namelist())==5
            assert set(z.namelist())=={SLUG+"/"+n for n in ("SKILL.md","release.json","scripts/check.py","references/scope.md","references/demo.pptx")}
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.entry=cls.pkg/"scripts/check.py"
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def setUp(self):
        self.wd=self.root/self._testMethodName
        self.wd.mkdir()
        self.input=self.wd/"合成 样例.pptx"
        self.out=self.wd/"检查 结果.json"
    def call(self,flags=None,raw=None,error=False,as_html=False):
        if raw is None: raw=MAKE(flags)
        self.input.write_bytes(raw)
        if as_html: self.out=self.out.with_suffix(".html")
        before=self.out.read_bytes() if self.out.is_file() else None
        res=subprocess.run([sys.executable,"-I","-B",str(self.entry),str(self.input),"--out",str(self.out)],capture_output=True,text=True,timeout=12)
        self.assertEqual(raw,self.input.read_bytes())
        self.assertNotIn("Traceback",res.stderr)
        if error:
            self.assertEqual(res.returncode,2,res.stdout)
            self.assertEqual(before,self.out.read_bytes() if self.out.is_file() else None)
            return res.stderr
        self.assertEqual(res.returncode,0,res.stderr)
        content=self.out.read_text(encoding="utf-8")
        for raw_value in ("SYNTH_NOTE_HIDE","SYNTH_COMMENT_HIDE","SYNTH_AUTHOR_HIDE","SYNTH_URL_HIDE","SYNTH_EMBED_HIDDEN",self.input.name,"https://example"):
            self.assertNotIn(raw_value,content)
            self.assertNotIn(raw_value,res.stdout)
        return content if as_html else json.loads(content)
    def flags(self,*args):
        return {(r["kind"],r["slide"]) for r in self.call(flags=args)["findings"]}
    def test_01_demo(self):
        fixture=self.pkg/"references/demo.pptx"
        self.assertEqual(fixture.read_bytes(),MAKE())
        content=self.call(raw=fixture.read_bytes())
        self.assertEqual(content,json.loads((BASE/"expected.json").read_text(encoding="utf-8")))
        self.assertEqual(content["slides"],2)
        self.assertEqual(len(content["findings"]),6)
    def test_02_reverse_deck_order(self):
        report=self.flags("reverse")
        self.assertIn(("hidden slide",1),report)
        self.assertIn(("external reference",2),report)
    def test_03_spans_multiple_runs(self):
        self.assertIn(("placeholder text",1),self.flags())
    def test_04_skip_default_slide_numbers(self):
        self.assertNotIn(("notes",2),self.flags("empty-notes"))
    def test_05_visible(self):
        self.assertNotIn(("hidden slide",2),self.flags("visible"))
    def test_06_no_comment(self):
        self.assertNotIn(("comments",2),self.flags("no-comment"))
    def test_07_unmapped_comment(self):
        self.assertIn(("comments part",None),self.flags("orphan-comment"))
    def test_08_external_deck_scope(self):
        self.assertIn(("external reference",None),self.flags("deck-external"))
    def test_09_no_external(self):
        self.assertNotIn(("external reference",1),self.flags("no-external"))
    def test_10_no_placeholder(self):
        self.assertNotIn(("placeholder text",1),self.flags("no-placeholder"))
    def test_11_embedded(self):
        self.assertIn(("embedded objects",None),self.flags("embedded"))
    def test_12_no_metadata(self):
        self.assertNotIn(("metadata",None),self.flags("empty-slide"))
    def test_13_clean(self):
        self.assertEqual(self.flags("empty-slide","visible","no-comment","no-external","no-placeholder","empty-notes"),set())
    def test_14_broken_archive(self):
        self.call(raw=b"not a PPTX",error=True)
    def test_15_broken_internal_link(self):
        self.assertIn("不存在",self.call(flags=["broken-dest"],error=True))
    def test_16_broken_xml(self):
        self.call(flags=["bad-xml"],error=True)
    def test_17_orphan_relation(self):
        self.call(flags=["orphan-rel"],error=True)
    def test_18_duplicate_rel_id(self):
        self.call(flags=["duplicate-rel"],error=True)
    def test_19_invalid_visibility(self):
        self.call(flags=["unknown-visibility"],error=True)
    def test_20_unsupported_namespace(self):
        self.call(flags=["strict"],error=True)
    def test_21_not_pptx(self):
        self.input=self.input.with_suffix(".pptm")
        self.call(error=True)
    def test_22_wrong_output_extension(self):
        self.out=self.out.with_suffix(".txt")
        self.call(error=True)
    def test_23_no_overwrite(self):
        self.out.write_text("KEEP",encoding="utf-8")
        self.call(error=True)
        self.assertEqual(self.out.read_text(encoding="utf-8"),"KEEP")
    def test_24_html_hides_values(self):
        content=self.call(flags=["embedded"],as_html=True)
        self.assertIn("第 2 页",content)
        self.assertIn("有演讲者备注",content)
        self.assertIn("default-src 'none'",content)


if __name__=="__main__":
    unittest.main(verbosity=2)
