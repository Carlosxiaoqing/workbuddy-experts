#!/usr/bin/env python3
"""Validate the released ZIP and deterministic, read-only rename preflight."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

SLUG="rename-plan-preflight"
SHA="0488f0d708ef04ab2474291bdc70d9dfca70b450c808ef5c43f2297559f8d938"
PKG=Path(__file__).resolve().parents[3]/"skills"/SLUG/(SLUG+"-1.1.0.zip")


def valid_depth(name):
    # The upload parser allows root/file or root/secondary/file. Check directory entries too.
    directory=name.endswith("/")
    parts=name.rstrip("/").split("/")
    return (parts[0]==SLUG and all(p not in {"",".",".."} for p in parts) and
            "\\" not in name and (1<=len(parts)<=2 if directory else 2<=len(parts)<=3))


class Preflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch=tempfile.TemporaryDirectory()
        cls.root=Path(cls.scratch.name).resolve()
        assert hashlib.sha256(PKG.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(PKG) as z:
            assert z.testzip() is None and len(z.namelist())==15 and len(set(z.namelist()))==15
            assert all(re.fullmatch(r"rename-plan-preflight/(?:SKILL\.md|release\.json|scripts/(?:preflight|find|organize)\.py|references/(?:demo\.csv|spec\.md)|templates/(?:[A-G]|occupied)\.txt)",n) for n in z.namelist())
            assert all(valid_depth(n) for n in z.namelist())
            z.extractall(cls.root)
        cls.skill=cls.root/SLUG
        cls.script=cls.skill/"scripts/preflight.py"
        cls.demo=cls.skill/"references"
    @classmethod
    def tearDownClass(cls):
        cls.scratch.cleanup()
    def setUp(self):
        self.wd=self.root/self._testMethodName
        self.wd.mkdir()
        self.files=self.wd/"源 目录"
        self.files.mkdir()
        for n in ("A.txt","B.txt","occupied.txt"):
            (self.files/n).write_text(n,encoding="utf-8")
        self.csv=self.wd/"新 计划.csv"
        self.out=self.wd/"报告.json"
    def run_case(self,pairs=(),*,folder=None,source=None,raw=None,error=False,as_html=False):
        folder=self.files if folder is None else folder
        if source is None:
            source=self.csv
            if raw is None:
                buf=io.StringIO(newline="")
                w=csv.writer(buf)
                w.writerow(("from","to"))
                w.writerows(pairs)
                raw=buf.getvalue().encode("utf-8-sig")
            source.write_bytes(raw)
        if as_html:self.out=self.out.with_suffix(".html")
        def before_after():
            return {p.name:("link" if p.is_symlink() else "dir" if p.is_dir() else p.read_bytes())
                    for p in folder.iterdir()}
        before=before_after()
        source_before=source.read_bytes()
        existed=self.out.exists()
        result=subprocess.run([sys.executable,"-I","-B",str(self.script),"--folder",str(folder),
                               "--plan",str(source),"--out",str(self.out)],timeout=10,text=True,capture_output=True)
        self.assertEqual(before,before_after())
        self.assertEqual(source_before,source.read_bytes())
        self.assertNotIn("Traceback",result.stderr)
        if error:
            self.assertEqual(result.returncode,2,result.stdout)
            self.assertEqual(existed,self.out.exists())
            return result.stderr
        self.assertEqual(result.returncode,0,result.stderr)
        out=self.out.read_text(encoding="utf-8")
        return out if as_html else json.loads(out)
    def issue(self,pairs,want):
        rows=self.run_case(pairs)["rows"]
        self.assertEqual(rows[0]["status"],"需复核")
        self.assertIn(want,"/".join(rows[0]["issues"]))
    def test_01_demo(self):
        out=self.run_case(folder=self.skill/"templates",source=self.demo/"demo.csv")
        self.assertEqual(out["counts"],{"可行候选":1,"需复核":5,"无变化":1})
        self.assertIn("交换或循环",out["rows"][0]["issues"][0])
        self.assertEqual(out["rows"][-1]["to"],"归档 G.txt")
    def test_02_valid(self):
        out=self.run_case([("A.txt","new.txt")])
        self.assertEqual(out["rows"][0]["status"],"可行候选")
    def test_03_occupied(self):
        self.issue([("A.txt","occupied.txt")],"目标名称已存在")
    def test_04_case_of_existing(self):
        self.issue([("A.txt","OCCUPIED.txt")],"目标名称已存在")
    def test_05_swap(self):
        self.issue([("A.txt","B.txt"),("B.txt","A.txt")],"交换或循环")
    def test_06_triplet(self):
        out=self.run_case([("A.txt","B.txt"),("B.txt","occupied.txt"),("occupied.txt","A.txt")])
        self.assertEqual(out["counts"]["需复核"],3)
        self.assertTrue(all(any("循环" in e for e in r["issues"]) for r in out["rows"]))
    def test_07_chain(self):
        self.issue([("A.txt","B.txt"),("B.txt","free.txt")],"另一待改名条目")
    def test_08_duplicate_source(self):
        self.issue([("A.txt","P.txt"),("A.txt","Q.txt")],"原名重复")
    def test_09_unicode_destination(self):
        self.issue([("A.txt","\u00e9.txt"),("B.txt","e\u0301.txt")],"多个条目目标名相同")
    def test_10_case_destination(self):
        self.issue([("A.txt","P.txt"),("B.txt","p.txt")],"多个条目目标名相同")
    def test_11_case_only(self):
        self.issue([("A.txt","a.txt")],"仅大小写")
    def test_12_noop(self):
        self.assertEqual(self.run_case([("A.txt","A.txt")])["counts"]["无变化"],1)
    def test_13_symlink(self):
        (self.files/"link.txt").symlink_to(self.files/"A.txt")
        self.issue([("link.txt","other.txt")],"不是普通文件")
    def test_14_directory(self):
        (self.files/"dir.txt").mkdir()
        self.issue([("dir.txt","new.txt")],"不是普通文件")
    def test_15_target_directory(self):
        (self.files/"dir.txt").mkdir()
        self.issue([("A.txt","dir.txt")],"已存在")
    def test_16_reserved(self):
        self.issue([("A.txt","COM\u00b9.txt")],"Windows")
    def test_17_traversal(self):
        self.issue([("A.txt","../test.txt")],"单级文件名")
    def test_18_extension(self):
        self.issue([("A.txt","A.docx")],"扩展名变化")
    def test_19_missing(self):
        self.issue([("absent.txt","out.txt")],"原名不存在")
    def test_20_input_encoding(self):
        self.run_case(raw=b"\xff\xfe",error=True)
    def test_21_strict_headers(self):
        self.run_case(raw=b"from,to,reason\nA.txt,B.txt,ok\n",error=True)
    def test_22_strict_width(self):
        self.run_case(raw=b"from,to\nA.txt,\nB.txt\n",error=True)
    def test_23_html_escape(self):
        out=self.run_case([("A.txt","<script>alert(1)</script>")],as_html=True)
        self.assertNotIn("<script>",out)
        self.assertIn("&lt;script&gt;",out)
        self.assertIn("default-src 'none'",out)
    def test_24_no_overwrite(self):
        self.out.write_text("keep",encoding="utf-8")
        self.run_case([("A.txt","new.txt")],error=True)
        self.assertEqual(self.out.read_text(encoding="utf-8"),"keep")
    def test_25_cannot_save_in_source(self):
        self.out=self.files/"result.json"
        self.run_case([("A.txt","new.txt")],error=True)
    def test_26_rows_bound(self):
        self.run_case([("A.txt","new.txt")]*5001,error=True)
    def test_27_hidden(self):
        self.issue([("A.txt",".env")],"隐藏名称")
    def test_28_control(self):
        self.issue([("A.txt","doc\u202E.txt")],"不是可移植")
    def test_29_fullwidth_slash(self):
        self.issue([("A.txt","j／j.txt")],"规范化")
    def test_30_bom_chinese_headers(self):
        raw="原名,新名\nA.txt,新 A.txt\n".encode("utf-8-sig")
        self.assertEqual(self.run_case(raw=raw)["counts"]["可行候选"],1)
    def test_31_reject_folder_alias(self):
        link=self.wd/"alias"
        link.symlink_to(self.files,target_is_directory=True)
        self.assertIn("真实目录",self.run_case([("A.txt","z.txt")],folder=link,error=True))
    def test_32_trailing_space(self):
        self.issue([("A.txt","spaced.txt\u00a0")],"规范化")


    def test_33_depth_negative_control(self):
        self.assertFalse(valid_depth(SLUG+"/references/sample/A.txt"))
        self.assertFalse(valid_depth(SLUG+"/references/sample/"))
        self.assertFalse(valid_depth(SLUG+"/templates/../A.txt"))
        self.assertTrue(valid_depth(SLUG+"/templates/A.txt"))
        self.assertTrue(valid_depth(SLUG+"/templates/"))
    def test_34_exact_demo_files(self):
        self.assertEqual(sorted(x.name for x in (self.skill/"templates").iterdir()),[c+".txt" for c in "ABCDEFG"]+["occupied.txt"])
        self.assertEqual((self.demo/"demo.csv").read_bytes(),(Path(__file__).parent/"demo.csv").read_bytes())
    def test_35_documented_path_runs_html(self):
        import shlex
        doc=(self.skill/"SKILL.md").read_text()
        cmd=shlex.split(next(line for line in doc.splitlines() if line.startswith("python3 -I -B ")))
        args=[s.replace("/技能目录",str(self.skill)).replace("/任务目录",str(self.wd)) for s in cmd[1:]]
        before={p.name:p.read_bytes() for p in (self.skill/"templates").iterdir()}
        r=subprocess.run([sys.executable,*args],capture_output=True,text=True,timeout=10)
        self.assertEqual(r.returncode,0,r.stderr)
        report=(self.wd/"改名预检.html").read_text()
        self.assertIn("归档 G.txt",report);self.assertIn("需复核",report)
        self.assertEqual({p.name:p.read_bytes() for p in (self.skill/"templates").iterdir()},before)
    def test_36_no_old_paths_or_stale_version_in_bundle(self):
        import json
        doc=(self.skill/"SKILL.md").read_text()
        self.assertNotIn("references/sample",doc);self.assertIn('version: "1.1.0"',doc)
        self.assertEqual(json.loads((self.skill/"release.json").read_text())["version"],"1.1.0")


if __name__=="__main__":
    unittest.main(verbosity=2)
