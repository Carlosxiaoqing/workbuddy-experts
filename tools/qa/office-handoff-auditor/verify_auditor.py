#!/usr/bin/env python3
"""Validate the expert ZIP's manifest, packaged modules and end-to-end local report."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

QA=Path(__file__).resolve().parent
REPO=QA.parents[2]
SLUG="office-handoff-auditor"
ZIP=REPO/"experts"/SLUG/(SLUG+"-1.1.0.zip")
SHA="a8397ef192cde97f0d283e7af2d8e92f116b0847cff3b6283ce5bd0de157f750"


class AuditQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name).resolve()
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==21
            assert all(n.startswith(SLUG+"/") and ".." not in n.split("/") for n in z.namelist())
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.skill=cls.pkg/"skills/office-handoff-core"
        cls.references=cls.skill/"references"
        cls.entry=cls.skill/"scripts/audit.py"
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def test_23_csv_upstream_release_and_script(self):
        record=json.loads((self.references/'components.json').read_text())
        self.assertEqual(record,json.loads((QA/'components.json').read_text()))
        self.assertEqual(record['csv']['version'],'1.0.1')
        self.assertEqual([record[k]['version'] for k in ('zip','pptx')],['1.0.0','1.0.0'])
        src=REPO/'skills/csv-import-fidelity/csv-import-fidelity-1.0.1.zip'
        self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),record['csv']['source_archive_sha256'])
        with zipfile.ZipFile(src) as z:
            self.assertEqual(z.read('csv-import-fidelity/scripts/check.py'),(self.skill/'scripts/csv_check.py').read_bytes())

    def test_24_fractional_high_precision_review(self):
        f=self.csv_file('id,amount\nsynthetic,12345678901234.56\n')
        r=self.invoke([{'path':f}]);self.assertEqual(r['counts']['review'],1);self.assertNotIn('12345678901234.56',str(r))

    def test_25_signed_decimal_literals_not_formulas(self):
        f=self.csv_file('id,amount\nsynthetic,-.25\nsynthetic,+.5\n')
        self.assertEqual(self.invoke([{'path':f}])['counts']['clear'],1)

    def test_26_suspicious_formula_still_held(self):
        f=self.csv_file('id,amount\nsynthetic,=1+2\n');r=self.invoke([{'path':f}]);self.assertEqual(r['counts']['review'],1);self.assertNotIn('=1+2',str(r))

    def test_27_mixed_end_to_end_privacy(self):
        f=self.csv_file('id,amount\nsynthetic,12345678901234.56\n')
        t=self.invoke([{'path':f},{'path':str(self.references/'demo-delivery.zip'),'required':str(self.references/'required.txt')},{'path':str(self.references/'demo-handoff.pptx')}],as_html=True)
        self.assertNotIn('12345678901234.56',t);self.assertIn('需复核 3',t)

    def setUp(self):
        self.wd=self.root/self._testMethodName
        self.wd.mkdir()
        self.out=self.wd/"检查 结果.json"
        self.task=self.wd/"本次 文件.json"
    def invoke(self,entries=None,raw=None,as_html=False,error=False):
        if as_html:self.out=self.out.with_suffix(".html")
        cmd=[sys.executable,"-I","-B",str(self.entry),"--out",str(self.out)]
        if entries is None and raw is None:cmd+=["--demo"]
        else:
            self.task.write_text(raw if raw is not None else json.dumps({"checks":entries}),encoding="utf-8")
            cmd+=["--task",str(self.task)]
        snap={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in self.wd.iterdir() if p.is_file()}
        p=subprocess.run(cmd,cwd=self.wd,capture_output=True,text=True,timeout=25)
        self.assertNotIn("Traceback",p.stderr)
        after={str(z):hashlib.sha256(z.read_bytes()).hexdigest() for z in self.wd.iterdir() if z.is_file()}
        for f,v in snap.items():self.assertEqual(v,after[f])
        if error:
            self.assertEqual(p.returncode,2,p.stdout)
            self.assertEqual(snap,after)
            return p.stderr
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(set(after)-set(snap),{str(self.out)})
        text=self.out.read_text(encoding="utf-8")
        for unknown in ("SYNTH_NOTE_HIDE","SYNTH_URL_HIDE","1234567890123456",str(self.root),"https://example"):
            self.assertNotIn(unknown,text)
        if as_html:return text
        d=json.loads(text)
        self.assertEqual(json.loads(p.stdout),d["counts"])
        return d
    def csv_file(self,text,name="新的 名单.csv"):
        f=self.wd/name;f.write_text(text,encoding="utf-8")
        return str(f)
    def test_01_plugin_layout(self):
        m=json.loads((self.pkg/".codebuddy-plugin/plugin.json").read_text())
        self.assertEqual(m["name"],m["agentName"])
        self.assertEqual(m["name"],m["plugin"])
        self.assertEqual(m["expertType"],"agent")
        self.assertEqual(len(m["displayName"]),2)
        self.assertTrue(40<=len(m["displayDescription"]["zh"])<=50)
        self.assertEqual(len(m["tags"]),3)
        self.assertEqual(len(m["quickPrompts"]),3)
        self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertNotIn("dependencies",m)
        self.assertTrue(all((self.pkg/p).is_file() for p in m["agents"]))
        self.assertTrue(all((self.pkg/p/"SKILL.md").is_file() for p in m["skills"]))
    def test_02_png(self):
        pic=(self.pkg/"avatars/expert.png").read_bytes()
        self.assertEqual(pic[:8],b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II",pic[16:24]),(512,512))
        self.assertLess(len(pic),500000)
    def test_03_same_repo_module_hashes(self):
        # Compare bundled script digests to the provenance record created at integration build.
        modules=json.loads((self.references/"components.json").read_text())
        self.assertEqual(set(modules),{"csv","pptx","zip","pdf","xlsx"})
        for kind,rec in modules.items():
            self.assertEqual(hashlib.sha256((self.skill/"scripts"/(kind+"_check.py")).read_bytes()).hexdigest(),rec["script_sha256"])
            self.assertEqual(len(rec["source_archive_sha256"]),64)
    def test_04_demo(self):
        self.assertEqual(self.invoke(),json.loads((QA/"expected.json").read_text()))
    def test_05_demo_html(self):
        text=self.invoke(as_html=True)
        self.assertIn("需复核 3",text)
        self.assertIn("隐藏幻灯片",text)
        self.assertIn("第 2 页",text)
    def test_06_clear_csv(self):
        f=self.csv_file("item,amount\nsynthetic,5\n")
        self.assertEqual(self.invoke([{"path":f}])["counts"]["clear"],1)
    def test_07_zip_needs_manifest(self):
        f=str(self.references/"demo-delivery.zip")
        r=self.invoke([{"path":f}])
        self.assertIn("不能判断齐套"," / ".join(r["items"][0]["details"]))
    def test_08_parallel_status_buckets(self):
        f=self.csv_file("item,amount\nsynthetic,5\n")
        p=self.wd/"not-provided.pptx"
        d=self.invoke([{"path":str(p)},{"path":f},{"path":str(self.references/"demo-handoff.pptx")}])
        self.assertEqual(d["counts"],{"blocked":1,"review":1,"clear":1})
    def test_09_unknown_format(self):
        p=self.wd/"draft.doc"
        p.write_text("not opened")
        r=self.invoke([{"path":str(p)}])["items"][0]
        self.assertEqual(r["status"],"blocked")
    def test_10_wrong_semicolon(self):
        f=self.csv_file("item;amount\nsynthetic;5\n")
        self.assertEqual(self.invoke([{"path":f}])["counts"]["blocked"],1)
    def test_11_declared_semicolon(self):
        f=self.csv_file("item;amount\nsynthetic;5\n")
        self.assertEqual(self.invoke([{"path":f,"delimiter":"semicolon"}])["counts"]["clear"],1)
    def test_12_declared_text_column(self):
        f=self.csv_file("item,amount\nsynthetic,5\n")
        self.assertIn("1 个文本候选列",self.invoke([{"path":f,"text_columns":["item"]}])["items"][0]["details"][0])
    def test_13_refuse_relative(self):
        self.invoke([{"path":"not-absolute.csv"}],error=True)
    def test_14_duplicate_source(self):
        x=self.csv_file("item,amount\nsynthetic,5\n")
        self.invoke([{"path":x},{"path":x}],error=True)
    def test_15_empty(self):
        self.invoke([],error=True)
    def test_16_unknown_option(self):
        x=self.csv_file("item,amount\nsynthetic,5\n")
        self.invoke([{"path":x,"network":True}],error=True)
    def test_17_do_not_overwrite(self):
        self.out.write_text("keep",encoding="utf-8")
        self.invoke(error=True)
    def test_18_escape_title(self):
        x=self.csv_file("item,amount\nsynthetic,5\n")
        r=self.invoke([{"path":x,"label":"<测试交付>"}],as_html=True)
        self.assertIn("&lt;测试交付&gt;",r)
        self.assertNotIn("<测试交付>",r)
    def test_19_wrong_required_target(self):
        x=self.csv_file("item,amount\nsynthetic,5\n")
        self.invoke([{"path":x,"required":str(self.references/"required.txt")}],error=True)
    def test_20_invalid_json(self):
        self.invoke(raw="no JSON",error=True)
    def test_21_cap(self):
        self.invoke([{"path":str(self.wd/(str(i)+".csv"))} for i in range(13)],error=True)
    def test_22_synthetic_package_with_manifest(self):
        r=self.invoke([{"path":str(self.references/"demo-delivery.zip"),"required":str(self.references/"required.txt")}])
        self.assertTrue(any("资质/证照.txt：缺件" in row for row in r["items"][0]["details"]))


    def test_28_six_real_inputs(self):
        p=subprocess.run([sys.executable,"-IB",self.entry,"--full-demo","--out",self.out],capture_output=True,check=True)
        items=json.loads(self.out.read_bytes())["items"]
        self.assertEqual(json.loads(p.stdout),dict(clear=0,blocked=0,review=6))
        self.assertEqual({x["kind"] for x in items},{"docx","pdf","csv","pptx","xlsx","zip"})
        self.assertTrue(all(x["action"] for x in items))
        self.assertNotIn("SYNTHETIC_HIDDEN_PRIVATE",str(items))
    def test_29_excel(self):
        r=self.invoke([{"path":str(self.references/"demo.xlsx")}])["items"][0]
        self.assertEqual(r["status"],"review")
        for value in ("S003","C4","隐藏列","隐藏工作表"):self.assertIn(value,str(r["details"]))
    def test_30_pdf(self):
        r=self.invoke([{"path":str(self.references/"demo.pdf")}])["items"][0]
        self.assertEqual(r["status"],"review")
        for v in ("第 1 页","附件","疑似图像页"):self.assertIn(v,str(r))
    def test_31_word(self):
        text=self.invoke([{"path":str(self.references/"demo.docx")}],as_html=True)
        self.assertIn("第 2 段含修订",text)
        self.assertIn("第 3 段含隐藏",text)
        self.assertNotIn("SYNTHETIC_HIDDEN_PRIVATE",text)
    def test_32_damaged_word_and_excel(self):
        files=[self.csv_file("broken","wrong."+s) for s in ("docx","xlsx")]
        self.assertEqual(self.invoke([{"path":x} for x in files])["counts"]["blocked"],2)
    def test_33_direct_names(self):
        paths=[self.references/("demo."+s) for s in ("xlsx","pdf","docx")]
        subprocess.run([sys.executable,"-IB",self.entry,"--files",*paths,"--out",self.out],check=True,capture_output=True)
        self.assertEqual(json.loads(self.out.read_bytes())["counts"]["review"],3)
    def test_34_missing_pdf_dependency(self):
        # -S applies only to this interpreter, so run in an isolated virtual environment.
        import venv
        venv.EnvBuilder(with_pip=False).create(self.wd/"isolated")
        py=self.wd/"isolated"/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
        subprocess.run([py,"-IB",self.entry,"--full-demo","--out",self.out],check=True,capture_output=True)
        data=json.loads(self.out.read_bytes())
        self.assertEqual(data["counts"],dict(review=5,blocked=1,clear=0))
        self.assertIn("pypdf",str(data))
    def test_35_upstreams(self):
        manifest=json.loads((QA/"components.json").read_bytes())
        for kind in ("xlsx","pdf","pptx"):
            r=manifest[kind]
            pkg=REPO/"skills"/r["name"]/(r["name"]+"-"+r["version"]+".zip")
            self.assertEqual(hashlib.sha256(pkg.read_bytes()).hexdigest(),r["source_archive_sha256"])
            with zipfile.ZipFile(pkg) as z:
                script=next(n for n in z.namelist() if n.endswith(".py"))
                self.assertEqual(z.read(script),(self.skill/"scripts"/(kind+"_check.py")).read_bytes())
    def test_36_csv_risk_locations(self):
        r=self.invoke([{"path":str(self.references/"demo-import.csv")}])
        self.assertIn("前导零可能丢失",str(r))
        self.assertIn("示例行 2–3",str(r))


if __name__=="__main__":
    unittest.main(verbosity=2)
