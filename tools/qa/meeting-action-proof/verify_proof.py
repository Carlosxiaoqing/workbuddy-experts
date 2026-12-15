#!/usr/bin/env python3
"""Test the actual unpacked release, with only local synthetic meeting notes."""
import csv
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

QA=Path(__file__).resolve().parent
SLUG="meeting-action-proof"
ZIP=QA.parents[2]/"skills"/SLUG/(SLUG+"-1.0.0.zip")
SHA="b6e4289f260330e1b4021c61c23bf0a0f6d1c00094ea10f9c9fb691dbcab3604"
LINE="发清单；负责人：模拟甲；截止：2026-12-15。"
ROW=["发清单","模拟甲","2026-12-15",LINE]


class TestProof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        assert hashlib.sha256(ZIP.read_bytes()).hexdigest()==SHA
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==6
            assert set(z.namelist())=={SLUG+"/"+u for u in ["SKILL.md","release.json","scripts/check.py","references/demo.csv","references/demo.md","references/fields.md"]}
            z.extractall(cls.root)
        cls.pkg=cls.root/SLUG
        cls.entry=cls.pkg/"scripts/check.py"
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.note=self.dir/"合成 纪要.txt"
        self.draft=self.dir/"待核 草稿.csv"
        self.out=self.dir/"报告.json"
    def call(self,note=LINE,rows=None,raw=None,date="2026-12-15",error=False,html=False):
        if raw is None:
            s=io.StringIO(newline="")
            w=csv.writer(s)
            w.writerow(["事项","负责人","截止日","证据原句"])
            w.writerows([ROW] if rows is None else rows)
            raw=s.getvalue().encode("utf-8-sig")
        elif isinstance(raw,str):
            raw=raw.encode("utf-8")
        if isinstance(note,str):note=note.encode("utf-8")
        self.note.write_bytes(note)
        self.draft.write_bytes(raw)
        if html:self.out=self.out.with_suffix(".html")
        before=self.out.read_bytes() if self.out.is_file() else None
        p=subprocess.run([sys.executable,"-I","-B",str(self.entry),"--notes",str(self.note),"--draft",str(self.draft),
                          "--as-of",date,"--out",str(self.out)],capture_output=True,text=True,timeout=12)
        self.assertNotIn("Traceback",p.stderr)
        self.assertEqual(self.note.read_bytes(),note)
        self.assertEqual(self.draft.read_bytes(),raw)
        if error:
            self.assertEqual(p.returncode,2,p.stdout)
            self.assertEqual(before,self.out.read_bytes() if self.out.is_file() else None)
            return p.stderr
        self.assertEqual(p.returncode,0,p.stderr)
        text=self.out.read_text(encoding="utf-8")
        if html:return text
        doc=json.loads(text)
        self.assertEqual(doc["sha256"],hashlib.sha256(note).hexdigest())
        pending=sum(x["status"]=="待人工核对" for x in doc["rows"])
        self.assertEqual(json.loads(p.stdout),{"rows":len(doc["rows"]),"pending":pending})
        return doc
    def issue(self,want,**kwargs):
        row=self.call(**kwargs)["rows"][0]
        self.assertEqual(row["status"],"待人工核对")
        self.assertIn(want,"/".join(row["issues"]))
    def test_01_demo(self):
        note=(self.pkg/"references/demo.md").read_bytes()
        raw=(self.pkg/"references/demo.csv").read_bytes()
        self.assertEqual(note,(QA/"demo.md").read_bytes())
        self.assertEqual(raw,(QA/"demo.csv").read_bytes())
        got=self.call(note=note,raw=raw)
        self.assertEqual(got,json.loads((QA/"expected.json").read_text(encoding="utf-8")))
        self.assertEqual(got["counts"],{"截止日已过":1,"今日到期":1,"未到期":1,"待人工核对":4})
    def test_02_due_today(self):
        self.assertEqual(self.call()["rows"][0]["status"],"今日到期")
    def test_03_past_date(self):
        self.assertEqual(self.call(date="2026-12-16")["rows"][0]["status"],"截止日已过")
    def test_04_future_date(self):
        self.assertEqual(self.call(date="2026-12-14")["rows"][0]["status"],"未到期")
    def test_05_duplicate_source(self):
        self.issue("多行重复",note=LINE+"\n"+LINE)
    def test_06_no_substring_citations(self):
        self.issue("未命中",note=LINE+"暂缓执行。")
    def test_07_negative_qualifier(self):
        t=LINE+"取消"
        self.issue("否定",note=t,rows=[ROW[:3]+[t]])
    def test_08_missing_owner(self):
        self.issue("缺责任人",rows=[[ROW[0],"",*ROW[2:]]])
    def test_09_attendee_not_owner(self):
        t=LINE.replace("负责人","参会人")
        self.issue("未明确将",note=t,rows=[ROW[:3]+[t]])
    def test_10_not_same_owner(self):
        self.issue("未明确将",rows=[[ROW[0],"模拟甲乙",*ROW[2:]]])
    def test_11_date_not_due(self):
        t=LINE.replace("截止","会上展示")
        self.issue("未明确使用",note=t,rows=[ROW[:3]+[t]])
    def test_12_relative_date(self):
        t=LINE.replace("2026-12-15","下周")
        self.issue("不推断相对日期",note=t,rows=[[ROW[0],ROW[1],"下周",t]])
    def test_13_missing_due(self):
        self.issue("缺明确截止日",rows=[[ROW[0],ROW[1],"",LINE]])
    def test_14_impossible_date(self):
        t=LINE.replace("12-15","02-30")
        self.issue("有效 YYYY",note=t,rows=[[ROW[0],ROW[1],"2026-02-30",t]])
    def test_15_multi_due(self):
        t=LINE+"截止：2026-12-16。"
        self.issue("未明确使用",note=t,rows=[ROW[:3]+[t]])
    def test_16_conflicting_rows(self):
        self.issue("责任人或截止日冲突",rows=[ROW,[ROW[0],"模拟乙",*ROW[2:]]])
    def test_17_duplicate_rows(self):
        self.issue("草稿中重复",rows=[ROW,ROW])
    def test_18_no_nonliteral_action(self):
        self.issue("事项与引用原句未逐字",rows=[["下发产品清单",*ROW[1:]]])
    def test_19_invalid_as_of(self):
        self.call(date="明天",error=True)
    def test_20_bad_utf8(self):
        self.call(note=b"\xff\xfe",error=True)
    def test_21_partial_columns(self):
        self.call(raw="事项,负责人,截止日,证据原句\n一项,角色",error=True)
    def test_22_no_drafts(self):
        self.call(rows=[],error=True)
    def test_23_no_overwrite(self):
        self.out.write_text("existing",encoding="utf-8")
        self.call(error=True)
        self.assertEqual(self.out.read_text(encoding="utf-8"),"existing")
    def test_24_html_escapes_note(self):
        t=LINE+' <样例 & 只读>'
        out=self.call(note=t,rows=[ROW[:3]+[t]],html=True)
        self.assertIn("&lt;样例 &amp; 只读&gt;",out)
        self.assertIn("不触发催办",out)
    def test_25_crlf(self):
        self.assertEqual(self.call(note="标题\r\n"+LINE+"\r\n")["rows"][0]["note_lines"],[2])
    def test_26_draft_size(self):
        self.call(raw=b"x"*(2*1024*1024+1),error=True)
    def test_27_if_present(self):
        t="如果通过审批，"+LINE
        self.issue("条件",note=t,rows=[ROW[:3]+[t]])
    def test_28_multiple_responsible(self):
        t=LINE+"负责人：模拟乙。"
        self.issue("未明确将",note=t,rows=[ROW[:3]+[t]])


if __name__=="__main__":
    unittest.main(verbosity=2)
