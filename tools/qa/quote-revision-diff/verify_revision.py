#!/usr/bin/env python3
"""Test the exact released WorkBuddy ZIP with synthetic old/new quotation tables."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

QA=Path(__file__).resolve().parent
SLUG="quote-revision-diff"
ZIP=QA.parents[2]/"skills"/SLUG/(SLUG+"-1.0.0.zip")
SHA="1c2d43d9e7dd96818d760b3ce6fe68deacba1fecdc87c70ad17d6829a209774a"
HEAD="物料编号,供应商,规格,单位,需求量,币种,单价,含税,税率,含税运费,起订量,交期天数,报价单号".split(",")
ROW="A,模拟甲,标准,件,20,CNY,10.00,是,,30,10,5,R-01".split(",")


class TestDiff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==6
            assert set(z.namelist())=={SLUG+"/"+u for u in ("SKILL.md","release.json","scripts/check.py","references/fields.md","references/demo_old.csv","references/demo_new.csv")}
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.entry=cls.pkg/"scripts/check.py"
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.old=self.dir/"旧 报价.csv"
        self.new=self.dir/"新 报价.csv"
        self.out=self.dir/"差异 报告.json"
    def csv_bytes(self, rows, field_names, suffix):
        if isinstance(rows,bytes):return rows
        s=io.StringIO(newline="")
        wr=csv.writer(s,delimiter="\t" if suffix==".tsv" else ",")
        wr.writerow(field_names)
        wr.writerows(rows)
        return s.getvalue().encode("utf-8-sig")
    def check(self,old=None,new=None,oldh=HEAD,newh=HEAD,error=False,as_html=False,labels=("模拟旧版","模拟新版")):
        a=self.csv_bytes([ROW] if old is None else old,oldh,self.old.suffix)
        b=self.csv_bytes([ROW] if new is None else new,newh,self.new.suffix)
        self.old.write_bytes(a)
        self.new.write_bytes(b)
        if as_html:self.out=self.out.with_suffix(".html")
        prev=self.out.read_bytes() if self.out.is_file() else None
        r=subprocess.run([sys.executable,"-I","-B",str(self.entry),"--old",str(self.old),"--new",str(self.new),
                          "--old-label",labels[0],"--new-label",labels[1],"--out",str(self.out)],capture_output=True,text=True,timeout=10)
        self.assertNotIn("Traceback",r.stderr)
        self.assertEqual(a,self.old.read_bytes())
        self.assertEqual(b,self.new.read_bytes())
        if error:
            self.assertEqual(r.returncode,2,r.stdout)
            self.assertEqual(prev,self.out.read_bytes() if self.out.is_file() else None)
            return r.stderr
        self.assertEqual(r.returncode,0,r.stderr)
        content=self.out.read_text(encoding="utf-8")
        if as_html:return content
        out=json.loads(content)
        self.assertEqual(out["old"]["sha256"],hashlib.sha256(a).hexdigest())
        self.assertEqual(out["new"]["sha256"],hashlib.sha256(b).hexdigest())
        self.assertEqual(out["counts"],json.loads(r.stdout))
        return out
    def modify(self,column,value):
        row=ROW.copy();row[HEAD.index(column)]=value
        return self.check(new=[row])["records"][0]
    def test_01_demo(self):
        a=(self.pkg/"references/demo_old.csv").read_bytes();b=(self.pkg/"references/demo_new.csv").read_bytes()
        self.assertEqual(a,(QA/"demo_old.csv").read_bytes());self.assertEqual(b,(QA/"demo_new.csv").read_bytes())
        d=self.check(old=a,new=b)
        self.assertEqual(d,json.loads((QA/"expected.json").read_text()))
        self.assertEqual(d["counts"],{"review":3,"change":1,"format":0,"same":0,"added":1,"absent":1})
    def test_02_same(self):
        self.assertEqual(self.check()["counts"]["same"],1)
    def test_03_exact_price_delta(self):
        r=self.modify("单价","11.53")
        self.assertEqual(r["status"],"change")
        self.assertEqual(r["changes"][0]["delta"],"1.53")
    def test_04_overend_qty(self):
        r=self.modify("起订量","30")
        self.assertIn("起订量超过需求"," ".join(r["issues"]))
        self.assertIsNone(r["changes"][0]["delta"])
    def test_05_no_float(self):
        r=self.modify("单价","10.000001")
        self.assertEqual(r["changes"][0]["delta"],"0.000001")
    def test_06_no_blank_zero(self):
        r=self.modify("含税运费","")
        self.assertEqual(r["status"],"review");self.assertIsNone(r["changes"][0]["delta"])
        self.assertIn("不能视为归零"," ".join(r["issues"]))
    def test_07_price_format_only(self):
        self.assertEqual(self.modify("单价","10")["status"],"format")
    def test_08_currency(self):
        r=self.modify("币种","USD")
        self.assertEqual(r["status"],"review");self.assertIsNone(r["changes"][0]["delta"])
    def test_09_specification(self):
        self.assertEqual(self.modify("规格","改规格")["status"],"review")
    def test_10_not_convert_tax_flag(self):
        self.assertEqual(self.modify("含税","未税")["status"],"review")
    def test_11_not_duplicate(self):
        d=self.check(old=[ROW,ROW])["records"][0]
        self.assertEqual(d["status"],"review")
        self.assertEqual(d["old_rows"],[2,3]);self.assertEqual(d["changes"],[])
    def test_12_case_not_merge(self):
        self.assertEqual(self.modify("物料编号","a")["status"],"review")
    def test_13_unknown_identity(self):
        a=ROW.copy();a[0]="待确认"
        self.check(new=[a],error=True)
    def test_14_optional_column_difference(self):
        self.check(new=[ROW[:-1]],newh=HEAD[:-1],error=True)
    def test_15_no_extra_column(self):
        self.check(new=[ROW+["20元"]],newh=HEAD+["折扣"],error=True)
    def test_16_same_labels(self):
        self.check(labels=("V1","v1"),error=True)
    def test_17_no_overwrite(self):
        self.out.write_text("keep")
        self.check(error=True)
    def test_18_tsv(self):
        self.new=self.new.with_suffix(".tsv")
        self.assertEqual(self.check()["counts"]["same"],1)
    def test_19_too_many_cells(self):
        self.check(new=[ROW+["纠错"]],error=True)
    def test_20_invalid_utf8(self):
        self.check(new=b"\xff\xfe\xb1",error=True)
    def test_21_no_text_injection_html(self):
        a=ROW.copy();a[-1]="<模拟单>"
        out=self.check(new=[a],as_html=True)
        self.assertIn("&lt;模拟单&gt;",out);self.assertNotIn("<模拟单>",out)
    def test_22_match_fields_by_header(self):
        self.assertEqual(self.check(new=[ROW[::-1]],newh=HEAD[::-1])["counts"]["same"],1)
    def test_23_unseen_not_cancellation(self):
        a=ROW.copy();a[0]="B"
        out=self.check(new=[a])
        self.assertEqual([r["status"] for r in out["records"]],["absent","added"])
    def test_24_date_delta(self):
        self.assertEqual(self.modify("交期天数","6")["changes"][0]["delta"],"1")


if __name__=="__main__":
    unittest.main(verbosity=2)
