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
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.1.0.zip")
SHA="11dafcb85de2d8296bed02b173010a6464ad30e593b887fe2449a6d3e979b3c2"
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
            assert z.testzip() is None and len(z.namelist())==14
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
            if confirm:
                src=self.dir/"user-source.txt";sha=hashlib.sha256(cur.read_bytes()).hexdigest() if cur.is_file() else '0'*64
                src.write_text(f"我确认 SHA256={sha} 的报价文件为本轮「{cl}」。\n",encoding="utf-8");argv+=["--round-source",str(src)]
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


class SimpleTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.t.cleanup);cls.d=Path(cls.t.name)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:z.extractall(cls.d)
        cls.entry=next(cls.d.rglob("review.py"))
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=self.d);self.addCleanup(self.temp.cleanup);self.path=Path(self.temp.name)
        self.current=self.path/"1003.csv";self.rules=self.path/"review_rules.md";self.src=self.path/"original.txt"
        self.current.write_bytes((HERE/"bench/quote-1003.csv").read_bytes());self.rules.write_bytes((HERE/"bench/review_rules.md").read_bytes())
        self.out=self.path/"report.json"
    def bind(self):
        cq,cr=[hashlib.sha256(p.read_bytes()).hexdigest() for p in [self.current,self.rules]]
        self.src.write_text(f"Original source for offline QA; not an authenticated user.\n我确认 SHA256={cq} 的报价文件为本轮「测试轮」。\n适用规则 SHA256={cr}。\n",encoding="utf-8")
    def runq(self,ev=True,extra=(),failure=False):
        cmd=[sys.executable,"-I","-B",str(self.entry),"--current",str(self.current),"--rules",str(self.rules),"--out",str(self.out)]
        if ev:
            if not self.src.exists():self.bind()
            cmd+=["--round-source",str(self.src)]
        baseline={p:p.read_bytes() for p in self.path.iterdir() if p.is_file()}
        r=subprocess.run(cmd+list(extra),timeout=15,text=True,capture_output=True)
        for p,v in baseline.items():self.assertEqual(p.read_bytes(),v)
        for private in (str(self.path),"合成甲","SECRET","本表仅供"):self.assertNotIn(private,r.stderr+r.stdout)
        if failure:self.assertEqual(r.returncode,2,r.stderr);return
        self.assertEqual(r.returncode,0,r.stderr);raw=self.out.read_text(encoding="utf-8")
        if self.out.suffix!=".json":return raw
        data=json.loads(raw);self.assertEqual(set(data),{"明细","结论"});return data
    def rep(self,*pairs,rules=False):
        p=self.rules if rules else self.current;s=p.read_text()
        for a,b in pairs:
            self.assertIn(a,s);s=s.replace(a,b)
        p.write_text(s,encoding="utf-8")
    def assertHeld(self,d):self.assertTrue(all(r["最低供应商"] is None for r in d["结论"]["逐物料"]))
    def test_23_unconfirmed_works(self):
        d=self.runq(False);self.assertHeld(d);self.assertEqual(d['明细'][0]['含税到货总额'],'36.42')
    def test_24_filename_or_bool_not_evidence(self):self.runq(False,('--current-confirmed',),True)
    def test_25_label_not_evidence(self):self.runq(False,('--current-label','R1003'),True)
    def test_26_bad_evidence_bytes(self):
        self.bind();self.rep(('10.005','9.995'));self.assertHeld(self.runq())
    def test_27_rule_changes_invalidate_evidence(self):
        self.bind();self.rep(('15天','16天'),rules=True);self.assertHeld(self.runq())
    def test_28_message_without_file_reference(self):
        self.src.write_text('我批准此次报价。');self.assertHeld(self.runq())
    def test_29_self_declared_excerpt_no_original(self):
        f=self.path/'meta.txt';f.write_text('确认来源：我确认。');self.assertHeld(self.runq(False,('--round-evidence',str(f))))
    def test_30_receipt_can_locate_original_line(self):
        self.bind();dig=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();f=self.path/'index.txt'
        f.write_text(f'确认来源：测试记录 ABC\n原件SHA256：{dig(self.src)}\n原件行号：2\n本轮名称：测试轮\n报价SHA256：{dig(self.current)}\n规则SHA256：{dig(self.rules)}\n确认原文：{self.src.read_text().splitlines()[1]}\n')
        self.assertEqual(self.runq(extra=('--round-evidence',str(f)))['结论']['逐物料'][0]['最低供应商'],['合成甲'])
    def test_31_wrong_excerpt_does_not_rank(self):
        f=self.path/'meta.txt';f.write_text('确认来源：SECRET');self.assertHeld(self.runq(extra=('--round-evidence',str(f))))
    def test_32_alias_explicit_mapping(self):self.assertEqual(self.runq()['明细'][0]['供应商'],'合成甲')
    def test_33_tax_fraction_percent_equivalent(self):
        self.rep(('0.13','13%'));self.assertEqual(self.runq()['明细'][0]['含税到货总额'],'36.42')
    def test_34_plain_13_is_not_percent(self):
        self.rep(('0.13','13'));d=self.runq();self.assertIsNone(d['明细'][0]['含税到货总额']);self.assertHeld(d)
    def test_35_tax_zero(self):
        self.rep(('0.13','0'));self.assertEqual(self.runq()['明细'][0]['含税到货总额'],'32.52')
    def test_36_unknown_basis_does_not_rank(self):
        self.rep(('未税,0.13','待核,0.13'));d=self.runq();self.assertIsNone(d['明细'][0]['含税到货总额'])
    def test_37_expiring_quote_retained(self):
        d=self.runq();self.assertEqual(d['明细'][2]['归类'],'排除');self.assertEqual(d['明细'][2]['含税到货总额'],'18.00');self.assertEqual(d['结论']['逐物料'][0]['最低供应商'],['合成甲'])
    def test_38_exact_age_threshold(self):
        d=self.runq();self.assertEqual(d['明细'][1]['归类'],'具备可比字段')
    def test_39_pending_and_single_valid(self):
        self.rep(('含税,,0,15,正式','含税,,0,15,待补录'));d=self.runq()
        self.assertIsNone(d['结论']['逐物料'][0]['最低供应商']);self.assertEqual(d['结论']['逐物料'][0]['具备可比字段数'],1)
    def test_40_ambiguous_shipping_does_not_become_zero(self):
        r=self.runq()['明细'][4];self.assertIsNone(r['含税到货总额']);self.assertIn('含税运费待核',r['原因'])
    def test_41_mixed_currency(self):
        self.rep(('3,CNY,12.21','3,USD,12.21'));self.assertHeld(self.runq())
    def test_42_different_spec(self):
        self.rep(('合成乙,P1','合成乙,P2'));self.assertHeld(self.runq())
    def test_43_duplicate_supplier(self):
        self.rep(('合成乙,P1','合成甲,P1'));self.assertHeld(self.runq())
    def test_44_ties_all_listed(self):
        self.rep(('12.21,含税','12.14,含税'));self.assertEqual(self.runq()['结论']['逐物料'][0]['最低供应商'],['合成甲','合成乙'])
    def test_45_diff_total_and_per_unit(self):
        self.rep(('12.21,含税','12.94,含税'));r=self.runq()['明细'][1];self.assertEqual((r['差本组最低总额'],r['折合每单位差额']),('2.40','0.80'))
    def test_46_unknown_rule_preserves_facts_not_winners(self):
        with self.rules.open('a') as f:f.write('专车另行结算。\n')
        d=self.runq();self.assertHeld(d);self.assertEqual(d['明细'][0]['含税到货总额'],'36.42');self.assertIn('专车另行结算。',d['结论']['原规则边界'])
    def test_47_extra_column_prevents_ranking(self):
        self.rep(('剩余天数,行状态','新价目,行状态'));d=self.runq();self.assertHeld(d)
    def test_48_mapping_table(self):
        self.rep(('供应商 = 报价方','| 标准字段 | 原表列名 |\n|---|---|\n| 供应商 | 报价方 |'),rules=True);self.assertEqual(self.runq()['结论']['逐物料'][0]['最低供应商'],['合成甲'])
    def test_49_unknownship_vs_fixedzero(self):
        self.rep(('待确认,30,正式','0,30,正式'));r=self.runq()['结论']['逐物料'][1];self.assertEqual(r['最低供应商'],['合成甲'])
    def test_50_no_misinformation_if_declarative_rules_absent(self):
        self.rules.write_text('请人工优先看运输条款，不以文件名推断。');d=self.runq(False);self.assertHeld(d)
    def test_51_single_source_duplicate_confirmation(self):
        self.bind();self.src.write_text(self.src.read_text()+self.src.read_text().splitlines()[1]);self.assertHeld(self.runq())
    def test_52_render_only_two_text_sections(self):
        self.out=self.path/'result.txt';v=self.runq();self.assertEqual([l for l in v.splitlines() if l in ('明细','结论')],['明细','结论']);self.assertIn('本表仅供本次采购演示，不构成下单授权。',v)
    def test_53_html_escapes_cells(self):
        self.rep(('合成甲','报价<甲>'));self.out=self.path/'result.html';s=self.runq();self.assertIn('&lt;甲&gt;',s);self.assertNotIn('<甲>',s)
    def test_54_no_overwrite(self):
        self.out.write_text('untouched');self.runq(failure=True);self.assertEqual(self.out.read_text(),'untouched')
    def test_55_no_symbolic_file(self):
        b=self.path/'copy.csv';self.current.rename(b);self.current.symlink_to(b);self.runq(False,failure=True)
    def test_56_days_by_date_needs_reference(self):
        self.rep(('有效期天数 = 剩余天数','有效至 = 剩余天数'),rules=True);self.rep((',30,正式',',2027-01-14,正式'),(',15,正式',',2027-01-01,正式'));self.assertHeld(self.runq())
    def test_57_does_not_assume_demo(self):
        self.runq(False,('--demo',),True)
    def test_58_invalid_duplicate_same_header(self):
        self.rep(('品项,报价方','品项,品项'));self.runq(False,failure=True)
    def test_59_rejects_wrong_shape(self):
        self.rep(('合成A,合成甲','extra,合成A,合成甲'));self.runq(False,failure=True)
    def test_60_output_is_not_source_data_log(self):
        self.rep(('合成甲','SECRET'));d=self.runq();self.assertEqual(d['明细'][0]['供应商'],'SECRET')

    def test_61_audit_proves_rows_without_sensitive_payload(self):
        out=self.path/'audit.json';self.runq(extra=('--audit-out',str(out)));d=json.loads(out.read_text())
        self.assertEqual(d['confirmation']['source_line'],2);self.assertEqual(d['confirmation']['receipt_sha256'],hashlib.sha256(self.src.read_bytes()).hexdigest())
        self.assertEqual(d['column_evidence']['供应商'],{'csv_column':2,'rule_line':3})
        self.assertEqual(d['quote_row_numbers'],[2,3,4,5,6,7]);self.assertNotIn('合成甲',out.read_text());self.assertNotIn(str(self.path),out.read_text())
    def test_62_no_hiding_policy_in_headers(self):
        with self.rules.open('a') as f:f.write('## 按运距重新计价\n')
        self.assertHeld(self.runq())
    def test_63_conflicting_metadata_and_original(self):
        self.bind();f=self.path/'m.txt';f.write_text('确认来源：caller only');self.assertHeld(self.runq(extra=('--round-evidence',str(f))))
    def test_64_separate_audit_not_implicitly_overwritten(self):
        f=self.path/'audit.json';f.write_text('keep');self.runq(extra=('--audit-out',str(f)),failure=True);self.assertEqual(f.read_text(),'keep')
    def test_65_no_money_default_when_currency_absent(self):
        self.rep((',3,CNY,10.005',',3,,10.005'));d=self.runq();self.assertIsNone(d['明细'][0]['含税到货总额']);self.assertHeld(d)
    def test_66_structured_confirmation_same_source_is_not_index(self):
        self.bind();self.assertHeld(self.runq(extra=('--round-evidence',str(self.src))))
if __name__=="__main__":
    unittest.main(verbosity=2)
