#!/usr/bin/env python3
"""Acceptance suite for the installed-files entry point of the final Expert ZIP."""
from collections import deque
import hashlib,json,os,random,stat,subprocess,sys,tempfile,unittest
from pathlib import Path,PurePosixPath
from zipfile import ZipFile

SLUG="project-change-impact-reviewer"
ROOT=Path(__file__).resolve().parents[3]
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.2.1.zip")
SK="skills/change-impact-core/"


def task(i,state="planned",complete=True):
    return {"id":i,"label":"合成任务 "+i,"role":"演示角色","state":state,"outgoing_confirmed":complete}


def edge(a,b,k="confirmed",s="S1"):
    return {"prerequisite":a,"dependent":b,"kind":k,"source":s}


def plan(nodes="ABCD",edges=(),starts=("A",),all_known=True):
    return {"schema":1,"scope":"原创合成局部项目","inventory_confirmed":all_known,
            "tasks":[task(t) if isinstance(t,str) else t for t in nodes],
            "sources":[{"id":"S1","locator":"模拟清单第 1 行"},{"id":"S2","locator":"模拟记录第 2 项"}],
            "dependencies":list(edges),"changes":[{"task":t,"source":"S1"} for t in starts]}


class Shipping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t=tempfile.TemporaryDirectory(prefix="workbuddy-project-impact-")
        cls.addClassCleanup(t.cleanup);cls.tmp=Path(t.name)
        with ZipFile(ZIP) as z:
            expected={SLUG+"/"+n for n in (".codebuddy-plugin/plugin.json","agents/"+SLUG+".md","avatars/expert.png",
                      "README.md",SK+"SKILL.md",SK+"scripts/check_impact.py",SK+"references/schema.md",SK+"references/demo-plan.json")}
            expected.update(SLUG+"/skills/meeting-action-proof/"+p for p in (
                "SKILL.md","scripts/check.py","scripts/board.py","references/demo.csv",
                "references/fields.md","references/demo.md","references/requirements.txt",
                "scripts/recording.py","references/recording.md","references/sample.srt",
                "references/sample.json","references/review.html"))
            if z.testzip() is not None or set(z.namelist())!=expected or len(z.namelist())!=len(expected):raise AssertionError("Wrong archive content")
            for f in z.infolist():
                p=PurePosixPath(f.filename)
                if p.is_absolute() or ".." in p.parts or stat.S_ISLNK(f.external_attr>>16):raise AssertionError("Unexpected path")
            z.extractall(cls.tmp)
        cls.pkg=cls.tmp/SLUG;cls.cli=cls.pkg/SK/"scripts/check_impact.py"

    def setUp(self):
        self.d=self.tmp/self._testMethodName;self.d.mkdir();self.out=self.d/"result";self.n=0

    def data(self,d):
        self.n+=1;p=self.d/f"local-private-{self.n}.json"
        p.write_bytes(d if isinstance(d,bytes) else json.dumps(d,ensure_ascii=False).encode())
        return p

    def proc(self,value=None,demo=False,out=None,args=(),path=None):
        f=path if path is not None else self.data(value) if value is not None else None
        cmd=[sys.executable,"-I","-B",str(self.cli),"--output-dir",str(out or self.out)]
        if demo:cmd.append("--demo")
        elif f:cmd+=["--plan",str(f)]
        return subprocess.run(cmd+list(args),cwd=self.d,capture_output=True,text=True,timeout=20)

    def run_ok(self,value=None,demo=False,out=None,path=None):
        p=self.proc(value,demo,out,path=path);self.assertEqual(p.returncode,0,p.stderr)
        root=out or self.out
        self.assertEqual(set(x.name for x in root.iterdir()),{"impact-review.md","impact.json"})
        r=json.loads((root/"impact.json").read_bytes())
        self.assertEqual(r["counts"],json.loads(p.stdout)["counts"])
        self.assertNotIn(str(self.d),p.stdout+(root/"impact-review.md").read_text())
        return r

    def bad(self,x,pattern,**opts):
        p=self.proc(x,**opts);self.assertEqual(p.returncode,2,p.stderr);self.assertRegex(p.stderr,pattern)
        self.assertNotIn("Traceback",p.stderr);self.assertFalse(self.out.exists())

    @staticmethod
    def by(r,k):
        return next(x for x in r["records_downstream"] if x["task"]==k)

    def test_01_metadata_points_to_real_entries(self):
        m=json.loads((self.pkg/".codebuddy-plugin/plugin.json").read_bytes())
        self.assertEqual((m["name"],m["agentName"],m["expertType"],m["categoryId"]),(SLUG,SLUG,"agent","10-ProjectQuality"))
        self.assertTrue((self.pkg/m["agents"][0]).is_file())
        self.assertTrue((self.pkg/m["skills"][0]/"SKILL.md").is_file())
        self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertEqual((len(m["tags"]),len(m["quickPrompts"])),(3,3))
        self.assertTrue(40<=len(m["displayDescription"]["zh"])<=50)
        self.assertNotIn("dependencies",m)
        import struct
        png=(self.pkg/m["avatar"]).read_bytes()
        self.assertEqual(struct.unpack(">II",png[16:24]),(512,512))
        self.assertLess(len(png),500000)

    def test_02_demo_end_to_end_and_expected_actions(self):
        r=self.run_ok(demo=True)
        self.assertTrue(r["synthetic_demo"])
        self.assertEqual(r["counts"],{"direct":1,"indirect":1,"pending":2})
        self.assertEqual(self.by(r,"T-QA")["path"],["T-TEMPLATE","T-EXPORT","T-QA"])
        self.assertIn("冻结",self.by(r,"T-QA")["review_next"])
        self.assertEqual(self.by(r,"T-READY")["classification"],"pending")
        self.assertEqual(r["unknowns"]["unregistered_task_refs"][0]["dependent"],"T-LEGACY")

    def test_03_simple_chain_has_evidence_per_edge_not_only_task_list(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("B","C",s="S2")]))
        self.assertEqual(r["counts"],{"direct":1,"indirect":1,"pending":0})
        p=self.by(r,"C");self.assertEqual(p["path"],["A","B","C"])
        self.assertEqual([a["evidence"]["confirmed"] for a in p["path_evidence"]],[["S1"],["S2"]])

    def test_04_upstream_not_promoted(self):
        r=self.run_ok(plan(edges=[edge("B","A"),edge("C","B"),edge("A","D")]))
        self.assertEqual(r["upstream_context_only"]["A"][0]["task"],"B")
        self.assertEqual([x["task"] for x in r["records_downstream"]],["D"])

    def test_05_pending_propagates_effect_not_confidence(self):
        r=self.run_ok(plan(edges=[edge("A","B","pending"),edge("B","C")]))
        self.assertEqual(r["counts"],{"direct":0,"indirect":0,"pending":2})
        self.assertEqual(self.by(r,"C")["path"],["A","B","C"])

    def test_06_credible_longer_path_wins_over_short_uncertain_path(self):
        r=self.run_ok(plan(edges=[edge("A","C","pending"),edge("A","B"),edge("B","C")]))
        self.assertEqual(self.by(r,"C")["path"],["A","B","C"])
        self.assertEqual(self.by(r,"C")["classification"],"indirect")

    def test_07_duplicates_keep_two_evidence_ids_but_one_relation(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("A","B"),edge("A","B",s="S2")]))
        p=self.by(r,"B");self.assertEqual(p["path_evidence"][0]["evidence"],{"confirmed":["S1","S2"]})
        self.assertEqual(r["counts"]["direct"],1)

    def test_08_conflicting_certainty_downgrades_not_overwrites(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("A","B","pending","S2"),edge("B","C")]))
        self.assertEqual(r["counts"],{"direct":0,"indirect":0,"pending":2})
        self.assertEqual(r["unknowns"]["conflicting_links"][0]["evidence"],{"confirmed":["S1"],"pending":["S2"]})

    def test_09_dangling_edges_do_not_create_ghost_nodes(self):
        r=self.run_ok(plan(edges=[edge("A","GHOST"),edge("GHOST","B"),edge("A","C")]))
        self.assertEqual([p["task"] for p in r["records_downstream"]],["C"])
        self.assertEqual(len(r["unknowns"]["unregistered_task_refs"]),2)

    def test_10_missing_seed_keeps_other_actual_paths(self):
        r=self.run_ok(plan(edges=[edge("A","B")],starts=["A","OTHER"]))
        self.assertEqual(r["unknowns"]["unknown_changes"],["OTHER"])
        self.assertEqual(self.by(r,"B")["classification"],"direct")

    def test_11_all_unknown_seeds_never_clear_project(self):
        r=self.run_ok(plan(starts=["GHOST"],edges=[edge("A","B")]))
        self.assertEqual(r["records_downstream"],[])
        self.assertEqual(r["scope_health"],"requires_review")
        self.assertEqual(r["not_reached_in_documented_graph"],list("ABCD"))

    def test_12_cycle_does_not_hide_independent_confirmed_branch(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("B","C"),edge("C","B"),edge("C","D"),edge("A","D")]))
        self.assertEqual(r["unknowns"]["confirmed_cycles"],[["B","C"]])
        self.assertEqual(self.by(r,"B")["classification"],"pending")
        self.assertEqual(self.by(r,"D")["path"],["A","D"])

    def test_13_confirmed_cycle_downstream_downgraded(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("B","A"),edge("B","C")]))
        self.assertEqual(r["unknowns"]["confirmed_cycles"],[["A","B"]])
        self.assertEqual(self.by(r,"C")["reason"],"needs_cycle_resolution")
        self.assertEqual(self.by(r,"C")["classification"],"pending")

    def test_14_pending_cycle_does_not_cancel_clean_direction(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("B","C"),edge("C","B","pending")]))
        self.assertEqual(r["unknowns"]["confirmed_cycles"],[])
        self.assertEqual(r["unknowns"]["all_cycles"],[["B","C"]])
        self.assertEqual(self.by(r,"C")["classification"],"indirect")

    def test_15_self_loop_is_visible_and_no_infinite_reach(self):
        r=self.run_ok(plan(edges=[edge("A","A"),edge("A","B")]))
        self.assertEqual(r["unknowns"]["confirmed_cycles"],[["A"]])
        self.assertEqual([p["task"] for p in r["records_downstream"]],["B"])
        self.assertEqual(self.by(r,"B")["classification"],"pending")

    def test_16_scope_and_outgoing_claims_are_reported_separately(self):
        r=self.run_ok(plan(nodes=[task("A"),task("B",complete=False),task("C",complete=False)],
                           edges=[edge("A","B")],all_known=False))
        u=r["unknowns"]
        self.assertIn("inventory_not_confirmed",u["flags"])
        self.assertEqual(u["unknown_outgoing_on_reached"],["B"])

    def test_17_done_and_frozen_are_review_not_changed(self):
        r=self.run_ok(plan(nodes=[task("A"),task("B","done"),task("C","frozen")],edges=[edge("A","B"),edge("A","C")]))
        self.assertIn("不自动重开",self.by(r,"B")["review_next"])
        self.assertIn("不自动改冻结状态",self.by(r,"C")["review_next"])

    def test_18_multiple_starts_never_create_duplicate_work_items(self):
        r=self.run_ok(plan(edges=[edge("A","C"),edge("B","C"),edge("C","D")],starts=["B","A"]))
        self.assertEqual(r["counts"],{"direct":1,"indirect":1,"pending":0})
        self.assertEqual(self.by(r,"D")["path"],["A","C","D"])

    def test_19_unrelated_task_does_not_become_not_affected(self):
        r=self.run_ok(plan())
        self.assertEqual(r["not_reached_in_documented_graph"],list("BCD"))
        self.assertIn("不是已经确认无影响",(self.out/"impact-review.md").read_text())

    def test_20_ordering_stable_despite_row_order(self):
        p=plan(edges=[edge("A","B"),edge("A","C"),edge("B","D"),edge("C","D")])
        a=self.run_ok(p)
        p["tasks"].reverse();p["dependencies"].reverse()
        b=self.run_ok(p,out=self.d/"second")
        self.assertEqual(a["records_downstream"],b["records_downstream"])

    def test_21_unknown_evidence_is_hard_fail(self):
        self.bad(plan(edges=[edge("A","B",s="UNREGISTERED")]),"依赖证据未登记")

    def test_22_duplicate_task_ids_are_not_merged(self):
        self.bad(plan(nodes="AAB"),"任务编号重复")

    def test_23_duplicate_source_ids_are_not_merged(self):
        p=plan();p["sources"]+=p["sources"][:1]
        self.bad(p,"证据编号重复")

    def test_24_json_duplicate_keys_and_nan(self):
        for payload,err in ((b'{"schema":1,"schema":2}',"重复字段"),(b'{"scope":NaN}',"NaN")):
            self.bad(payload,err)

    def test_25_invalid_edge_type_and_evidence_location_privacy(self):
        self.bad(plan(edges=[edge("A","B","likely")]),"只能标")
        p=plan();p["sources"][0]["locator"]="https://example.invalid/never-open"
        self.bad(p,"脱敏单行")

    def test_26_reject_attached_path_field_and_junk_direction(self):
        p=plan(edges=[edge("A","B")]);p["dependencies"][0]["file"]="/tmp/example.json"
        self.bad(p,"未定义")
        self.bad(plan(edges=[edge("A","[local]")]),"脱敏编号")

    def test_27_source_and_task_bounds(self):
        self.bad(plan(nodes=["A"+str(i) for i in range(401)]),"数量超出")

    def test_28_400_nodes_ends_in_399_hop_trace(self):
        names=["T"+str(i) for i in range(400)]
        r=self.run_ok(plan(nodes=names,starts=[names[0]],edges=[edge(a,b) for a,b in zip(names,names[1:])]))
        self.assertEqual(r["counts"],{"direct":1,"indirect":398,"pending":0})
        self.assertEqual(len(self.by(r,"T399")["path"]),400)

    def test_29_non_utf8_or_oversized_input(self):
        self.bad(b"\xff","UTF-8")
        self.bad(b"a"*(1024*1024+1),"超过 1 MiB")

    def test_30_symbolic_link_not_read(self):
        target=self.data(plan());link=self.d/"link.json"
        try:link.symlink_to(target)
        except OSError:self.skipTest("Cannot make symlink on this OS")
        self.bad(None,"文件级符号链接",path=link)

    def test_31_source_unchanged_and_only_private_new_reports(self):
        p=self.data(plan());before=p.read_bytes()
        r=self.run_ok(path=p)
        self.assertEqual(p.read_bytes(),before)
        self.assertEqual(r["source_sha256"],hashlib.sha256(before).hexdigest())
        if os.name=="posix":
            self.assertEqual(stat.S_IMODE(self.out.stat().st_mode),0o700)
            self.assertTrue(all(stat.S_IMODE(x.stat().st_mode)==0o600 for x in self.out.iterdir()))

    def test_32_output_never_overwritten_or_share_flag_supported(self):
        self.bad(plan(),"unrecognized arguments",args=("--upload",))
        self.out.mkdir();keep=self.out/"impact.json";keep.write_text("keep")
        p=self.proc(plan());self.assertEqual(p.returncode,2);self.assertEqual(keep.read_text(),"keep")

    def test_33_labels_not_exposed_in_report_html_rendering(self):
        p=plan(edges=[edge("A","B")]);p["tasks"][1]["label"]="SYNTHETIC-PRIVATE-LABEL"
        p["sources"][0]["locator"]="合成定位 <private-tag>"
        self.run_ok(p)
        md=(self.out/"impact-review.md").read_text()
        self.assertNotIn("SYNTHETIC-PRIVATE-LABEL",md)
        self.assertIn("&lt;private-tag&gt;",md)

    def test_34_non_boolean_claim_is_not_inferred(self):
        p=plan();p["inventory_confirmed"]="yes"
        self.bad(p,"须明确")

    def test_35_independent_small_random_dag_reference(self):
        rng=random.Random(3217)
        ids=list("ABCDEFGH")
        for sample in range(20):
            ds=[edge(a,b,"pending" if rng.random()<.30 else "confirmed")
                for j,a in enumerate(ids) for b in ids[j+1:] if rng.random()<.31]
            r=self.run_ok(plan(ids,ds),out=self.d/f"rng-{sample}")
            def dist(allowed):
                depths={"A":0}
                for a in ids:
                    if a not in depths:continue
                    for q in ds:
                        if q["prerequisite"]==a and q["kind"] in allowed:
                            b=q["dependent"];depths[b]=min(depths.get(b,100),depths[a]+1)
                return depths
            a=dist({"confirmed"});b=dist({"confirmed","pending"})
            expect={i:("pending" if i not in a else "direct" if a[i]==1 else "indirect") for i in b if i!="A"}
            self.assertEqual({q["task"]:q["classification"] for q in r["records_downstream"]},expect)

    def test_36_not_complete_unrelated_cycles_no_false_confirmation(self):
        r=self.run_ok(plan(edges=[edge("A","B"),edge("C","D"),edge("D","C")]))
        self.assertEqual(self.by(r,"B")["classification"],"direct")
        self.assertEqual(r["unknowns"]["confirmed_cycles"],[["C","D"]])
        self.assertEqual(r["scope_health"],"requires_review")


    def tracker(self,*args,fail=False):
        skill=self.pkg/"skills/meeting-action-proof"
        f=self.d/"跟进 表.xlsx"
        p=subprocess.run([sys.executable,"-IB",skill/"scripts/board.py",*args,"--out",f],capture_output=True,timeout=20)
        if fail:
            self.assertNotEqual(p.returncode,0)
            self.assertNotIn(b"Traceback",p.stderr)
            return
        from openpyxl import load_workbook
        self.assertEqual(p.returncode,0,p.stderr)
        return load_workbook(f)
    def test_37_tracker(self):
        b=self.tracker("--demo")
        self.assertEqual(b.sheetnames,["行动清单","原文与待核项"])
        s=b.worksheets[0]
        self.assertEqual((s.max_row,s.auto_filter.ref,s.freeze_panes),(10,"A3:H10","B4"))
        self.assertEqual(len(s.data_validations.dataValidation),1)
        self.assertEqual([s[f"E{i}"].value for i in (8,9,10)],["截止日已过","今日到期","未到期"])
        self.assertEqual({s[f"F{i}"].value for i in range(4,11)},{"未确认"})
    def test_38_no_unconfirmed_assignments(self):
        s,p=self.tracker("--demo").worksheets
        for i in range(4,8):
            self.assertEqual(s[f"C{i}"].value,s[f"D{i}"].value)
            self.assertEqual(s[f"C{i}"].value,"待确认")
            self.assertTrue(p[f"F{i}"].value)
            self.assertEqual(s[f"A{i}"].value,p[f"A{i}"].value)
    def test_39_literal_formulas(self):
        quote="=1+1；负责人：小李；截止：2026-12-15。"
        f=self.d/"纪要.md";f.write_text(quote)
        d=self.d/"记录.csv";d.write_text("事项,负责人,截止日,证据原句\n=1+1,小李,2026-12-15,"+quote)
        s,p=self.tracker("--notes",f,"--draft",d,"--as-of","2026-12-15").worksheets
        self.assertEqual((s["B4"].value,s["B4"].data_type),("=1+1","s"))
        self.assertEqual(p["G4"].data_type,"s")
        self.assertEqual(f.read_text(),quote)
    def test_40_no_overwrite(self):
        f=self.d/"跟进 表.xlsx";f.write_bytes(b"keep")
        self.tracker("--demo",fail=True)
        self.assertEqual(f.read_bytes(),b"keep")
    def test_41_reject_mixed(self):
        self.tracker("--demo","--as-of","2026-12-15",fail=True)
        self.assertFalse((self.d/"跟进 表.xlsx").exists())
    def test_42_provenance(self):
        skill="meeting-action-proof"
        with ZipFile(ROOT/"skills"/skill/(skill+"-1.0.0.zip")) as z:
            for path in ["scripts/check.py","references/demo.md","references/demo.csv","references/fields.md"]:
                self.assertEqual(z.read(skill+"/"+path),(self.pkg/"skills"/skill/path).read_bytes())
    def test_43_invalid_date(self):
        r=self.pkg/"skills/meeting-action-proof/references"
        self.tracker("--notes",r/"demo.md","--draft",r/"demo.csv","--as-of","2026-02-30",fail=True)
        self.assertFalse((self.d/"跟进 表.xlsx").exists())


    def audio(self, *args, fail=False, env=None):
        script=self.pkg/"skills/meeting-action-proof/scripts/recording.py"
        p=subprocess.run([sys.executable,"-IB",script,*args], capture_output=True,
                         cwd=self.d,timeout=20,text=True,env=env)
        self.assertNotIn("Traceback",p.stderr)
        self.assertEqual(p.returncode,2 if fail else 0,p.stderr)
        if fail:
            self.assertFalse(self.out.exists())
            return p.stderr
        return json.loads(p.stdout)

    def ingest(self,text=None,ext=".srt",fail=False):
        src=self.d/("会 议"+ext)
        src.write_text(text or "1\n00:00:01,560 --> 00:00:04,240\n方宁负责测试，周五之前。", encoding="utf-8")
        dst=self.d/"转写.json"
        self.audio("prepare","--source",src,"--out",dst,fail=fail)
        self.assertEqual(dst.is_file(), not fail)
        return dst

    def review(self,t,draft,*extra,fail=False):
        return self.audio("deliver","--transcript",t,"--draft",self.data(draft),
                          "--output-dir",self.out,*extra,fail=fail)

    def report(self):
        return (self.out/"会议纪要.html").read_text(encoding="utf-8")

    def tasks(self):
        from openpyxl import load_workbook
        return load_workbook(self.out/"待办核对.xlsx").worksheets

    def test_44_recording_demo(self):
        result=self.audio("deliver","--demo","--output-dir",self.out)
        self.assertEqual(result,{"groups":{"决定":1,"讨论":1,"行动":2,"待确认":1},"xlsx":True})
        self.assertEqual({p.name for p in self.out.iterdir()},{"会议纪要.html","待办核对.xlsx"})
        act,proof=self.tasks()
        self.assertEqual(act.max_row,5)
        self.assertEqual(act.auto_filter.ref,"A3:K5")
        self.assertEqual([act[c+"4"].value for c in "CDEFJK"],
                         ["待确认","待确认","待人工核对","未确认","方宁","下周三"])
        self.assertEqual(act["J5"].value,"待核实")
        self.assertEqual(proof["B4"].value,"2")
        self.assertIn(act["I4"].value,self.report())
        self.assertNotIn("直播",str(list(act.values)))

    def test_45_multiline_srt(self):
        path=self.ingest("\ufeff12\r\n00:00:01,090 --> 00:00:05,700\r\n小组开会\r\n讨论测试。")
        self.assertEqual(json.loads(path.read_bytes())["segments"],
            [{"id":1,"start":"00:00:01.090","end":"00:00:05.700","text":"小组开会 讨论测试。"}])

    def test_46_webvtt_and_no_actions(self):
        path=self.ingest("WEBVTT\n\nNOTE internal\n\nx1\n00:02.003 --> 00:04.500 align:start\n讨论上月进展。",".vtt")
        self.assertEqual(json.loads(path.read_bytes())["segments"][0]["start"],"00:00:02.003")
        result=self.review(path,[dict(kind="讨论",at=1,text="讨论上月进展")])
        self.assertFalse(result["xlsx"])
        self.assertNotIn("internal",self.report())
        self.assertFalse((self.out/"待办核对.xlsx").exists())

    def test_47_missing_time_rejected(self):
        self.ingest("只有文字没有时间",fail=True)

    def test_48_end_before_start(self):
        self.ingest("00:00:02,100 --> 00:00:01,010\n错误时间",fail=True)

    def test_49_reverse_order(self):
        self.ingest("00:00:02,100 --> 00:00:04,010\n先\n\n00:00:01,900 --> 00:00:03,010\n后",fail=True)

    def test_50_missing_cue_separator(self):
        self.ingest("00:00:01,200 --> 00:00:03,010\n先\n00:00:03,030 --> 00:00:04,080\n后",fail=True)

    def test_51_time_limit(self):
        self.ingest("04:00:01,200 --> 04:00:03,010\n超长",fail=True)

    def test_52_source_must_be_local_regular_file(self):
        src=self.d/"symlink.srt"
        try:
            src.symlink_to(self.pkg/"skills/meeting-action-proof/references/sample.srt")
        except (OSError,NotImplementedError):
            self.skipTest("No symlinks")
        self.audio("prepare","--source",src,"--out",self.d/"x.json",fail=True)

    def test_53_bad_audio_model(self):
        src=self.d/"短录音.m4a";src.write_bytes(b"sample")
        msg=self.audio("prepare","--source",src,"--out",self.d/"x.json",fail=True)
        self.assertIn("模型",msg)
        self.assertFalse((self.d/"x.json").exists())

    def test_54_no_local_executables(self):
        src=self.d/"短录音.wav";src.write_bytes(b"sample")
        model=self.d/"model.bin";model.write_bytes(b"synthetic")
        msg=self.audio("prepare","--source",src,"--model",model,"--out",self.d/"x.json",fail=True,
                       env=dict(os.environ,PATH=str(self.d)))
        self.assertIn("whisper-cli",msg)

    def test_55_cannot_overwrite_transcript(self):
        t=self.ingest()
        keep=t.read_bytes()
        self.audio("prepare","--source",self.d/"会 议.srt","--out",t,fail=True)
        self.assertEqual(t.read_bytes(),keep)

    def test_56_draft_must_be_grounded(self):
        t=self.ingest()
        for k,v in [("text","交接班"),("owner","小李"),("due","2026-01-01"),("at",2),("until",0)]:
            item=dict(kind="行动",at=1,text="测试")
            item[k]=v
            self.review(t,[item],fail=True)

    def test_57_questions_and_negation_held(self):
        t=self.ingest("00:00:00,000 --> 00:00:04,000\n如果允许，谁来负责测试？")
        result=self.review(t,[dict(at=1,kind="行动",text="负责测试")])
        self.assertEqual(result,{"groups":{"待确认":1},"xlsx":False})
        self.assertIn("如果允许",self.report())

    def test_58_no_assumed_decisions(self):
        result=self.review(self.ingest(),[dict(at=1,kind="决定",text="测试")])
        self.assertEqual(result["groups"],{"待确认":1})

    def test_59_cross_cue_action(self):
        t=self.ingest("00:00:00,000 --> 00:00:02,000\n由方宁负责\n\n00:00:02,100 --> 00:00:06,020\n提交报告，周五前交付。")
        self.review(t,[dict(at=1,until=2,kind="行动",text="提交报告",owner="方宁",due="周五前")])
        a,b=self.tasks()
        self.assertEqual(a["I4"].value,"00:00:00.000 – 00:00:06.020")
        self.assertEqual(b["B4"].value,"1、2")
        self.assertEqual(b["G4"].value,"由方宁负责 提交报告，周五前交付。")
        self.assertIn('data-a="0" data-b="6020"',self.report())

    def test_60_escape_script_and_formula(self):
        t=self.ingest("00:00:00,000 --> 00:00:03,000\n=1+1 <script>alert(1)</script>")
        self.review(t,[dict(at=1,kind="行动",text="=1+1")])
        a,b=self.tasks()
        self.assertEqual((a["B4"].value,a["B4"].data_type),("=1+1","s"))
        self.assertEqual(b["G4"].data_type,"s")
        report=self.report()
        self.assertNotIn("<script>alert",report)
        self.assertIn("&lt;script&gt;alert(1)",report)
        self.assertIn("media-src blob:",report)

    def test_61_duplicate_action(self):
        t=self.ingest()
        item=dict(at=1,kind="行动",text="测试")
        self.review(t,[item,item])
        a,b=self.tasks()
        for row in (4,5):
            self.assertEqual(a[f"C{row}"].value,"待确认")
            self.assertIn("重复",b[f"F{row}"].value)

    def test_62_no_overwrite_folder(self):
        d=self.d/"已有";d.mkdir();f=d/"会议纪要.html";f.write_bytes(b"safe")
        self.audio("deliver","--demo","--output-dir",d,fail=True)
        self.assertEqual(f.read_bytes(),b"safe")
        self.assertEqual(len(list(d.iterdir())),1)

    def test_63_html_only(self):
        r=self.review(self.ingest(),[dict(at=1,kind="行动",text="测试")],"--html-only")
        self.assertFalse(r["xlsx"])
        self.assertIn("待办草稿",self.report())
        self.assertFalse((self.out/"待办核对.xlsx").exists())

    def test_64_corrupt_transcript(self):
        t=self.ingest()
        d=json.loads(t.read_bytes())
        for k,v in [("id",999),("end","<b>"),("start","00:00:04,250"),("text","\u0000")]:
            copy=json.loads(json.dumps(d))
            copy["segments"][0][k]=v
            self.review(self.data(copy),[dict(at=1,kind="行动",text="测试")],fail=True)

    def test_65_no_external_samples_mixed(self):
        self.audio("deliver","--demo","--transcript",self.ingest(),"--output-dir",self.out,fail=True)

    def test_66_grounded_no_inferred_date(self):
        self.review(self.ingest(),[dict(at=1,kind="行动",text="测试",owner="方宁",due="周五之前")])
        a,b=self.tasks()
        self.assertEqual(a["D4"].value,"待确认")
        self.assertEqual(a["K4"].value,"周五之前")
        self.assertIn("回听",b["F4"].value)

if __name__=="__main__":
    unittest.main(verbosity=2)
