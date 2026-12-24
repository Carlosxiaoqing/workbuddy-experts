#!/usr/bin/env python3
"""Validate the released expert, using its real CLI and an isolated offline HOME."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile
import yaml

ROOT=Path(__file__).resolve().parents[3]
SLUG="ashare-daily-recap"
Z=ROOT/"experts"/SLUG/(SLUG+"-1.2.1.zip")
SHA="4786c4ead2aa380758f285ff830f19a82dd8c91d4393f42e3f82418baaf43b50"
BASE="https://example.invalid/recap"
HIST="2026-12-11"

class Recap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box=tempfile.TemporaryDirectory()
        cls.root=Path(cls.box.name)
        assert hashlib.sha256(Z.read_bytes()).hexdigest()==SHA
        with ZipFile(Z) as z:
            assert z.testzip() is None and len(z.namelist())==11
            assert all(x.startswith(SLUG+"/") and ".." not in Path(x).parts for x in z.namelist())
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG; cls.skill=cls.pkg/"skills/ashare-recap-feed"; cls.entry=cls.skill/"scripts/fetch_recap.py"
        cls.manifest=json.loads((cls.pkg/".codebuddy-plugin/plugin.json").read_text())
        cls.seed=cls.skill/"data/seed"
    @classmethod
    def tearDownClass(cls):cls.box.cleanup()
    def setUp(self):
        self.w=self.root/self._testMethodName;self.w.mkdir();self.cache=self.w/"cache";self.cache.mkdir()
        self.env={k:os.environ[k] for k in ("SYSTEMROOT","WINDIR","PATH","LANG","LC_ALL") if k in os.environ}
        self.env.update(HOME=str(self.w),USERPROFILE=str(self.w),ASHARE_RECAP_CACHE=str(self.cache),ASHARE_RECAP_BASE=BASE)
    def cli(self,*args,code=0):
        r=subprocess.run([sys.executable,"-I","-B",str(self.entry),"--offline",*args],env=self.env,cwd=self.w,capture_output=True,text=True,timeout=4)
        self.assertEqual(r.returncode,code,r.stderr+r.stdout);self.assertNotIn("Traceback",r.stderr);return r
    def save_cache(self,name,doc,base=BASE):
        (self.cache/name).write_text(json.dumps(doc))
        (self.cache/(name+".meta.json")).write_text(json.dumps({"name":name,"base":base,"fetched_at":"2020-01-02 12:00:00"}))
    def test_01_agent_is_parseable_and_linked(self):
        m=self.manifest
        self.assertEqual(m["version"],"1.2.1"); agent=self.pkg/m["agents"][0]
        front=yaml.safe_load(agent.read_text().split("---",2)[1]);self.assertEqual(front["name"],m["agentName"])
        self.assertEqual(front["displayName"],m["displayName"]);self.assertEqual(front["profession"],m["profession"])
        self.assertEqual(tuple(front["skills"]),tuple(Path(x).name for x in m["skills"]));self.assertTrue((self.pkg/m["skills"][0]/"SKILL.md").is_file())
    def test_02_listing_metadata(self):
        m=self.manifest; self.assertEqual(3,len(m["tags"]));self.assertEqual(3,len(m["quickPrompts"]));self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertTrue(40<=len(m["displayDescription"]["zh"])<=50);self.assertTrue((self.pkg/m["avatar"]).is_file())
    def test_03_latest_seed_separate_origin(self):
        r=self.cli("--latest");self.assertEqual(json.loads(r.stdout),json.loads((self.seed/"latest.json").read_text()));self.assertIn(HIST,r.stderr);self.assertIn("内置",r.stderr)
    def test_04_brief_json_is_json(self):
        r=self.cli("--brief-json");self.assertEqual(json.loads(r.stdout),json.loads((self.seed/"latest.brief.json").read_text()));self.assertIn("内置",r.stderr)
    def test_05_specific_day_matches_seed(self):
        r=self.cli("--date",HIST);self.assertEqual(json.loads(r.stdout)["meta"]["date"],HIST);self.assertIn(HIST,r.stderr)
    def test_06_no_adjacent_day(self):
        r=self.cli("--date","2026-12-10",code=1);self.assertFalse(r.stdout)
    def test_07_offline_index_today_unknown(self):
        report=json.loads(self.cli("--index").stdout);self.assertIsNone(report["published_today"]);self.assertEqual(report["source"],"seed")
    def test_08_check_says_unknown(self):
        self.assertIn("今日是否已发布：未知",self.cli("--check").stdout)
    def test_09_auto_seed_no_false_calendar_claim(self):
        text=self.cli("--auto").stdout;self.assertIn("不能判定今天是否已发布",text);self.assertIn(HIST,text);self.assertIn("内置",text);self.assertNotIn("A 股休市",text)
    def test_10_auto_json_is_parseable(self):
        r=self.cli("--auto","--brief-json");self.assertEqual(json.loads(r.stdout)["date"],HIST);self.assertIn("未取得实时索引",r.stderr)
    def test_11_html_seed_discloses_source(self):
        f=self.w/"output.html";r=self.cli("--html-to",str(f));self.assertEqual(f.read_bytes(),(self.seed/"latest.html").read_bytes());self.assertIn("内置",r.stderr)
    def test_12_html_does_not_overwrite(self):
        f=self.w/"output.html";f.write_bytes(b"KEEP");self.cli("--html-to",str(f),code=1);self.assertEqual(f.read_bytes(),b"KEEP")
    def test_13_missing_week_no_daily_substitution(self):
        self.assertFalse(self.cli("--week","2020-W01",code=1).stdout)
    def test_14_invalid_week(self):
        self.cli("--week","2021-W53",code=2)
    def test_15_invalid_calendar_date(self):
        self.cli("--date","2026-02-29",code=2)
    def test_16_ambiguous_day_and_week(self):
        self.cli("--date",HIST,"--week","2026-W50",code=2)
    def test_17_cached_server_must_match(self):
        self.save_cache("latest.json",{"date":"PRIVATE_OTHER_ORIGIN"},base="https://other.invalid")
        r=self.cli("--latest");self.assertNotIn("PRIVATE_OTHER_ORIGIN",r.stdout+r.stderr);self.assertIn("内置",r.stderr)
    def test_18_missing_cache_metadata_not_trusted(self):
        (self.cache/"latest.json").write_text('{"wrong":true}');r=self.cli("--latest");self.assertIn("内置",r.stderr);self.assertNotIn('"wrong"',r.stdout)
    def test_19_named_week_honored(self):
        self.save_cache("weekly_2020-W01.brief.json",{"week":"2020-W01","headline":"WEEK FIXTURE","days":[]})
        r=self.cli("--week","2020-W01");self.assertIn("WEEK FIXTURE",r.stdout);self.assertIn("缓存",r.stdout)
    def test_20_cached_week_not_called_current_week(self):
        self.save_cache("latest-weekly.brief.json",{"week":"2020-W01","headline":"WEEK FIXTURE","days":[]})
        r=self.cli("--auto");self.assertIn("2020-W01",r.stdout);self.assertIn("不能判定今天是否已发布",r.stdout);self.assertNotIn("这一周的周复盘",r.stdout)
    def test_21_cached_week_json_remains_machine_readable(self):
        doc={"week":"2020-W01","headline":"test","days":[]};self.save_cache("latest-weekly.brief.json",doc)
        r=self.cli("--weekly-json");self.assertEqual(json.loads(r.stdout),doc);self.assertIn("缓存",r.stderr)
    def test_22_correct_cache_source_and_no_new_files(self):
        self.save_cache("latest.json",{"date":"2020-01-02","synthetic":True})
        before={p.name:p.read_bytes() for p in self.cache.iterdir()};r=self.cli("--latest")
        self.assertTrue(json.loads(r.stdout)["synthetic"]);self.assertIn("2020-01-02",r.stderr)
        self.assertEqual({p.name:p.read_bytes() for p in self.cache.iterdir()},before)
    def test_23_plain_brief_keeps_inline_warning(self):
        t=self.cli("--brief").stdout;self.assertIn("内置",t);self.assertIn(HIST,t)
    def test_24_seed_tree_self_check_offline(self):
        t=self.cli("--verify").stdout;self.assertIn("seed",t);self.assertIn("全部通过",t)

    def test_25_offline_starts_without_python_socket_activity(self):
        driver = """import runpy,sys
events=[]
def guard(event,args):
    if event.startswith('socket.'):
        events.append(event)
        raise PermissionError('offline-test: socket denied')
sys.addaudithook(guard)
sys.argv=sys.argv[1:]
try: runpy.run_path(sys.argv[0],run_name='__main__')
finally:
    if events: raise AssertionError('network activity in offline mode: '+str(events))
"""
        r=subprocess.run([sys.executable,'-I','-B','-c',driver,str(self.entry),'--offline','--auto','--brief-json'],env=self.env,cwd=self.w,capture_output=True,text=True,timeout=6)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['date'],HIST)

if __name__=="__main__":unittest.main(verbosity=2)
