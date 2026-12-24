#!/usr/bin/env python3
"""User-entry acceptance tests on the final extracted WorkBuddy ZIP."""
import hashlib,json,os,re,stat,subprocess,sys,tempfile,unittest
from pathlib import Path,PurePosixPath
from zipfile import ZipFile

SLUG="subtitle-handoff-preflight"
ROOT=Path(__file__).resolve().parents[3]
ZIP=ROOT/"skills"/SLUG/(SLUG+"-1.1.0.zip")
SRT="1\n00:00:00,000 --> 00:00:02,000\nAccepted sample.\n"
VTT="WEBVTT\n\nmy-private-cue-id\n00:00.000 --> 00:02.000 align:start\nAccepted sample.\n"
REFS=("demo-localized.srt","demo-source.vtt","demo-with-issues.srt")


class Ship(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t=tempfile.TemporaryDirectory(prefix="subtitle-release-");cls.addClassCleanup(t.cleanup)
        cls.temp=Path(t.name)
        expect={"SKILL.md","release.json","scripts/preflight.py","references/scope.md",*("references/"+s for s in REFS)}
        with ZipFile(ZIP) as z:
            if set(z.namelist())!={SLUG+"/"+f for f in expect} or len(z.namelist())!=len(expect) or z.testzip() is not None:
                raise AssertionError("Incorrect release layout or CRC")
            for o in z.infolist():
                p=PurePosixPath(o.filename)
                assert not p.is_absolute() and ".." not in p.parts and not stat.S_ISLNK(o.external_attr>>16)
            z.extractall(cls.temp)
        cls.pkg=cls.temp/SLUG
        cls.cli=cls.pkg/"scripts"/"preflight.py"
        cls.ref=cls.pkg/"references"

    def setUp(self):
        self.d=self.temp/self._testMethodName;self.d.mkdir()
        self.out=self.d/"new-result";self.i=0

    def file(self,s=SRT,ext=".srt"):
        self.i+=1;p=self.d/(f"private-{self.i}"+ext);p.write_bytes(s.encode() if isinstance(s,str) else s);return p

    def run_cli(self,track=None,ref=None,extra=(),demo=False,out=None):
        c=[sys.executable,"-I","-B",str(self.cli),"--output-dir",str(out or self.out)]
        c+=["--demo"] if demo else ["--track",str(track or self.file())]
        if ref:c+=["--reference",str(ref)]
        return subprocess.run(c+list(extra),cwd=self.d,text=True,capture_output=True,timeout=20)

    def run_ok(self,*a,**k):
        p=self.run_cli(*a,**k)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(set(q.name for q in self.out.iterdir()),{"report.json","report.md"})
        d=json.loads((self.out/"report.json").read_bytes())
        self.assertEqual(json.loads(p.stdout)["overall"],d["overall"])
        self.assertNotIn(str(self.d),p.stdout+(self.out/"report.md").read_text(encoding="utf-8"))
        return d

    def qa(self,*a,**k):
        return self.run_ok(*a,**k)["tracks"][0]

    @staticmethod
    def codes(track):return {x["code"] for x in track["issues"]}

    def pair(self,a,b,extra=()):
        return self.run_ok(a,b,("--confirm-one-to-one",*extra))["comparison"]

    def test_01_metadata(self):
        a=json.loads((self.pkg/"release.json").read_bytes())
        b=(self.pkg/"SKILL.md").read_text().split("---\n")[1]
        self.assertEqual(a["version"],"1.1.0");self.assertEqual(a["name"],SLUG)
        self.assertIn("display_name: 字幕交付预检",b);self.assertIn("description_zh:",b);self.assertIn("examples_zh:",b)
        self.assertNotIn("allowed-tools",b)

    def test_41_layout_two_cues_do_not_share_seen_settings(self):
        v="WEBVTT\n\n00:00.000 --> 00:01.000 align:end size:099.99%\nA\n\n00:01.000 --> 00:02.000 align:start size:0100.000%\nB\n"
        t=self.qa(self.file(v,".vtt"));self.assertEqual(t["state"],"no_indicators");self.assertEqual(t["cue_count"],2)

    def test_42_layout_multiple_settings_do_not_leak_values(self):
        v=VTT.replace("align:start","align:PRIVATE_SETTING_19\talign:bad size:101%")
        t=self.qa(self.file(v,".vtt"));q=t["issues"]
        self.assertEqual(sorted((x["code"],x["setting"]) for x in q),[("vtt_basic_layout_duplicate","align"),("vtt_basic_layout_value","align"),("vtt_basic_layout_value","size")])
        self.assertTrue(all((x["line"],x["cue"],x["severity"])==(4,1,"review") for x in q))
        self.assertTrue(t["structural_complete"])
        self.assertNotIn("PRIVATE_SETTING_19", (self.out/"report.json").read_text()+(self.out/"report.md").read_text())

    def test_43_extreme_percentage_exact_no_float_rounding(self):
        val="100."+"0"*6000+"1%"
        t=self.qa(self.file(VTT.replace("align:start","size:"+val)," .vtt".strip()))
        self.assertEqual([x["code"] for x in t["issues"]],["vtt_basic_layout_value"])

    def test_44_controls_do_not_parse_layout_in_note_text_or_srt(self):
        v=VTT.replace("WEBVTT\n\n","WEBVTT\n\nNOTE align:middle\nsize:101%\n\n").replace("Accepted sample.","vertical:tb")
        t=self.qa(self.file(v,".vtt"));self.assertFalse(self.codes(t))

    def test_45_srt_timing_tails_remain_srt_not_vtt(self):
        v=SRT.replace("02,000","02,000 align:middle");t=self.qa(self.file(v))
        self.assertEqual(self.codes(t),{"srt_extra_timing"})

    def test_46_out_of_scope_layout_not_claimed_as_error(self):
        v=VTT.replace("align:start","line:-1 position:50%,line-left region:demo x-example:PRIVATE_EXTENSION")
        t=self.qa(self.file(v,".vtt"));self.assertEqual(t["state"],"no_indicators")

    def test_47_layout_warning_keeps_confirmed_timing_pairs(self):
        a=self.file(VTT.replace("align:start","vertical:tb"),".vtt");b=self.file(VTT,".vtt")
        self.assertEqual(self.pair(a,b)["state"],"within_tolerance")

    def test_48_builtin_percent_not_scientific_or_unicode(self):
        v=VTT.replace("align:start","size:２% align:center vertical:lr")
        t=self.qa(self.file(v,".vtt"));self.assertEqual(self.codes(t),{"vtt_basic_layout_value"})

    def test_02_demo_exact_380_both_edges(self):
        r=self.run_ok(demo=True);p=r["comparison"]
        self.assertEqual(r["overall"],"review")
        self.assertEqual(p["state"],"uniform_shift_candidate")
        self.assertEqual((p["pairs"],p["outside_tolerance"],p["median_edge_delta_ms"]),(3,3,380))
        self.assertEqual([q["target_line"] for q in p["locations"]],[2,6,10])
        self.assertTrue(all(q["start_delta_ms"]==q["end_delta_ms"]==380 for q in p["locations"]))

    def test_03_problem_fixture(self):
        t=self.qa(self.ref/REFS[2],extra=("--duration-ms","8000"));c=self.codes(t)
        self.assertTrue({"overlap_review","beyond_media","end_not_after_start","fast_reading","wide_line"}<=c)
        self.assertEqual(t["state"],"needs_fix");self.assertFalse(t["structural_complete"])

    def test_04_srt_crlf_bom(self):
        p=self.file(b"\xef\xbb\xbf"+SRT.replace("\n","\r\n").encode())
        t=self.qa(p)
        self.assertEqual(t["state"],"no_indicators");self.assertEqual(t["cue_count"],1)
        self.assertEqual(t["sha256"],hashlib.sha256(p.read_bytes()).hexdigest())

    def test_05_vtt_id_settings_and_hh_format(self):
        t=self.qa(self.file(VTT.replace("00:00.000","01:00:00.000").replace("00:02.000","01:00:02.000"),".vtt"))
        self.assertEqual(t["last_end_ms"],3602000)
        self.assertFalse(self.codes(t))

    def test_06_ignores_note_and_flags_style_without_reading_it(self):
        b="WEBVTT\n\nNOTE do not print\nplain private\n\nSTYLE\n::cue { color: green }\n\n"
        x=self.qa(self.file(VTT.replace("WEBVTT\n\n",b),".vtt"))
        self.assertEqual(x["cue_count"],1);self.assertIn("vtt_layout_not_checked",self.codes(x))
        self.assertNotIn("plain private",(self.out/"report.md").read_text())

    def test_07_timing_must_have_valid_minutes_and_seconds(self):
        t=self.qa(self.file(SRT.replace("00:00:02,000","00:00:60,000")))
        self.assertTrue({"bad_time","no_cues"}<=self.codes(t));self.assertEqual(t["cue_count"],0)

    def test_08_srt_comma_and_vtt_dot_not_interchangeable(self):
        p=self.file(VTT.replace("02.000","02,000"),".vtt")
        self.assertIn("bad_time",self.codes(self.qa(p)))

    def test_09_vtt_requires_head_and_boundary(self):
        p=self.file(VTT.replace("WEBVTT\n\n","WEBVTT\n"),".vtt")
        self.assertIn("webvtt_header",self.codes(self.qa(p)))

    def test_10_missing_vtt_signature(self):
        self.assertIn("webvtt_header",self.codes(self.qa(self.file(VTT.replace("WEBVTT","VTT"),".vtt"))))

    def test_11_bad_utf8_without_guessed_conversion(self):
        f=self.file(SRT.encode()+b"\xff")
        t=self.qa(f);self.assertIn("invalid_utf8",self.codes(t))
        self.assertEqual(t["sha256"],hashlib.sha256(f.read_bytes()).hexdigest())

    def test_12_reject_control(self):
        self.assertIn("invalid_control",self.codes(self.qa(self.file(SRT+"\x00"))))

    def test_13_source_file_does_not_get_modified_and_no_private_content(self):
        s=VTT.replace("Accepted sample.","<v HiddenFace>secret-subtitle https://example.invalid/pixel")
        p=self.file(s,".vtt");raw=p.read_bytes();t=self.qa(p)
        z="".join(x.read_text(encoding="utf-8") for x in self.out.iterdir())
        for secret in ("secret-subtitle","HiddenFace","example.invalid","my-private-cue-id","private-1.vtt"):
            self.assertNotIn(secret,z)
        self.assertEqual(p.read_bytes(),raw)
        self.assertEqual(t["sha256"],hashlib.sha256(raw).hexdigest())

    def test_14_beyond_duration_exact_boundary(self):
        t=self.qa(self.file(SRT),extra=("--duration-ms","2000"))
        self.assertNotIn("beyond_media",self.codes(t))

    def test_15_media_duration_is_never_guessed(self):
        t=self.qa(self.file(SRT.replace("00:00:02,000","02:00:59,999")))
        self.assertNotIn("beyond_media",self.codes(t));self.assertEqual(t["last_end_ms"],7259999)

    def test_16_hls_map_suppresses_absolute_media_and_pair_checks(self):
        p=self.file(VTT.replace("WEBVTT\n\n","WEBVTT\nX-TIMESTAMP-MAP=LOCAL:00:00:00.000,MPEGTS:90000\n\n"),".vtt")
        out=self.run_ok(p,self.file(),("--confirm-one-to-one","--duration-ms","1000"))
        self.assertIn("external_timebase",self.codes(out["tracks"][0]))
        self.assertNotIn("beyond_media",self.codes(out["tracks"][0]))
        self.assertEqual(out["comparison"]["state"],"external_clock")

    def test_17_valid_overlap_is_review_not_a_format_failure(self):
        a=VTT+"\n00:01.500 --> 00:03.000\nSecond speaker.\n"
        t=self.qa(self.file(a,".vtt"))
        self.assertIn("overlap_review",self.codes(t));self.assertEqual(t["state"],"review")
        self.assertTrue(t["structural_complete"])

    def test_18_nested_overlap_compares_against_long_active_parent(self):
        a="""1
00:00:00,000 --> 00:00:10,000
Outer.

2
00:00:01,000 --> 00:00:02,000
Inner.

3
00:00:04,000 --> 00:00:05,000
Later.
"""
        findings=[p for p in self.qa(self.file(a))["issues"] if p["code"]=="overlap_review"]
        self.assertEqual([(x["cue"],x["other_cue"],x["overlap_ms"]) for x in findings],[(2,1,1000),(3,1,1000)])

    def test_19_out_of_order_webvtt(self):
        a=VTT.replace("00:00.000","00:00.500")+"\n00:00.200 --> 00:01.000\nEarlier.\n"
        t=self.qa(self.file(a,".vtt"));self.assertIn("vtt_start_out_of_order",self.codes(t))
        self.assertFalse(t["structural_complete"]);self.assertEqual(t["state"],"needs_fix")

    def test_20_empty_tags_do_not_count_as_text(self):
        a=VTT.replace("Accepted sample.","<i>&nbsp;</i>")
        self.assertIn("empty_text",self.codes(self.qa(self.file(a,".vtt"))))

    def test_21_gap_opt_in_only(self):
        p=self.file(SRT+"\n2\n00:00:08,000 --> 00:00:09,000\nHi.\n")
        t=self.qa(p,extra=("--gap-review-ms","1000"))
        a=next(x for x in t["issues"] if x["code"]=="gap_review")
        self.assertEqual(a["gap_ms"],6000)

    def test_22_readability_east_asian_and_combining(self):
        p=self.file(SRT.replace("Accepted sample.","汉字e\u0301"))
        t=self.qa(p,extra=("--line-cells","4","--max-cps","1"))
        w=next(x for x in t["issues"] if x["code"]=="wide_line")
        self.assertEqual(w["estimated_cells"],5);self.assertIn("fast_reading",self.codes(t))

    def test_23_more_than_two_visible_lines(self):
        p=self.file(SRT.replace("Accepted sample.","One.\nTwo.\nThree."))
        self.assertIn("many_lines",self.codes(self.qa(p)))

    def test_24_same_number_is_not_evidence_of_pairing(self):
        p=self.file(SRT)
        r=self.run_ok(p,self.file(SRT))["comparison"]
        self.assertEqual(r["state"],"not_confirmed")
        self.assertNotIn("median_edge_delta_ms",r)

    def test_25_different_segmentation_length_stops_comparison(self):
        two=SRT+"\n2\n00:00:03,000 --> 00:00:04,000\nOther.\n"
        r=self.pair(self.file(two),self.file())
        self.assertEqual(r["state"],"different_cue_count")
        self.assertEqual((r["target_count"],r["reference_count"]),(2,1))

    def test_26_bad_cue_does_not_silently_compare_remaining(self):
        two=SRT+"\n2\n00:10,000 --> 00:20,000\nWrong dialect.\n"
        r=self.pair(self.file(two),self.file());self.assertEqual(r["state"],"incomplete_track")

    def test_27_exact_tolerance_is_not_drift(self):
        p=self.file(SRT.replace("02,000","02,100"))
        r=self.pair(p,self.file())
        self.assertEqual((r["state"],r["outside_tolerance"]),("within_tolerance",0))

    def test_28_differences_at_one_edge_are_not_uniform(self):
        x=(self.ref/REFS[0]).read_text().replace("06,880","07,400")
        r=self.pair(self.file(x),self.ref/REFS[1])
        self.assertEqual(r["state"],"variable_offset");self.assertEqual(r["max_edge_delta_ms"],900)

    def test_29_two_edges_one_pair_does_not_claim_fixed_drift(self):
        p=self.file(SRT.replace("02,000","02,400"))
        r=self.pair(p,self.file())
        self.assertEqual(r["state"],"few_pairs")

    def test_30_signed_reference_later_direction(self):
        r=self.pair(self.ref/REFS[1],self.ref/REFS[0])
        self.assertEqual(r["median_edge_delta_ms"],-380);self.assertEqual(r["state"],"uniform_shift_candidate")

    def test_31_bad_input_path_does_not_open_target(self):
        f=self.file(ext=".ass")
        a=self.qa(f);self.assertEqual(a["state"],"needs_fix");self.assertIn("unsupported_extension",self.codes(a))
        self.assertIsNone(a["sha256"])

    def test_32_symlink_not_read(self):
        p=self.file();f=self.d/"link.srt"
        try:f.symlink_to(p)
        except OSError:self.skipTest("Host does not allow symlink tests")
        t=self.qa(f);self.assertIn("input_unreadable",self.codes(t));self.assertIsNone(t["sha256"])

    def test_33_exceeds_size_limit(self):
        p=self.file()
        with p.open("wb") as f:f.truncate(2*1024*1024+1)
        self.assertIn("input_too_large",self.codes(self.qa(p)))

    def test_34_relative_or_existing_output_no_overwrite(self):
        q=self.run_cli(out=Path("relative"));self.assertEqual(q.returncode,2)
        self.out.mkdir();p=self.out/"report.json";p.write_text("keep")
        q=self.run_cli();self.assertEqual(q.returncode,2);self.assertEqual(p.read_text(),"keep")

    def test_35_permission_only_new_reports(self):
        self.run_ok(demo=True)
        if os.name=="posix":
            self.assertEqual(stat.S_IMODE(self.out.stat().st_mode),0o700)
            self.assertTrue(all(stat.S_IMODE(x.stat().st_mode)==0o600 for x in self.out.iterdir()))

    def test_36_duplicate_numbers_and_blank_separator_checked(self):
        s=SRT+"\n"+SRT.replace("Accepted sample.","Private")+"00:00:03,000 --> 00:00:03,500\nNo separator.\n"
        t=self.qa(self.file(s));self.assertFalse(t["structural_complete"])
        self.assertTrue({"srt_repeat_number","possible_missing_separator"}<=self.codes(t))

    def test_37_overlapping_adjacent_boundary_is_not_reported_as_overlap(self):
        p=self.file(SRT+"\n2\n00:00:02,000 --> 00:00:03,000\nOK.\n")
        self.assertNotIn("overlap_review",self.codes(self.qa(p)))

    def test_38_time_range_nonpositive(self):
        p=self.file(SRT.replace("02,000","00,000"))
        a=self.qa(p);self.assertIn("end_not_after_start",self.codes(a))

    def test_39_unsupported_extra_permission_no_work(self):
        p=self.run_cli(extra=("--upload",))
        self.assertEqual(p.returncode,2);self.assertFalse(self.out.exists())

    def test_40_no_gap_warning_for_arbitrary_pause_by_default(self):
        p=self.file(SRT+"\n2\n00:00:08,000 --> 00:00:09,000\nHi.\n")
        self.assertNotIn("gap_review",self.codes(self.qa(p)))


if __name__=="__main__":
    unittest.main(verbosity=2)
