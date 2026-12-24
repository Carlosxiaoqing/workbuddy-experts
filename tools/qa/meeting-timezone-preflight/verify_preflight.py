#!/usr/bin/env python3
"""Validate the exact WorkBuddy ZIP, then run its packaged entry on synthetic drafts."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[3]
QA=Path(__file__).resolve().parent
SLUG="meeting-timezone-preflight"
ARCHIVE=ROOT/"skills"/SLUG/(SLUG+"-1.0.0.zip")
MEMBERS={SLUG+"/"+n for n in ("SKILL.md","release.json","scripts/preflight.py",
                           "references/demo.json","references/schema.md","references/requirements.txt")}


def mock_case(start="2026-12-24T09:30",zone="Asia/Shanghai",duration=60,views=None,**extra):
    return dict(source_zone=zone,local_start=start,duration_minutes=duration,
                views=[{"zone":"Etc/UTC"}] if views is None else views,**extra)


def w(start="09:00",end="18:00",days=None):
    return {"days":[1,2,3,4,5] if days is None else days,"from":start,"to":end}


class ReleasedPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=TemporaryDirectory(prefix="timezone-final-")
        cls.addClassCleanup(cls.tmp.cleanup)
        folder=Path(cls.tmp.name).resolve()
        with ZipFile(ARCHIVE) as z:
            n=z.namelist()
            if len(n)!=len(MEMBERS) or set(n)!=MEMBERS or z.testzip() is not None:
                raise AssertionError("Final ZIP layout or CRC differs")
            for p in n:
                f=folder/p
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_bytes(z.read(p))
        cls.pkg=folder/SLUG
        cls.entry=cls.pkg/"scripts/preflight.py"

    def setUp(self):
        self.case_dir=TemporaryDirectory(dir=self.tmp.name,prefix="case-")
        self.addCleanup(self.case_dir.cleanup)
        self.work=Path(self.case_dir.name).resolve()
        self.plan=self.work/"SYNTHETIC-NEVER-ECHO.json"
        self.out=self.work/"output"

    def cli(self,*args):
        return subprocess.run([sys.executable,"-I","-B",str(self.entry),*map(str,args)],cwd=self.work,
                              capture_output=True,text=True,encoding="utf-8",timeout=12)

    def report(self, data=None, path=None, demo=False):
        if not demo and path is None:
            self.plan.write_bytes(data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False).encode())
            path=self.plan
        r=self.cli(*(["--demo"] if demo else ["--plan",path]),"--output-dir",self.out)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(r.stderr,"")
        txt=(self.out/"report.md").read_text(encoding="utf-8")
        js=(self.out/"report.json").read_text(encoding="utf-8")
        for p in ("SYNTHETIC-NEVER-ECHO",str(self.work),"example.invalid"):
            self.assertNotIn(p,txt+js+r.stdout+r.stderr)
        self.assertEqual(set(json.loads(r.stdout)),{"states","input_checked"})
        return json.loads(js),txt

    def cases(self,*c):
        return self.report({"schema":1,"cases":list(c)})[0]["cases"]

    def one(self,**kwargs):
        return self.cases(mock_case(**kwargs))[0]

    def bad(self,data,code):
        r,_=self.report(data)
        self.assertEqual(r["input_issue"],code)
        self.assertEqual(r["cases"],[])

    def test_manifest_and_bundled_sample(self):
        m=json.loads((self.pkg/"release.json").read_text(encoding="utf-8"))
        self.assertEqual((m["name"],m["version"],m["displayName"]["zh"]),(SLUG,"1.0.0","跨时区会议时间核对"))
        self.assertEqual((self.pkg/"references/demo.json").read_bytes(),(QA/"samples/demo.json").read_bytes())
        self.assertIn("tzdata==2026.6",(self.pkg/"references/requirements.txt").read_text())

    def test_golden_pair(self):
        self.report(demo=True)
        for p in ("report.json","report.md"):
            self.assertEqual((self.out/p).read_bytes(),(QA/"expected"/p).read_bytes())

    def test_demo_exact_results_and_data_version(self):
        r,m=self.report(demo=True); a,b,c,d=r["cases"]
        self.assertEqual((r["tzdata"],r["tzdb"]),("2026.6","2026f"))
        self.assertEqual([x["state"] for x in [a,b,c,d]],["review","ambiguous","resolved","nonexistent"])
        la,sg=a["views"]
        self.assertEqual((la["local_start"],la["outside_minutes"],la["claim_state"]),
                         ("2026-12-23T17:30-08:00",30,"mismatch"))
        self.assertEqual((sg["local_start"],sg["work_state"]),("2026-12-24T09:30+08:00","inside"))
        self.assertEqual(b["utc_options"],["2026-11-01T05:30Z","2026-11-01T06:30Z"])
        self.assertNotIn("utc_start",b)
        self.assertEqual(c["utc_start"],"2026-11-01T06:30Z")
        self.assertEqual(d["utc_options"],[])
        self.assertIn("不查询忙闲",m)

    def test_evening_on_previous_day(self):
        a=self.one(views=[{"zone":"America/Los_Angeles"}])["views"][0]
        self.assertEqual((a["start_day_delta"],a["local_start"]),(-1,"2026-12-23T17:30-08:00"))

    def test_date_line_two_date_delta(self):
        a=self.one(start="2026-12-24T00:15",zone="Pacific/Kiritimati",views=[{"zone":"Pacific/Pago_Pago"}])
        self.assertEqual(a["utc_start"],"2026-12-23T10:15Z")
        self.assertEqual((a["views"][0]["start_day_delta"],a["views"][0]["local_start"]),(-2,"2026-12-22T23:15-11:00"))

    def test_next_day_by_quarter_hour_zone(self):
        a=self.one(start="2026-12-24T20:30",zone="Etc/UTC",views=[{"zone":"Asia/Kathmandu"}])["views"][0]
        self.assertEqual((a["start_day_delta"],a["local_start"]),(1,"2026-12-25T02:15+05:45"))

    def test_unique_show_utc_duration(self):
        a=self.one(duration=125)
        self.assertEqual((a["utc_start"],a["utc_end"]),("2026-12-24T01:30Z","2026-12-24T03:35Z"))
        self.assertEqual(len(a["utc_options"]),1)

    def test_nonexistent_spring_does_not_guess(self):
        a=self.one(start="2026-03-08T02:15",zone="America/New_York",fold_choice="earlier")
        self.assertEqual(a["state"],"nonexistent")
        self.assertNotIn("utc_start",a)
        self.assertEqual(a["views"],[])

    def test_skipped_entire_civil_day(self):
        a=self.one(start="2011-12-30T08:00",zone="Pacific/Apia")
        self.assertEqual(a["state"],"nonexistent")
        self.assertNotIn("utc_start",a)

    def test_lord_howe_half_hour_fold(self):
        a=self.one(start="2026-04-05T01:45",zone="Australia/Lord_Howe")
        self.assertEqual(a["state"],"ambiguous")
        self.assertEqual(a["utc_options"],["2026-04-04T14:45Z","2026-04-04T15:15Z"])

    def test_new_york_fold_earlier_vs_later(self):
        values=[mock_case(start="2026-11-01T01:30",zone="America/New_York",fold_choice=f)
                for f in ("earlier","later")]
        a,b=self.cases(*values)
        self.assertEqual((a["utc_start"],b["utc_start"]),("2026-11-01T05:30Z","2026-11-01T06:30Z"))
        self.assertEqual((a["source_zoned_start"],b["source_zoned_start"]),
                          ("2026-11-01T01:30-04:00","2026-11-01T01:30-05:00"))

    def test_unneeded_fold_not_accepted(self):
        a=self.one(fold_choice="earlier")
        self.assertEqual((a["state"],a["issue"]),("invalid","redundant_choice"))
        self.assertNotIn("utc_start",a)

    def test_unknown_choice_refused(self):
        self.assertEqual(self.one(fold_choice="first")["issue"],"invalid_choice")

    def test_endpoints_inside_can_still_hit_dst_window_gap(self):
        a=self.one(start="2026-11-01T01:30",zone="America/New_York",fold_choice="earlier",
                   views=[{"zone":"America/New_York","window":w("01:30","02:30",[7])}])["views"][0]
        self.assertEqual((a["local_start"],a["local_end"]),
                         ("2026-11-01T01:30-04:00","2026-11-01T01:30-05:00"))
        self.assertEqual(a["outside_minutes"],30)
        self.assertTrue(a["offset_changes"])

    def test_spring_skips_wall_minutes_not_elapsed_duration(self):
        a=self.one(start="2026-03-08T01:55",zone="America/New_York",duration=10,
                   views=[{"zone":"America/New_York","window":w("01:45","03:15",[7])}])["views"][0]
        self.assertEqual((a["local_end"],a["outside_minutes"],a["offset_changes"]),("2026-03-08T03:05-04:00",0,True))

    def test_claim_fold_without_offset(self):
        a=self.one(start="2026-11-01T05:30",zone="Etc/UTC",
                   views=[{"zone":"America/New_York","expected":{"local_start":"2026-11-01T01:30"}}])
        self.assertEqual((a["state"],a["views"][0]["claim_state"]),("review","offset_needed"))

    def test_claim_precise_fold_wrong_offset(self):
        a=self.one(start="2026-11-01T05:30",zone="Etc/UTC",
                   views=[{"zone":"America/New_York","expected":{"local_start":"2026-11-01T01:30","utc_offset":"-05:00"}}])
        self.assertEqual(a["views"][0]["claim_state"],"mismatch")

    def test_claim_precise_fold_right_offset(self):
        a=self.one(start="2026-11-01T05:30",zone="Etc/UTC",
                   views=[{"zone":"America/New_York","expected":{"local_start":"2026-11-01T01:30","utc_offset":"-04:00"}}])
        self.assertEqual(a["views"][0]["claim_state"],"matches")

    def test_absent_optional_info_is_not_verified(self):
        v=self.one()["views"][0]
        self.assertEqual((v["work_state"],v["outside_minutes"],v["claim_state"]),("not_provided",None,"not_provided"))

    def test_exact_end_at_closing_not_outside(self):
        v=self.one(start="2026-12-24T17:30",zone="Etc/UTC",duration=30,
                   views=[{"zone":"Etc/UTC","window":w()}])["views"][0]
        self.assertEqual((v["work_state"],v["outside_minutes"]),("inside",0))

    def test_exact_opening_and_one_early_minute(self):
        a,b=self.cases(*(mock_case(start=f"2026-12-24T{s}",zone="Etc/UTC",duration=2,
                       views=[{"zone":"Etc/UTC","window":w()}]) for s in ("08:59","09:00")))
        self.assertEqual([v["views"][0]["outside_minutes"] for v in (a,b)],[1,0])

    def test_end_at_midnight_not_next_day_occupancy(self):
        v=self.one(start="2026-12-24T23:30",zone="Etc/UTC",duration=30,
                   views=[{"zone":"Etc/UTC","window":w("22:00","24:00",[4])}])["views"][0]
        self.assertTrue(v["end_date_differs"])
        self.assertEqual((v["outside_minutes"],v["local_end"]),(0,"2026-12-25T00:00+00:00"))

    def test_cross_date_counts_weekday_boundary(self):
        v=self.one(start="2026-12-24T23:55",zone="Etc/UTC",duration=10,
                   views=[{"zone":"Etc/UTC","window":w("00:00","24:00",[5])}])["views"][0]
        self.assertEqual(v["outside_minutes"],5)

    def test_weekend_does_not_assume_available(self):
        v=self.one(start="2026-12-26T09:00",zone="Etc/UTC",duration=5,
                   views=[{"zone":"Etc/UTC","window":w()}])["views"][0]
        self.assertEqual(v["outside_minutes"],5)

    def test_overnight_window_not_guessed(self):
        v=self.one(views=[{"zone":"Etc/UTC","window":w("22:00","04:00")}])["views"][0]
        self.assertEqual(v["issue"],"invalid_work_window")

    def test_duplicate_working_day_invalid(self):
        v=self.one(views=[{"zone":"Etc/UTC","window":w(days=[1,1])}])["views"][0]
        self.assertEqual(v["issue"],"invalid_work_window")

    def test_zone_abbreviation_not_inferred(self):
        self.assertEqual(self.one(zone="CST")["issue"],"invalid_zone")

    def test_unknown_zone_row_can_contain_invalid_paths_without_echo(self):
        a=self.one(views=[{"zone":"America/../SYNTHETIC-NEVER-ECHO"},{"zone":"Asia/Seoul"}])
        self.assertEqual((a["state"],a["views"][0]["issue"],a["views"][1]["state"]),("review","invalid_zone","converted"))

    def test_bad_zone_file_is_invalid(self):
        self.assertEqual(self.one(zone="Asia/NoSuchZone")["issue"],"invalid_zone")

    def test_validate_date_and_bounds_without_inference(self):
        vals=("2026-02-29T08:00","1999-12-31T23:59","2101-01-01T00:00","2026-12-24T09:30:00","2026-12-24T09:30+08:00")
        self.assertEqual([a["issue"] for a in self.cases(*(mock_case(start=x) for x in vals))],
                         ["invalid_local"]*len(vals))

    def test_boolean_and_fractional_duration_not_valid(self):
        vals=(True,0,721,45.0)
        self.assertEqual([a["issue"] for a in self.cases(*(mock_case(duration=x) for x in vals))],
                         ["invalid_duration"]*len(vals))

    def test_duration_limit_inclusive(self):
        a=self.one(start="2026-12-24T00:00",zone="Etc/UTC",duration=720)
        self.assertEqual(a["utc_end"],"2026-12-24T12:00Z")

    def test_invalid_claim_offset(self):
        a=self.one(views=[{"zone":"Etc/UTC","expected":{"local_start":"2026-12-24T01:30","utc_offset":"+14:01"}}])
        self.assertEqual(a["views"][0]["issue"],"invalid_expected_offset")

    def test_max_views(self):
        a,b=self.cases(mock_case(views=[{"zone":"Etc/UTC"}]*12),
                       mock_case(views=[{"zone":"Etc/UTC"}]*13))
        self.assertEqual((len(a["views"]),b["issue"]),(12,"invalid_views"))

    def test_empty_views_not_filled_by_system_zone(self):
        self.assertEqual(self.one(views=[])["issue"],"invalid_views")

    def test_duplicate_key_json_invalid(self):
        self.bad(b'{"schema":1,"cases":[],"cases":[{}]}',"duplicate_key")

    def test_nonstandard_json_numeric_rejected(self):
        self.bad(b'{"schema":1,"cases":[{"duration_minutes":NaN}]}',"bad_json")

    def test_invalid_utf8(self):
        self.bad(b'\x80',"bad_json")

    def test_valid_utf8_bom(self):
        r,_=self.report(b"\xef\xbb\xbf"+json.dumps({"schema":1,"cases":[mock_case()]}).encode())
        self.assertEqual(r["cases"][0]["state"],"resolved")

    def test_fails_on_big_input(self):
        self.bad(b" "*131073,"input_too_large")

    def test_exact_input_size_accepted(self):
        b=json.dumps({"schema":1,"cases":[mock_case()]}).encode()
        r,_=self.report(b+b" "*(131072-len(b)))
        self.assertIsNone(r["input_issue"])

    def test_case_bounds(self):
        self.bad({"schema":1,"cases":[mock_case()]*13},"bad_schema")

    def test_case_12_usable(self):
        d=self.cases(*([mock_case()]*12))
        self.assertEqual([x["id"] for x in d],[f"M{x:02}" for x in range(1,13)])

    def test_unexpected_private_name_field_is_not_echoed(self):
        a,b=self.cases(mock_case(meeting_title="SYNTHETIC-NEVER-ECHO @example.invalid"),
                       mock_case())
        self.assertEqual((a["issue"],b["state"]),("invalid_fields","resolved"))

    def test_no_input_write_and_no_ics(self):
        source=json.dumps({"schema":1,"cases":[mock_case()]}).encode()
        self.plan.write_bytes(source)
        self.report(path=self.plan)
        self.assertEqual(self.plan.read_bytes(),source)
        self.assertEqual({p.name for p in self.out.iterdir()},{"report.md","report.json"})

    def test_symlink_input_not_followed(self):
        real=self.work/"actual.json"
        real.write_text(json.dumps({"schema":1,"cases":[mock_case()]}))
        try:self.plan.symlink_to(real)
        except OSError:self.skipTest("symlinks unavailable")
        self.assertEqual(self.report(path=self.plan)[0]["input_issue"],"bad_input_path")

    def test_relative_input_not_followed(self):
        self.plan.write_text(json.dumps({"schema":1,"cases":[mock_case()]}))
        self.assertEqual(self.report(path=self.plan.name)[0]["input_issue"],"bad_input_path")

    def test_existing_output_refused(self):
        self.out.mkdir();p=self.out/"report.md";p.write_text("unchanged")
        q=self.cli("--demo","--output-dir",self.out)
        self.assertNotEqual(q.returncode,0)
        self.assertEqual(p.read_text(),"unchanged")

    @unittest.skipUnless(os.name=="posix","POSIX permissions only")
    def test_reports_private_permissions(self):
        self.report(demo=True)
        self.assertTrue(all(stat.S_IMODE(p.stat().st_mode)&0o077==0 for p in [self.out,*self.out.iterdir()]))

    def test_entire_packaged_cli_runs_with_network_denied(self):
        c="""import runpy,sys
