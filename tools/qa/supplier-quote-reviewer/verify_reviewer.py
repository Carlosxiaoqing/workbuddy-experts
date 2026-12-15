#!/usr/bin/env python3
"""Run scoped supplier quote QA against the exact packaged expert."""
import csv
import hashlib
import io
import json
from pathlib import Path
import runpy
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SLUG="supplier-quote-reviewer"
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.0.0.zip")
SHA="b20af9335aa7ab9aba4bcc060822e7f25aafb8475d9c4a0ab8d7543dcc010edb"
HDR="物料编号,供应商,规格,单位,需求量,币种,单价,含税,税率,含税运费,起订量,交期天数,报价单号".split(",")
R1="A,模拟甲,标准,件,20,CNY,10.00,是,,20,10,5,X".split(",")
R2="A,模拟乙,标准,件,20,CNY,10.60,是,,0,10,6,Y".split(",")


class TestExpert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name).resolve()
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==12
            assert all(n.startswith(SLUG+"/") and ".." not in n.split("/") for n in z.namelist())
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.skill=cls.pkg/"skills/supplier-quote-review-core"
        cls.engine=cls.skill/"scripts/review.py"
        cls.refs=cls.skill/"references"
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.out=self.dir/"review 结果.json"
    def sheet(self,rows,file="当前 报价.csv",hdr=HDR):
        s=io.StringIO(newline="")
        wr=csv.writer(s);wr.writerow(hdr);wr.writerows(rows)
        p=self.dir/file;p.write_text(s.getvalue(),encoding="utf-8")
        return p
    def review(self,cur=None,old=None,confirm=True,error=False,old_label="历史",cl="当前",extra=()):
        argv=[sys.executable,"-I","-B",str(self.engine),"--out",str(self.out)]
        if cur is None:argv+=["--demo"]
        else:
            argv+=["--current",str(cur),"--current-label",cl]
            if confirm:argv+=["--current-confirmed"]
        if old is not None:argv+=["--previous",str(old),"--previous-label",old_label]
        argv+=extra
        before={f.name:f.read_bytes() for f in self.dir.iterdir() if f.is_file()}
        p=subprocess.run(argv,cwd=self.dir,timeout=15,capture_output=True,text=True)
        self.assertNotIn("Traceback",p.stderr)
        for f,data in before.items():self.assertEqual((self.dir/f).read_bytes(),data)
        if error:
            self.assertEqual(p.returncode,2,p.stdout)
            self.assertEqual(set(before),{f.name for f in self.dir.iterdir()})
            return p.stderr
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(set(before)|{self.out.name},{f.name for f in self.dir.iterdir()})
        content=self.out.read_text(encoding="utf-8")
        self.assertNotIn(str(self.dir),content)
        if self.out.suffix==".html":return content
        d=json.loads(content)
        self.assertEqual(json.loads(p.stdout),{"status":d["status"],**d["counts"]})
        return d
    def test_01_meta(self):
        plugin=json.loads((self.pkg/".codebuddy-plugin/plugin.json").read_text())
        self.assertEqual(plugin["agentName"],SLUG)
        self.assertEqual(plugin["name"],plugin["plugin"])
        self.assertEqual(plugin["expertType"],"agent")
        self.assertEqual(plugin["categoryId"],"12-IndustryConsultant")
        self.assertEqual(plugin["defaultInitPrompt"],plugin["quickPrompts"][0])
        self.assertTrue(all((self.pkg/p).is_file() for p in plugin["agents"]))
        self.assertTrue(all((self.pkg/p/"SKILL.md").is_file() for p in plugin["skills"]))
        self.assertTrue(40<=len(plugin["displayDescription"]["zh"])<=50)
    def test_02_avatar(self):
        a=(self.pkg/"avatars/expert.png").read_bytes()
        self.assertEqual(a[:8],b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II",a[16:24]),(512,512))
        self.assertLess(len(a),500000)
    def test_03_component_integrity(self):
        meta=json.loads((self.refs/"components.json").read_text())
        self.assertEqual(meta,json.loads((HERE/"components.json").read_text()))
        self.assertEqual(set(meta),{"basis","revisions"})
        for k in meta:self.assertEqual(meta[k]["script_sha256"],hashlib.sha256((self.skill/"scripts"/(k+".py")).read_bytes()).hexdigest())
    def test_04_demo(self):
        d=self.review()
        self.assertEqual(d,json.loads((HERE/"expected.json").read_text()))
        self.assertEqual(d["counts"],{"comparable":2,"review":2})
        a=d["materials"][0]["comparable_totals"][0]
        self.assertEqual(a["supplier"],"模拟乙");self.assertEqual(a["total"],"212.00")
    def test_05_no_ranking_at_risk(self):
        d=self.review()
        rows={r["sku"]:r for r in d["materials"]}
        self.assertFalse("comparable_totals" in rows["B"] or "comparable_totals" in rows["C"])
        self.assertTrue(any("供应商范围" in v for v in rows["C"]["notes"]))
    def test_06_no_version_confirmation_no_report(self):
        a=self.sheet([R1,R2])
        self.assertIn("确认",self.review(cur=a,confirm=False,error=True))
    def test_07_direct_current_only(self):
        d=self.review(self.sheet([R1,R2]))
        self.assertEqual(d["status"],"complete")
        self.assertIsNone(d["previous_sha256"])
    def test_08_bad_current(self):
        a=self.dir/"坏.csv";a.write_text("garbage")
        self.assertEqual(self.review(cur=a)["status"],"blocked")
    def test_09_bad_previous_stops_ranking(self):
        b=self.dir/"坏.csv";b.write_text("garbage")
        d=self.review(cur=self.sheet([R1,R2]),old=b)
        self.assertEqual(d["status"],"blocked");self.assertEqual(d["materials"],[])
    def test_10_samefile_not_versions(self):
        a=self.sheet([R1,R2])
        self.review(cur=a,old=a,error=True)
    def test_11_invalid_label(self):
        self.review(self.sheet([R1,R2]),cl="",error=True)
    def test_12_wrong_mode(self):
        self.review(self.sheet([R1,R2]),extra=("--demo",),error=True)
    def test_13_single_supplier_no_ranking(self):
        d=self.review(self.sheet([R1]))
        self.assertEqual(d["counts"]["review"],1)
        self.assertNotIn("comparable_totals",d["materials"][0])
    def test_14_currency_terms(self):
        b=R2.copy();b[5]="USD"
        self.assertEqual(self.review(self.sheet([R1,b]))["counts"]["review"],1)
    def test_15_missing_entire_old_group(self):
        r=R2.copy();r[0]="旧批"
        a=self.sheet([R1,R2],file="active.csv")
        b=self.sheet([R1,R2,r],file="past.csv")
        d=self.review(a,b)
        old=next(x for x in d["materials"] if x["sku"]=="旧批")
        self.assertEqual(old["status"],"review")
        self.assertEqual(old["source_rows"],[])
    def test_16_no_overwrite(self):
        self.out.write_text("existing")
        self.review(error=True)
        self.assertEqual(self.out.read_text(),"existing")
    def test_17_html(self):
        self.out=self.out.with_suffix(".html")
        text=self.review()
        self.assertIn("2 项可比较 · 2 项待复核",text);self.assertIn("不决定采购",text)
    def test_18_relative_rejected(self):
        self.review(cur=Path("quoted.csv"),error=True)
    def test_19_non_csv_old_not_conversion(self):
        a=self.sheet([R1,R2])
        b=self.sheet([R1,R2],file="旧版.xlsx")
        self.review(a,b,error=True)
    def test_20_allow_single_xlsx(self):
        make=runpy.run_path(str(ROOT/"tools/qa/quote-basis-check/verify_quote.py"))["workbook"]
        a=self.dir/"纯值.xlsx";a.write_bytes(make([HDR,R1,R2]))
        self.assertEqual(self.review(a)["counts"]["comparable"],1)
    def test_21_force_latest_label_different(self):
        a=self.sheet([R1,R2]);b=self.sheet([R1,R2],file="old.csv")
        self.review(a,b,cl="V1",old_label="v1",error=True)
    def test_22_confirmed_new_suppliers_keep_comparable(self):
        d=self.review()
        r=next(x for x in d["materials"] if x["sku"]=="D")
        self.assertEqual(r["status"],"comparable")
        self.assertEqual({x["status"] for x in r["previous_events"]},{"added"})


if __name__=="__main__":
    unittest.main(verbosity=2)
