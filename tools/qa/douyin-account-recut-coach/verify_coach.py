#!/usr/bin/env python3
"""Test the actual shipped, extracted WorkBuddy expert without network or real accounts."""
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

SLUG="douyin-account-recut-coach"
ROOT=Path(__file__).resolve().parents[3]
RELEASE=ROOT/"experts"/SLUG/(SLUG+"-1.0.0.zip")
PREFIX="skills/douyin-review-core/"


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp=tempfile.TemporaryDirectory(prefix="workbuddy-douyin-qa-")
        cls.addClassCleanup(temp.cleanup); cls.base=Path(temp.name)
        with ZipFile(RELEASE) as z:
            names=z.namelist()
            expected={"README.md",".codebuddy-plugin/plugin.json","agents/"+SLUG+".md","avatars/expert.png",
                      PREFIX+"SKILL.md",PREFIX+"scripts/analyze.py",PREFIX+"references/formats.md",
                      *[PREFIX+"references/"+n for n in ("demo-01.json","demo-02.json","demo-retest.json","official-shape-demo.json")]}
            if set(names)!={SLUG+"/"+x for x in expected} or len(names)!=len(expected) or z.testzip() is not None:
                raise AssertionError("Wrong archive manifest or bad CRC")
            for f in z.infolist():
                p=PurePosixPath(f.filename)
                if p.is_absolute() or ".." in p.parts or stat.S_ISLNK(f.external_attr>>16):
                    raise AssertionError("Unexpected path in trusted package")
            z.extractall(cls.base)
        cls.pkg=cls.base/SLUG
        cls.reference=cls.pkg/PREFIX/"references"
        cls.entry=cls.pkg/PREFIX/"scripts"/"analyze.py"
        cls.fixtures={p.name:json.loads(p.read_bytes()) for p in cls.reference.glob("*.json")}

    def setUp(self):
        self.dir=self.base/self._testMethodName;self.dir.mkdir()
        self.a=copy.deepcopy(self.fixtures["demo-01.json"])
        self.b=copy.deepcopy(self.fixtures["demo-02.json"])
        self.request=copy.deepcopy(self.fixtures["demo-retest.json"])
        self.official=copy.deepcopy(self.fixtures["official-shape-demo.json"])
        self.out=self.dir/"out"

    def call(self,*docs,extra=(),ok=True,demo=False,out=None,request=None):
        cmd=[sys.executable,"-I","-B",str(self.entry)]
        dest=self.out if out is None else out
        if demo:cmd+=["--demo"]
        else:
            for i,d in enumerate(docs or (self.a,self.b)):
                p=self.dir/f"data-{i}.json"
                if isinstance(d,bytes):p.write_bytes(d)
                else:p.write_text(json.dumps(d,ensure_ascii=False),encoding="utf-8")
                cmd+=["--batch",str(p)]
        if request:
            p=self.dir/"retest.json";p.write_text(json.dumps(request),encoding="utf-8")
            cmd+=["--retest",str(p)]
        cmd+=["--output-dir",str(dest),*extra]
        result=subprocess.run(cmd,cwd=self.dir,text=True,capture_output=True,timeout=25)
        if not ok:return result
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertNotIn(str(self.dir),result.stdout)
        self.assertEqual(set(p.name for p in dest.iterdir()),{"account-report.md","evidence.json","resume.json"})
        return json.loads((dest/"evidence.json").read_bytes())

    def reject(self,pattern,*docs,**kw):
        r=self.call(*docs,ok=False,**kw)
        self.assertEqual(r.returncode,2,r.stderr);self.assertRegex(r.stderr,pattern)
        self.assertNotIn("Traceback",r.stderr);self.assertFalse(self.out.exists())
        return r

    def by(self,rec,vid):
        return next(q for q in rec["videos"] if q["video"]["id"]==vid)

    def ms(self,rec,vid):
        return self.by(rec,vid)["snapshots"][0]

    def test_01_package_shape_and_metadata(self):
        m=json.loads((self.pkg/".codebuddy-plugin/plugin.json").read_bytes())
        self.assertEqual((m["expertType"],m["agentName"],m["categoryId"]),("agent",SLUG,"06-ContentCreative"))
        self.assertNotIn("dependencies",m)
        self.assertTrue((self.pkg/m["agents"][0]).is_file())
        self.assertTrue((self.pkg/m["skills"][0]/"SKILL.md").is_file())
        png=(self.pkg/m["avatar"]).read_bytes()
        self.assertEqual(struct.unpack(">II",png[16:24]),(512,512))
        self.assertLess(len(png),500000)
        self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertEqual(len(m["quickPrompts"]),3)
        self.assertEqual(len(m["tags"]),3)
        self.assertTrue(40<=len(m["displayDescription"]["zh"])<=50)

    def test_02_demo_final_coverage_and_report(self):
        r=self.call(demo=True)
        c=r["coverage"]
        self.assertTrue(c["scope_complete"])
        self.assertEqual(c["discovered"],8)
        self.assertEqual(c["by_video_state"],{"observed":5,"partial":1,"missing":1,"failed":1})
        self.assertEqual(len(c["pages"]),3)
        self.assertIn("D4",r["matched_groups"][-1]["opening_candidates"])
        md=(self.out/"account-report.md").read_text(encoding="utf-8")
        self.assertIn("账号同组汇总",md);self.assertIn("逐条证据",md);self.assertIn("证据定位",md)

    def test_03_page_failure_and_resume_cursor(self):
        r=self.call(self.a)
        self.assertEqual(r["coverage"]["chain"],"failed_page")
        self.assertEqual(r["coverage"]["pending_cursor"],"2")
        self.assertEqual(r["coverage"]["discovered"],4)
        j=json.loads((self.out/"resume.json").read_bytes())
        self.assertEqual(j["pending_cursor"],"2")

    def test_04_completed_resume_remembers_failure_and_deduplicates(self):
        r=self.call(self.b,self.a,self.a)
        c=r["coverage"]
        self.assertEqual(c["pages"][1]["previous_failures"][0]["evidence"],"PF")
        self.assertEqual(c["discovered"],8)
        self.assertEqual(len(r["inputs_sha256"]),2)
        self.assertEqual(self.by(r,"D4")["catalog_evidence"],["P0","P2"])

    def test_05_gap_and_unreachable_page_reported(self):
        self.b["pages"].pop(0)
        r=self.call()
        self.assertEqual(r["coverage"]["pending_cursor"],"2")
        self.assertEqual(r["coverage"]["unreached_cursors"],["3"])
        self.assertEqual(r["coverage"]["orphans"],["D5","D6","D7"])

    def test_06_cursor_cycle_is_not_complete(self):
        self.b["pages"][1].update(next_cursor=2,has_more=True)
        r=self.call()
        self.assertEqual(r["coverage"]["chain"],"cursor_cycle")
        self.assertFalse(r["coverage"]["scope_complete"])

    def test_07_conflicting_pages_do_not_take_last(self):
        p=copy.deepcopy(self.b["pages"][0]);p["videos"].pop()
        self.b["pages"].append(p)
        r=self.call()
        self.assertEqual(r["coverage"]["chain"],"conflicting_page")
        self.assertEqual(r["coverage"]["discovered"],4)

    def test_08_conflicting_video_metadata_retained_as_conflict(self):
        self.b["pages"][0]["videos"][0]["title"]="一个不同的标题"
        r=self.call()
        self.assertEqual(self.by(r,"D4")["state"],"catalog_conflict")
        self.assertFalse(r["coverage"]["scope_complete"])

    def test_09_conflicting_snapshots_never_silently_picked(self):
        row=copy.deepcopy(self.a["snapshots"][-1]);row["metrics"]["completion"]["value"]="98"
        self.a["snapshots"].append(row)
        r=self.call()
        self.assertEqual(self.by(r,"D4")["state"],"conflict")
        self.assertNotIn("observation",self.ms(r,"D4"))

    def test_10_empty_scope_is_not_invented_account(self):
        self.a["pages"]=[{**self.a["pages"][0],"has_more":False,"next_cursor":0,"videos":[]}]
        self.a["snapshots"]=[]
        r=self.call(self.a)
        self.assertTrue(r["coverage"]["scope_complete"])
        self.assertEqual(r["coverage"]["discovered"],0)
        self.assertEqual(r["matched_groups"],[])

    def test_11_reject_mixed_account_or_scope(self):
        self.b["account"]="another-account"
        self.reject("续跑必须")

    def test_12_98_overall_does_not_alone_explain_early_retention(self):
        d=self.a["snapshots"][3];d["metrics"].pop("exit_2s");d["metrics"].pop("watch_5s")
        r=self.call()
        a=self.ms(r,"D4")["analysis"]
        self.assertEqual(a["comparisons"]["completion"]["observed"],"9.8")
        self.assertEqual(a["experiment"]["priority"],"verify_retention")
        self.assertNotIn("clips",a["experiment"])

    def test_13_98_with_matching_curve_and_clip(self):
        r=self.call()
        a=self.ms(r,"D4")["analysis"]
        self.assertEqual(a["comparisons"]["completion"]["prior_median"],"17.5")
        self.assertEqual(a["comparisons"]["exit_2s"]["delta"],"23.0")
        self.assertEqual([k["video_id"] for k in a["comparisons"]["exit_2s"]["prior"]],["D1","D2","D3"])
        self.assertEqual(a["experiment"]["priority"],"opening_test")
        self.assertEqual(a["experiment"]["retest"]["window_seconds"],172800)
        self.assertEqual(a["observed_curve_interval"]["from_s"],"0")

    def test_14_without_curve_never_ties_early_metric_to_exact_second(self):
        self.a["snapshots"][3].pop("curve")
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertIsNone(a["observed_curve_interval"])
        self.assertNotIn("clips",a["experiment"])
        self.assertTrue(any("无留存曲线" in k["reason"] for k in a["degrades"]))

    def test_15_without_confirmed_media_does_not_invent_shot(self):
        self.a["snapshots"][3].pop("segments")
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertIsNotNone(a["observed_curve_interval"])
        self.assertNotIn("clips",a["experiment"])

    def test_16_different_window_excluded(self):
        self.a["snapshots"][0]["window"]["end"]=self.a["snapshots"][0]["window"]["end"].replace("T01:00","T00:59")
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertNotIn("completion",a["comparisons"])
        self.assertTrue(any("fewer_than_3" in x for x in a["holds"]))

    def test_17_calendar_is_not_same_since_publish_window(self):
        self.a["snapshots"][0]["window"]["kind"]="calendar"
        r=self.call()
        self.assertIn("非同发布后",self.ms(r,"D1")["analysis_limit"])
        self.assertNotIn("completion",self.ms(r,"D4")["analysis"]["comparisons"])

    def test_18_unsupported_denominator_is_rejected(self):
        self.a["snapshots"][3]["metrics"]["plays"]["denominator"]="unique_viewers"
        self.reject("分母不符")

    def test_19_different_denominator_and_definition_are_not_pooled(self):
        self.a["snapshots"][0]["metrics"]["completion"]["denominator"]="unique_viewers"
        self.a["snapshots"][1]["metrics"]["completion"]["definition"]="另一统计版本"
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertNotIn("completion",a["comparisons"])
        self.assertIn("exit_2s",a["comparisons"])

    def test_20_unique_people_and_count_must_be_consistent(self):
        self.a["snapshots"][3]["metrics"]["viewers"]["value"]=25000
        self.reject("人数不能大于播放次数")

    def test_21_short_video_five_second_denominator_not_assumed(self):
        self.a["pages"][0]["videos"][0]["duration_s"]=3
        self.reject("不足 5 秒")

    def test_22_100_boundary_and_repeat_watch_ratio(self):
        d=self.a["snapshots"][0]["metrics"]
        d["completion"]["value"]="100"
        d["avg_share"]["value"]="110.5"
        r=self.call()
        self.assertEqual(self.ms(r,"D1")["observation"]["metrics"]["avg_share"]["value"],"110.5")

    def test_23_reject_wrong_percent_and_unknown_numeric_literals(self):
        d=self.a["snapshots"][0]["metrics"]
        d["completion"]["value"]="100.01"
        self.reject("超出允许范围")

    def test_24_new_traffic_mix_not_used_as_baseline(self):
        self.a["snapshots"][0]["traffic"]["shares"]={"recommend":"90","search":"0","profile":"10"}
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertNotIn("completion",a["comparisons"])

    def test_25_small_samples_cannot_support_an_experiment(self):
        q=self.a["snapshots"][-1]["metrics"]
        q["plays"]["value"]=99;q["viewers"]["value"]=80
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertIsNone(a["experiment"])
        self.assertTrue(any("small" in p for p in a["holds"]))

    def test_26_cover_is_never_derived_from_started_play(self):
        s=self.a["snapshots"][3]
        m=copy.deepcopy(s["metrics"]["completion"]);m.update(value="8.0",label="封面点击率",denominator="cover_impressions",
            definition="入口有实际封面点击",surface="profile")
        s["metrics"]["cover_ctr"]=m
        a=self.ms(self.call(),"D4")["analysis"]
        self.assertNotIn("cover_ctr",a["comparisons"])
        self.assertTrue(any("封面" in p["reason"] for p in a["degrades"]))

    def test_27_public_examples_do_not_accept_private_claimed_metric(self):
        self.a["public_examples"][0]["completion"]="9.8"
        self.reject("未授权字段")

    def test_28_official_response_shape_only_confirmed_fields(self):
        r=self.call(self.official)
        self.assertEqual(r["coverage"]["discovered"],2)
        self.assertEqual(r["coverage"]["by_video_state"],{"failed":1,"partial":1})
        row=next(v["snapshots"][0] for v in r["videos"] if v["state"]=="partial")
        self.assertEqual(row["observation"]["official_basic"],{"error_code":0,"avg_play_duration":200,"total_play":200})
        self.assertIn("unverified",row["official_duration_unit"])
        self.assertNotIn("analysis",row)
        s=(self.out/"evidence.json").read_text()
        self.assertNotIn("example.invalid",s);self.assertNotIn("synthetic-local-item-1",s)

    def test_29_no_credentials_even_in_official_envelope(self):
        self.official["captures"][0]["response"]["extra"]={"access-token":"MOCK SECRET NEVER PRINT"}
        e=self.reject("登录凭证",self.official)
        self.assertNotIn("MOCK SECRET",e.stderr+e.stdout)

    def test_30_never_confuse_official_external_data_with_backend_metrics(self):
        self.a["evidence"][-3]["kind"]="official_basic"
        self.reject("证据来源不匹配|数据字段不匹配|来源与数据字段不匹配")

    def test_31_retest_report_factual_delta_with_guardrails(self):
        r=self.call(request=self.request)
        d=r["retest"]
        self.assertEqual(d["state"],"direction_only")
        self.assertEqual(d["metrics"]["exit_2s"]["delta"],"-17.0")
        self.assertEqual(d["metrics"]["completion"]["delta"],"2.2")
        self.assertEqual(d["metrics"]["exit_2s"]["evidence"],["S4","S5"])

    def test_32_retest_missing_window_and_no_unchanged_confirmation(self):
        self.request["window_hours"]=24
        d=self.call(request=self.request)["retest"]
        self.assertEqual(d["state"],"cannot_compare")
        self.assertIn("窗口",d["reason"])

    def test_33_retest_disallows_claim_with_uncontrolled_other_variables(self):
        self.request["unchanged_confirmed"]=False
        d=self.call(request=self.request)["retest"]
        self.assertEqual(d["state"],"cannot_compare")
        self.assertIn("变量未确认",d["reason"])

    def test_34_no_overwriting_or_file_output_path(self):
        self.out.mkdir();x=self.out/"keep.txt";x.write_text("keep")
        result=self.call(ok=False)
        self.assertEqual(result.returncode,2)
        self.assertIn("尚不存在",result.stderr)
        self.assertEqual(x.read_text(),"keep")

    def test_35_rejects_duplicate_key_and_na_nan(self):
        self.reject("重复字段",b'{"schema":1,"schema":2}')
        self.reject("NaN",b'{"n":NaN}')

    def test_36_real_evidence_input_unchanged_and_no_source_path_leak(self):
        r=self.call()
        data=self.dir/"data-0.json";v=hashlib.sha256(data.read_bytes()).hexdigest()
        self.assertIn(v,r["inputs_sha256"])
        self.assertIn(v,r["evidence"]["S4"]["batch_sha256"])
        self.assertEqual(json.loads(data.read_bytes()),self.a)
        self.assertNotIn(str(self.dir),(self.out/"evidence.json").read_text())
        if os.name=="posix":
            self.assertEqual(stat.S_IMODE(self.out.stat().st_mode),0o700)
            self.assertTrue(all(stat.S_IMODE(f.stat().st_mode)==0o600 for f in self.out.iterdir()))

    def test_37_declared_metrics_need_evidenced_source(self):
        self.a["snapshots"][0]["metrics"]["completion"]["evidence"]="UNKNOWN"
        self.reject("证据编号未登记")

    def test_38_unrelated_attachments_and_full_urls_rejected(self):
        self.a["scope_note"]="https://example.invalid/not-selected"
        self.reject("脱敏单行")


if __name__=="__main__":
    unittest.main(verbosity=2)
