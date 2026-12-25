#!/usr/bin/env python3
import csv,io,json,hashlib,os,random,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[3]
SLUG="csv-list-reconciliation"
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.1.0.zip")
EXPECTED_SHA="25602980ffc9d58171c30100ed717eb7f0a4a64f9e95186291f72a358852b2f3"
RULE={"keys":[{"left":"id","right":"key"}],"fields":[{"left":"value","right":"qty","mode":"decimal","tolerance":"0"},{"left":"tag","right":"tag","mode":"text"}],"left_format":{"encoding":"utf-8-sig","delimiter":","},"right_format":{"encoding":"utf-8-sig","delimiter":","}}
STATES=["match","different","left_only","right_only","duplicate_key","missing_key","unverified_value"]
class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.addClassCleanup(cls.tmp.cleanup)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==EXPECTED_SHA
        with zipfile.ZipFile(ZIP) as a:
            assert a.testzip() is None and len(a.namelist())==10
            assert all(n.startswith(SLUG+"/") and ".." not in n.split("/") for n in a.namelist())
            a.extractall(cls.root)
        cls.pkg=cls.root/SLUG;cls.skill=cls.pkg/"skills/reconciliation-core";cls.entry=cls.skill/"scripts/reconcile.py"
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=self.root);self.addCleanup(self.temp.cleanup)
        self.w=Path(self.temp.name);self.l=self.w/"left.csv";self.r=self.w/"right.csv";self.u=self.w/"rules.json";self.out=self.w/"report"
    def files(self,l,r,rules=None):
        for file,data in ((self.l,l),(self.r,r)):
            file.write_bytes(data.encode("utf-8") if isinstance(data,str) else data)
        self.u.write_text(json.dumps(rules if rules is not None else RULE))
    def cli(self,args,expect=0):
        snap={p:p.read_bytes() for p in [self.l,self.r,self.u] if p.is_file()}
        t=subprocess.run([sys.executable,"-I","-B",str(self.entry),*args,"--out",str(self.out)],cwd=self.w,text=True,capture_output=True,timeout=15)
        self.assertEqual(t.returncode,expect,t.stdout+t.stderr);self.assertNotIn("Traceback",t.stderr)
        for p,b in snap.items():self.assertEqual(p.read_bytes(),b)
        if expect:return t
        j=json.loads((self.out/"report.json").read_text())
        for k in ("result","counts","coverage"):self.assertEqual(j[k],json.loads(t.stdout)[k])
        self.assertEqual({f.name for f in self.out.iterdir()},{"report.json","report.html"})
        for p in (self.out/"report.json",self.out/"report.html"):
            raw=p.read_text();self.assertNotIn(str(self.root),raw);self.assertNotIn("PRIVATE",raw);self.assertNotIn("<script>",raw)
        return j
    def compare(self,l,r,rules=None,expect=0):
        self.files(l,r,rules);res=self.cli(["--left",str(self.l),"--right",str(self.r),"--rules",str(self.u)],expect)
        if expect:self.assertFalse(self.out.exists())
        return res
    def table(self,side,rows):
        b=io.StringIO(newline="");w=csv.writer(b);w.writerow(["id","value","tag"] if side=="l" else ["key","qty","tag"]);w.writerows(rows);return b.getvalue()
    def rows(self,l,r,rules=None):
        return self.compare(self.table("l",l),self.table("r",r),rules)
    def test_01_package(self):
        m=json.loads((self.pkg/".codebuddy-plugin/plugin.json").read_text())
        self.assertEqual(m["name"],m["agentName"]);self.assertEqual(m["version"],"1.1.0")
        self.assertLessEqual(len(m["displayName"]["zh"].encode("utf-16-le"))//2,15);self.assertTrue(40<=len(m["displayDescription"]["zh"])<=50)
        self.assertEqual(len(m["tags"]),3);self.assertEqual(len(m["quickPrompts"]),3);self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertIn(m["displayName"]["zh"],(self.pkg/m["agents"][0]).read_text())
    def test_02_demo(self):
        d=self.cli(["--demo"]);self.assertEqual(d["counts"],dict(zip(STATES,[2,1,1,1,1,1,1])));self.assertEqual(d["coverage"]["left_records"],8);self.assertEqual(d["coverage"]["right_records"],6)
    def test_03_row_order_irrelevant(self):
        d=self.rows([("A","1","x"),("B","2","y")],[("B","2.0","y"),("A","1.00","x")]);self.assertEqual(d["counts"]["match"],2);self.assertEqual(d["result"],"all_compared_equal")
        self.assertEqual(d["groups"][0]["left_lines"],[[2,2]]);self.assertEqual(d["groups"][0]["right_lines"],[[3,3]])
    def test_04_leading_zero(self):
        d=self.rows([("007","5","x")],[("7","5","x")]);self.assertEqual(d["counts"]["left_only"],1);self.assertEqual(d["counts"]["right_only"],1)
    def test_05_case_spaces_exact(self):
        d=self.rows([("A","1","x"),("B ","2","y")],[("a","1","x"),("B","2","y")]);self.assertEqual(d["counts"]["left_only"],2)
    def test_06_duplicates_never_pair(self):
        d=self.rows([("A","1","a"),("A","2","b")],[("A","1","a"),("A","2","b")]);self.assertEqual(d["counts"]["duplicate_key"],1);self.assertEqual(len(d["groups"]),1);self.assertEqual(d["groups"][0]["left_lines"],[[2,2],[3,3]])
    def test_07_duplicate_exclusive(self):
        d=self.rows([("A","1","x"),("A","1","x")],[]);self.assertEqual(d["counts"]["duplicate_key"],1)
    def test_08_missing_keys(self):
        d=self.rows([(" ","0","x"),("","0","y")],[("","0","x")]);self.assertEqual(d["counts"]["missing_key"],3)
    def test_09_missing_values_not_zero(self):
        d=self.rows([("A","","x"),("B","0","")],[("A","0","x"),("B","0","")]);self.assertEqual(d["counts"]["unverified_value"],2)
    def test_10_exact_big_decimal(self):
        d=self.rows([("A","1234567890123456789.123456789012345","x")],[("A","1234567890123456789.123456789012346","x")]);self.assertEqual(d["counts"]["different"],1)
    def test_11_negative_decimal(self):
        d=self.rows([("A","-.50","x")],[("A","-0.5","x")]);self.assertEqual(d["counts"]["match"],1)
    def test_12_tolerance_inclusive(self):
        rules=json.loads(json.dumps(RULE));rules["fields"][0]["tolerance"]="0.01"
        d=self.rows([("A","0.01","x"),("B","0.0100000001","x")],[("A","0","x"),("B","0","x")],rules);self.assertEqual(d["counts"]["match"],1);self.assertEqual(d["counts"]["different"],1)
    def test_13_invalid_decimal_not_guessed(self):
        bad=["1e3","NaN","Infinity","1,000","1元","=1+1"]
        d=self.rows([(str(i),x,"a") for i,x in enumerate(bad)],[(str(i),"1","a") for i in range(len(bad))]);self.assertEqual(d["counts"]["unverified_value"],len(bad))
    def test_14_keep_known_diff_when_pending(self):
        d=self.rows([("A","?","ONE")],[("A","1","TWO")]);self.assertEqual(d["groups"][0]["field_checks"],[{"field":1,"status":"unverified"},{"field":2,"status":"different"}])
    def test_15_quoted_multiline_physical_rows(self):
        d=self.rows([("A","1","line1\nPRIVATE"),("B","5","x")],[("A","1","line1\nPRIVATE"),("B","5","x")]);self.assertEqual(d["counts"]["match"],2)
        self.assertEqual(d["groups"][0]["left_lines"],[[2,3]]);self.assertEqual(d["groups"][1]["left_lines"],[[4,4]])
    def test_16_duplicate_header(self):
        self.compare("id,value,value\nA,1,x\n","key,qty,tag\nA,1,x\n",expect=2)
    def test_17_missing_column(self):
        self.compare("id,value,not_tag\nA,1,x\n","key,qty,tag\nA,1,x\n",expect=2)
    def test_18_width_mismatch(self):
        self.compare("id,value,tag\nA,1\n","key,qty,tag\nA,1,x\n",expect=2)
    def test_19_invalid_quoting(self):
        self.compare('id,value,tag\nA,1,"unterminated\n',"key,qty,tag\nA,1,x\n",expect=2)
    def test_20_gb18030_explicit(self):
        r=json.loads(json.dumps(RULE));r["left_format"]["encoding"]="gb18030"
        d=self.compare("id,value,tag\nA,1,汉字\n".encode("gb18030"),"key,qty,tag\nA,1,汉字\n",r);self.assertEqual(d["counts"]["match"],1)
    def test_21_bad_encoding_fails(self):
        self.compare(b"id,value,tag\nA,1,\xff\n","key,qty,tag\nA,1,x\n",expect=2)
    def test_22_empty_not_clear(self):
        d=self.rows([],[]);self.assertEqual(d["result"],"empty_input")
    def test_23_no_overwrite(self):
        self.out.mkdir();f=self.out/"report.html";f.write_text("KEEP");self.cli(["--demo"],2);self.assertEqual(f.read_text(),"KEEP")
    def test_24_same_source_refused(self):
        r=json.loads(json.dumps(RULE));r["keys"]=[{"left":"id","right":"id"}];r["fields"]=[{"left":"value","right":"value","mode":"decimal","tolerance":"0"}]
        self.files("id,value,tag\nA,1,x\n","x",r)
        self.cli(["--left",str(self.l),"--right",str(self.l),"--rules",str(self.u)],2);self.assertFalse(self.out.exists())
    def test_25_invalid_rules(self):
        self.files("id,value,tag\nA,1,x\n","key,qty,tag\nA,1,x\n")
        for content in ('{"keys":[],"keys":[]}',json.dumps({**RULE,"wrong":True}),json.dumps({**RULE,"fields":[{"left":"value","right":"qty","mode":"decimal","tolerance":0.1}]})):
            self.u.write_text(content);self.cli(["--left",str(self.l),"--right",str(self.r),"--rules",str(self.u)],2);self.assertFalse(self.out.exists())
    def test_26_no_source_values_in_reports(self):
        d=self.rows([("PRIVATE_ID","1234567890","<script>PRIVATE</script>")],[("PRIVATE_ID","2","x")]);self.assertEqual(d["counts"]["different"],1)
        for p in self.out.iterdir():self.assertNotIn("1234567890",p.read_text())
    def test_27_refuse_relative(self):
        self.files("id,value,tag\nA,1,x\n","key,qty,tag\nA,1,x\n");self.cli(["--left","left.csv","--right",str(self.r),"--rules",str(self.u)],2);self.assertFalse(self.out.exists())
    def test_28_refuse_symlink(self):
        self.files("id,value,tag\nA,1,x\n","key,qty,tag\nA,1,x\n");p=self.w/"link.csv"
        try:p.symlink_to(self.l)
        except OSError:self.skipTest("symlinks unavailable")
        self.cli(["--left",str(p),"--right",str(self.r),"--rules",str(self.u)],2);self.assertFalse(self.out.exists())
    def test_29_composite_key(self):
        r=json.loads(json.dumps(RULE));r["keys"].append({"left":"branch","right":"store"})
        d=self.compare("id,branch,value,tag\nA,1,0,x\nA,2,5,y\n","key,store,qty,tag\nA,2,5,y\nA,1,0,x\n",r);self.assertEqual(d["counts"]["match"],2)
    def test_30_observed_no_socket(self):
        src="import runpy,sys\ndef guard(e,a):\n if e.startswith('socket.'): raise RuntimeError('Network prohibited')\nsys.addaudithook(guard);sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')"
        res=subprocess.run([sys.executable,"-I","-B","-c",src,str(self.entry),"--demo","--out",str(self.out)],capture_output=True,text=True,timeout=10)
        self.assertEqual(res.returncode,0,res.stderr);self.assertEqual(json.loads(res.stdout)["counts"]["match"],2)
    def test_31_randomized_conservation(self):
        rng=random.Random(27)
        l=[(str(rng.randrange(100)),"0","x") for _ in range(500)]
        r=[(str(rng.randrange(150)),"0","x") for _ in range(400)]
        d=self.rows(l,r);a=Counter(v[0] for v in l);b=Counter(v[0] for v in r)
        expected=Counter("duplicate_key" if max(a[k],b[k])>1 else "match" if a[k] and b[k] else "left_only" if a[k] else "right_only" for k in a.keys()|b.keys())
        self.assertEqual(d["counts"],{k:expected[k] for k in STATES})
        for side,n in (("left",500),("right",400)):
            lines=[line[0] for g in d["groups"] for line in g[side+"_lines"]]
            self.assertEqual(sorted(lines),list(range(2,n+2)))
    def quick(self,*extra,expect=0):
        self.files("订单号,金额\n001,10.00\n002,7\n003,8\n003,9\n", "订单号,金额\n001,10\n002,7.01\n003,8\n1,10\n")
        return self.cli(["--left",str(self.l),"--right",str(self.r),"--key","订单号",*extra],expect)
    def test_32_quick(self):
        self.assertEqual(self.quick("--amount","金额")["counts"],dict(zip(STATES,[1,1,0,1,1,0,0])))
    def test_33_missing_amount(self):self.quick(expect=2)
    def test_34_mixed_demo(self):self.quick("--amount","金额","--demo",expect=2)
    def test_35_mixed_rules(self):self.quick("--amount","金额","--rules",str(self.u),expect=2)
    def test_36_reused_column(self):self.quick("--amount","订单号",expect=2)
if __name__=="__main__":unittest.main(verbosity=2)