entry,out=sys.argv[1:]
def hook(event,args):
    if event.startswith("socket.") or event=="subprocess.Popen": raise SystemExit(72)
sys.addaudithook(hook)
sys.argv=[entry,"--demo","--output-dir",out]
runpy.run_path(entry,run_name="__main__")
"""
        q=subprocess.run([sys.executable,"-I","-B","-c",c,str(self.entry),str(self.out)],
                         cwd=self.work,capture_output=True,text=True,encoding="utf-8",timeout=12)
        self.assertEqual(q.returncode,0,q.stderr)
        self.assertEqual((self.out/"report.json").read_bytes(),(QA/"expected/report.json").read_bytes())


    def test_missing_dependency_does_not_fall_back_to_system_tz(self):
        q=subprocess.run([sys.executable,"-I","-S","-B",str(self.entry),"--demo","--output-dir",str(self.out)],
                         cwd=self.work,capture_output=True,text=True,encoding="utf-8",timeout=12)
        self.assertEqual(q.returncode,0,q.stderr)
        actual=json.loads((self.out/"report.json").read_text(encoding="utf-8"))
        self.assertEqual((actual["input_issue"],actual["tzdb"],actual["cases"]),("missing_tzdata",None,[]))

    def test_independent_utc_interval_arithmetic(self):
        # Compare with interval intersection, not the runtime's per-minute loop.
        cases=[]; expected=[]
        for i in range(12):
            minute=480+i*51; span=45+i*9
            text=f"2026-12-24T{minute//60:02d}:{minute%60:02d}"
            inside=max(0,min(18*60,minute+span)-max(9*60,minute))
            expected.append(span-inside)
            cases.append(mock_case(start=text,zone="Etc/UTC",duration=span,
                                   views=[{"zone":"Etc/UTC","window":w()}]))
        self.assertEqual([r["views"][0]["outside_minutes"] for r in self.cases(*cases)],expected)


if __name__=="__main__":
    unittest.main(verbosity=2)
