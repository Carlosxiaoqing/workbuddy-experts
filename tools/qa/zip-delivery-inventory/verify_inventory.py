#!/usr/bin/env python3
"""Local release acceptance for ZIP delivery inventory (all samples synthetic)."""
import hashlib
import json
from pathlib import Path
import runpy
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

QA=Path(__file__).resolve().parent
SLUG="zip-delivery-inventory"
ZIP=QA.parents[2]/"skills"/SLUG/(SLUG+"-1.0.0.zip")
CREATE=runpy.run_path(str(QA/"fixture.py"))["create"]
SHA="2eee33c306ca687aadc7b5ce7a07619f920f9a529a56d4006e356712251a1d07"


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==6
            assert set(z.namelist())=={SLUG+"/"+u for u in ["SKILL.md","release.json","scripts/check.py","references/spec.md","references/demo.zip","references/required.txt"]}
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.entry=cls.pkg/"scripts/check.py"
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.source=self.dir/"模拟 附件.zip"
        self.listfile=self.dir/"白名单.txt"
        self.out=self.dir/"复核 结果.json"
    def call(self,pairs=None,manifest=None,raw=None,error=False,as_html=False):
        raw=CREATE(pairs) if raw is None else raw
        self.source.write_bytes(raw)
        if as_html:self.out=self.out.with_suffix(".html")
        cmd=[sys.executable,"-I","-B",str(self.entry),str(self.source),"--out",str(self.out)]
        if manifest is not None:
            if isinstance(manifest,str):manifest=manifest.encode("utf-8-sig")
            self.listfile.write_bytes(manifest)
            cmd+=["--required",str(self.listfile)]
        before={x.name for x in self.dir.iterdir()}
        prior=self.out.read_bytes() if self.out.is_file() else None
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=15)
        self.assertNotIn("Traceback",result.stderr)
        self.assertEqual(raw,self.source.read_bytes())
        if manifest is not None:self.assertEqual(manifest,self.listfile.read_bytes())
        if error:
            self.assertEqual(result.returncode,2,result.stdout)
            self.assertEqual(before,{x.name for x in self.dir.iterdir()})
            self.assertEqual(prior,self.out.read_bytes() if self.out.is_file() else None)
            return result.stderr
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(before|{self.out.name},{x.name for x in self.dir.iterdir()})
        output=self.out.read_text(encoding="utf-8")
        if as_html:return output
        doc=json.loads(output)
        self.assertEqual(doc["archive_sha256"],hashlib.sha256(raw).hexdigest())
        self.assertEqual(doc["counts"],json.loads(result.stdout))
        return doc
    def test_01_demo(self):
        b=(self.pkg/"references/demo.zip").read_bytes()
        m=(self.pkg/"references/required.txt").read_bytes()
        self.assertEqual(b,CREATE())
        self.assertEqual(m,(QA/"required.txt").read_bytes())
        self.assertEqual(self.call(raw=b,manifest=m),json.loads((QA/"expected.json").read_text(encoding="utf-8")))
    def test_02_without_manifest(self):
        d=self.call([("报告.txt","合成")])
        self.assertFalse(d["manifest_provided"])
        self.assertEqual(d["required"],[])
    def test_03_exact(self):
        self.assertEqual(self.call([("报告.txt","合成")],"报告.txt")["required"][0]["status"],"已找到且内容可读")
    def test_04_missing(self):
        self.assertEqual(self.call([("报告.txt","合成")],"文件.pdf")["required"][0]["status"],"缺件")
    def test_05_case_mismatch(self):
        self.assertEqual(self.call([("A.PDF","合成")],"a.pdf")["required"][0]["status"],"名称不完全一致")
    def test_06_unicode_mismatch(self):
        self.assertEqual(self.call([("e\u0301.txt","合成")],"é.txt")["required"][0]["status"],"名称不完全一致")
    def test_07_empty(self):
        self.assertEqual(self.call([("报告.txt","")],"报告.txt")["required"][0]["status"],"待复核")
    def test_08_duplicate_payload(self):
        self.assertEqual(self.call([("A","same"),("B","same")])["counts"]["duplicate_groups"],1)
    def test_09_same_names_different_payload(self):
        d=self.call([("file.txt","A"),("file.txt","B")],"file.txt")
        self.assertEqual(d["required"][0]["status"],"待复核")
        self.assertEqual(d["counts"]["flagged"],2)
    def test_10_case_conflict(self):
        d=self.call([("File.txt","A"),("file.txt","B")],"File.txt")
        self.assertEqual(d["required"][0]["status"],"待复核")
    def test_11_file_at_directory_prefix(self):
        d=self.call([("docs","A"),("docs/file.txt","B")],"docs/file.txt")
        self.assertEqual(d["counts"]["flagged"],2)
    def test_12_normal_directory(self):
        d=self.call([("docs/",""),("docs/file.txt","B")],"docs/file.txt")
        self.assertEqual(d["counts"]["flagged"],0)
    def test_13_nested_not_read_as_zip(self):
        d=self.call([("child.zip",CREATE([("internal.txt","text")]))])
        self.assertEqual(d["counts"]["entries"],1)
        self.assertIn("不递归",d["inventory"][0]["issues"][0])
    def test_14_symlink_entry(self):
        i=zipfile.ZipInfo("alias.txt")
        i.create_system=3
        i.external_attr=stat.S_IFLNK<<16
        d=self.call([(i,"model-only.txt")],"alias.txt")
        self.assertIsNone(d["inventory"][0]["sha256"])
        self.assertEqual(d["required"][0]["status"],"待复核")
    def test_15_large_member(self):
        d=self.call([("large.data",b"a"*(2*1024*1024))])
        self.assertIn("达到读取边界",d["inventory"][0]["issues"][0])
    def test_16_unsupported_compression(self):
        i=zipfile.ZipInfo("item.txt")
        i.compress_type=zipfile.ZIP_BZIP2
        d=self.call([(i,"model sample")])
        self.assertIsNone(d["inventory"][0]["sha256"])
    def test_17_manifest_duplicate(self):
        self.call([("A.txt","sample")],"A.txt\na.txt\n",error=True)
    def test_18_manifest_empty(self):
        self.call([("A.txt","sample")],"\n",error=True)
    def test_19_not_zip(self):
        self.call(raw=b"not a ZIP",error=True)
    def test_20_bad_encoding(self):
        self.call([("A.txt","sample")],b"\xff\xfe",error=True)
    def test_21_names_html_escaped(self):
        h=self.call([("<模拟附件>.txt","safe fixture")],as_html=True)
        self.assertIn("&lt;模拟附件&gt;",h)
        self.assertNotIn("<模拟附件>",h)
        self.assertIn("不能判断齐套",h)
    def test_22_no_overwrite(self):
        self.out.write_text("keep",encoding="utf-8")
        self.call(error=True)
    def test_23_wrong_extension(self):
        self.source=self.source.with_suffix(".rar")
        self.call(error=True)
    def test_24_marks_unlisted(self):
        d=self.call([("A.txt","sample"),("B.txt","extra")],"A.txt")
        self.assertEqual(d["unlisted"],["B.txt"])
        self.assertEqual(d["inventory"][1]["checklist"],"清单外")
    def test_25_required_path_not_directory(self):
        d=self.call([("empty/","")],"empty")
        self.assertEqual(d["required"][0]["status"],"缺件")


if __name__=="__main__":
    unittest.main(verbosity=2)
