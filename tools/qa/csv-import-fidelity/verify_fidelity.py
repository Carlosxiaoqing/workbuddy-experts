#!/usr/bin/env python3
"""Exercise the exact release ZIP against synthetic CSV and TSV files."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

QA=Path(__file__).resolve().parent
SLUG="csv-import-fidelity"
ZIP=QA.parents[2]/"skills"/SLUG/(SLUG+"-1.0.1.zip")
SHA="8e5fdaa069eb5a12e8c90ffab847862246b07bd3105552f6f1aea883816828d5"


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==5
            assert set(z.namelist())=={SLUG+"/"+u for u in ["SKILL.md","release.json","scripts/check.py","references/spec.md","references/demo.csv"]}
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.entry=cls.pkg/"scripts/check.py"
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.source=self.dir/"模拟 表.csv"
        self.out=self.dir/"结果 报告.json"
    def call(self,text,extra=(),error=False,as_html=False):
        raw=text.encode("utf-8") if isinstance(text,str) else text
        self.source.write_bytes(raw)
        if as_html:self.out=self.out.with_suffix(".html")
        before=self.out.read_bytes() if self.out.is_file() else None
        cmd=[sys.executable,"-I","-B",str(self.entry),str(self.source),"--out",str(self.out),*extra]
        res=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
        self.assertNotIn("Traceback",res.stderr)
        self.assertEqual(raw,self.source.read_bytes())
        if error:
            self.assertEqual(res.returncode,2,res.stdout)
            self.assertEqual(before,self.out.read_bytes() if self.out.is_file() else None)
            return res.stderr
        self.assertEqual(res.returncode,0,res.stderr)
        out=self.out.read_text(encoding="utf-8")
        if as_html:return out
        doc=json.loads(out)
        self.assertEqual(doc["sha256"],hashlib.sha256(raw).hexdigest())
        return doc
    def types(self,text):
        return {r["kind"] for c in self.call(text)["columns"] for r in c["risks"]}
    def test_01_demo(self):
        raw=(self.pkg/"references/demo.csv").read_bytes()
        self.assertEqual(raw,(QA/"demo.csv").read_bytes())
        d=self.call(raw)
        self.assertEqual(d,json.loads((QA/"expected.json").read_text(encoding="utf-8")))
        self.assertEqual(d["bad_width_examples"],[{"start":6,"end":6,"actual":4}])
    def test_02_leading_zero(self):
        self.assertIn("leading zero",self.types("编号,名称\n000012,模拟品\n"))
    def test_03_15d_not_long_by_rule(self):
        self.assertNotIn("long integer",self.types("ID,X\n123456789012345,demo\n"))
    def test_04_16d_risk(self):
        self.assertIn("long integer",self.types("ID,X\n1234567890123456,demo\n"))
    def test_05_exponent(self):
        self.assertIn("scientific-looking",self.types("Code,X\n39E4,1\n"))
    def test_06_date_format(self):
        self.assertIn("date-like",self.types("Code,X\n03-04,1\n"))
    def test_07_time_format(self):
        self.assertIn("date-like",self.types("Code,X\n10:30,1\n"))
    def test_08_formula_not_run(self):
        self.assertIn("formula-like",self.types("Code,X\n=1+2,1\n"))
    def test_09_signed_amount_not_flagged(self):
        self.assertEqual(self.types("Amount,X\n-10.34,+123\n"),set())
    def test_10_declared_text(self):
        out=self.call("Amount,Code\n-10.34,A193\n",extra=("--text-column","Code"))
        self.assertTrue(out["columns"][1]["declared_text"])
        self.assertFalse(out["columns"][0]["import_as_text_candidate"])
    def test_11_missing_declared_column(self):
        self.call("Amount,Code\n1,0\n",extra=("--text-column","Wrong"),error=True)
    def test_12_fullwidth(self):
        self.assertIn("unicode digits",self.types("Code,X\n０１,0\n"))
    def test_13_compares_physical_lines(self):
        out=self.call('头1,头2\n"一行\n二行",001\n004,ZZ\n')
        self.assertEqual(next(r["examples"] for r in out["columns"][0]["risks"] if r["kind"]=="multiline"),[[2,3]])
        self.assertEqual(out["columns"][1]["risks"][0]["examples"],[[2,3]])
    def test_14_semi(self):
        out=self.call("\ufeff编号;名称\n001;模拟品",extra=("--delimiter","semicolon"))
        self.assertEqual(out["text_candidates"],1)
    def test_15_tsv(self):
        self.source=self.source.with_suffix(".tsv")
        self.assertIn("leading zero",self.types("编号\t名称\n001\t模拟品\n"))
    def test_16_auto_separator_stop(self):
        self.assertIn("delimiter",self.call("id;name\n01;mock\n",error=True))
    def test_17_duplicate_header(self):
        self.assertIn("重复",self.call("ID,id\n01,old\n",error=True))
    def test_18_blank_header(self):
        self.call("ID,\n01,old\n",error=True)
    def test_19_broken_quoted(self):
        self.call('ID,N\n001,"unclosed\n',error=True)
    def test_20_bad_utf8(self):
        self.call(b"\xff\xfe\xab",error=True)
    def test_21_no_cell_values_in_html(self):
        r=self.call('"<测试>",ID\nSECRET_SYNTHETIC,00123456\n',as_html=True)
        self.assertIn("&lt;测试&gt;",r)
        self.assertNotIn("SECRET_SYNTHETIC",r)
        self.assertNotIn("00123456",r)
        self.assertIn("default-src 'none'",r)
    def test_22_head_only(self):
        self.call("ID,Amount\n",error=True)
    def test_23_no_overwrite(self):
        self.out.write_text("existing")
        self.call("ID,Amount\n001,2\n",error=True)
    def test_24_drift_not_alignment(self):
        out=self.call("A,B\n012\n001,3\n")
        self.assertEqual(out["bad_width_rows"],1)
        self.assertEqual(out["columns"][0]["risks"][0]["examples"],[[3,3]])
    def test_25_long_cell(self):
        self.assertIn("long cell",self.types("ID,Detail\nA,"+"M"*33000+"\n"))


    def test_26_signed_small_decimal_not_formula(self):
        self.assertEqual(self.types("a,b,c,d\n-.25,+.5,+.9%,-3.\n"),set())
    def test_27_decimal_16_significant(self):
        self.assertIn("decimal precision",self.types("p\n12345678901234.56\n"))
    def test_28_leading_fractional_zeros(self):
        self.assertNotIn("decimal precision",self.types("p\n0.0000000000000000123456789012345\n"))
    def test_29_trailing_zeros_do_not_inflate_precision(self):
        self.assertNotIn("decimal precision",self.types("p\n12345678901234.500000\n"))
    def test_30_scientific_decimal_mantissa(self):
        self.assertEqual(self.types("p\n-1.234567890123456e-20\n"),{"scientific-looking","decimal precision"})
    def test_31_arithmetic_not_numeric_literal(self):
        self.assertIn("formula prefix",self.types("p\n-2+3\n"))
    def test_32_sensitive_precision_value_not_in_html(self):
        src="12345678901234.56"
        h=self.call("p\n"+src+"\n",as_html=True)
        self.assertNotIn(src,h);self.assertIn("可能丢精度",h)
    def test_33_multiline_and_gap_keep_physical_rows(self):
        r=self.call('a,p\n"alpha\nbeta",-.25\nmissing\nnext,0.1234567890123456\n')
        self.assertEqual(r["bad_width_examples"],[{"start":4,"end":4,"actual":1}])
        self.assertEqual(r["columns"][1]["risks"][0]["examples"],[[5,5]])
    def test_34_long_percentage(self):
        self.assertEqual(self.types("p\n-.1234567890123456%\n"),{"decimal precision"})


if __name__=="__main__":
    unittest.main(verbosity=2)
