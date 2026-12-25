#!/usr/bin/env python3
"""Exercise the actual entrypoint of the final, extracted WorkBuddy ZIP."""
import copy
from decimal import Decimal
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[3]
SLUG="decision-brief-deck"
SKILL="skills/decision-brief-core/"
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.1.0.zip")
EXPECTED={"README.md",".codebuddy-plugin/plugin.json","agents/"+SLUG+".md","avatars/expert.png",
          SKILL+"scripts/build_deck.py",SKILL+"SKILL.md",SKILL+"references/demo-brief.json",
          SKILL+"references/requirements.txt",SKILL+"references/stores.csv",SKILL+"scripts/operations.py"}
C="{http://schemas.openxmlformats.org/drawingml/2006/chart}"
A="{http://schemas.openxmlformats.org/drawingml/2006/main}"
N="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def inspect(path):
    with ZipFile(path) as z:
        assert z.testzip() is None
        names=z.namelist()
        slides=sorted(n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml",n))
        text=[" ".join(t.text or "" for t in ET.fromstring(z.read(n)).iter(A+"t")) for n in slides]
        notes=" ".join(t.text or "" for n in names if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml",n)
                       for t in ET.fromstring(z.read(n)).iter(A+"t"))
        charts=[n for n in names if re.fullmatch(r"ppt/charts/chart\d+\.xml",n)]
        data=[]
        workbook=[]
        for n in charts:
            ch=ET.fromstring(z.read(n))
            data.append(([x.text for x in ch.findall(".//"+C+"cat//"+C+"pt/"+C+"v")],
                        [Decimal(x.text) for x in ch.findall(".//"+C+"val//"+C+"pt/"+C+"v")]))
        for n in names:
            assert not n.startswith("ppt/media/") and "vbaProject" not in n
            if n.endswith(".rels"):
                assert not any(x.get("TargetMode")=="External" for x in ET.fromstring(z.read(n)))
            if n.startswith("ppt/embeddings/"):
                with ZipFile(io.BytesIO(z.read(n))) as x:
                    assert x.testzip() is None
                    shared=["".join(e.itertext()) for e in ET.fromstring(x.read("xl/sharedStrings.xml")).findall(N+"si")]
                    sheet=ET.fromstring(x.read("xl/worksheets/sheet1.xml"))
                    assert not sheet.findall(".//"+N+"f")
                    cells={c.get("r"):(shared[int(c.findtext(N+"v"))] if c.get("t")=="s" else
                           Decimal(c.findtext(N+"v"))) for c in sheet.iter(N+"c")}
                    workbook.append(cells)
        return text,notes,data,workbook


class ActualZip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix="decision-brief-qa-")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root=Path(cls.temp.name)
        with ZipFile(ZIP) as z:
            names=z.namelist()
            if z.testzip() is not None or len(names)!=len(EXPECTED) or set(names)!={SLUG+"/"+n for n in EXPECTED}:
                raise AssertionError("Unexpected WorkBuddy ZIP layout")
            for info in z.infolist():
                p=PurePosixPath(info.filename)
                if p.is_absolute() or ".." in p.parts or stat.S_ISLNK(info.external_attr >> 16):
                    raise AssertionError("Unsafe member in release ZIP")
            z.extractall(cls.root)
        cls.bundle=cls.root/SLUG
        cls.entry=cls.bundle/SKILL/"scripts/build_deck.py"
        cls.sample=cls.bundle/SKILL/"references/demo-brief.json"
        cls.brief=json.loads(cls.sample.read_bytes())

    def setUp(self):
        self.dir=self.root/self._testMethodName
        self.dir.mkdir()
        self.out=self.dir/"result"
        self.payload=copy.deepcopy(self.brief)

    def invoke(self,*,doc=None,raw=None,demo=False,csv=None,path=None,out=None,extra=(),report=True):
        if (demo is False and path is None):
            path=self.dir/"input.json"
            path.write_bytes(raw if raw is not None else json.dumps(doc if doc is not None else self.payload,
                                                                     ensure_ascii=False).encode())
        out=out if out is not None else self.out
        args=[sys.executable,"-I","-B",str(self.entry)]
        args+=(["--demo"] if demo else ["--brief",str(path)])
        if csv is not None:
            data=self.dir/"points.csv";data.write_bytes(csv.encode())
            args+=["--metric-csv",str(data)]
        args+=["--output-dir",str(out),*extra]
        result=subprocess.run(args,cwd=self.dir,capture_output=True,text=True,timeout=60)
        if report:
            self.assertEqual(result.returncode,0,result.stderr)
            record=json.loads((out/"qa.json").read_bytes())
            self.assertEqual(json.loads(result.stdout)["editable_slides"],record["editable_slides"])
            self.assertNotIn(self.dir.name,result.stdout)
            if path and raw is None:
                self.assertEqual(record["brief_sha256"],hashlib.sha256(path.read_bytes()).hexdigest())
            return record
        return result

    def rejects(self,pattern,**opts):
        result=self.invoke(report=False,**opts)
        self.assertEqual(result.returncode,2,result.stderr)
        self.assertRegex(result.stderr,pattern)
        self.assertNotIn("Traceback",result.stderr)
        self.assertFalse(self.out.exists())
        return result

    def english(self):
        self.payload={"title":"Queue pilot review","audience":"Operations executives","period":"Pilot review window",
          "decision":"Approve one additional pilot shift?",
          "sources":[{"id":"S1","title":"Synthetic queue log","locator":"Rows 2 and 3"}],
          "facts":[{"heading":"Single measure","statement":"Each queue used time to first assignment.","source":"S1"}],
          "metric":{"title":"Change in waiting time","unit":"min","period":"Pilot minus baseline","points":[
              {"label":"Pilot","value":"-2.75","source":"S1","pending_reason":None},
              {"label":"Control","value":"0","source":"S1","pending_reason":None}]},
          "open_items":[],"actions":[{"task":"Confirm scope","owner":"Ops","when":"After review"}]}

    def test_01_expert_manifest_metadata_and_avatar(self):
        m=json.loads((self.bundle/".codebuddy-plugin/plugin.json").read_bytes())
        self.assertEqual(m["expertType"],"agent")
        self.assertEqual(m["agentName"],SLUG)
        self.assertEqual(m["version"],"1.1.0")
        self.assertEqual(m["categoryId"],"10-ProjectQuality")
        self.assertEqual(m["displayName"]["zh"],"经营与决策汇报PPT")
        self.assertIn("decision-brief-core",(self.bundle/m["agents"][0]).read_text())
        self.assertTrue((self.bundle/m["skills"][0]/"SKILL.md").is_file())
        self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertEqual(len(m["tags"]),len(m["quickPrompts"]))
        self.assertEqual(len(m["tags"]),3)
        self.assertTrue(40<=len(m["displayDescription"]["zh"])<=50)
        avatar=(self.bundle/m["avatar"]).read_bytes()
        self.assertEqual(avatar[:8],b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II",avatar[16:24]),(512,512))
        self.assertLess(len(avatar),500000)
        self.assertFalse(any(k in m for k in ("mcpServers","hooks","commands")))

    def test_02_demo_actual_values_source_and_editability(self):
        rec=self.invoke(demo=True)
        self.assertEqual((rec["status"],rec["editable_slides"],rec["native_charts"]),("needs_confirmation",7,1))
        self.assertEqual(rec["sources_used"],["S1","S2"])
        self.assertEqual(rec["missing_values"],[{"metric":"西区队列","reason":"西区样本尚未汇总"}])
        self.assertTrue(rec["geometry_bounds_checked"] and rec["preflight_text_fit_checked"])
        self.assertGreaterEqual(rec["min_text_contrast"],4.5)
        text,notes,charts,books=inspect(self.out/"brief.pptx")
        self.assertEqual(charts,[(["试点队列","对照队列"],[Decimal("22"),Decimal("36")])])
        self.assertEqual((books[0]["A2"],books[0]["A3"],books[0]["B2"],books[0]["B3"]),
                         ("试点队列","对照队列",Decimal("22"),Decimal("36")))
        self.assertIn("西区样本尚未汇总"," ".join(text))
        self.assertIn("[S1]",notes)
        self.assertIn("摘要记录 A/B",notes)
        self.assertFalse((self.out/"brief.pdf").exists())
        from pptx import Presentation
        ppt=Presentation(self.out/"brief.pptx")
        self.assertTrue(all(any(s.has_text_frame and bool(s.text) for s in sl.shapes) for sl in ppt.slides))
        self.assertEqual(sum(s.has_chart for sl in ppt.slides for s in sl.shapes),1)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()),["brief.pptx","qa.json"])

    def test_03_english_negative_decimal_and_zero(self):
        self.english()
        rec=self.invoke()
        self.assertEqual(rec["status"],"generated")
        text,_,charts,_=inspect(self.out/"brief.pptx")
        self.assertIn("Approve one additional pilot shift?",text[1])
        self.assertEqual(charts,[(["Pilot","Control"],[Decimal("-2.75"),Decimal("0")])])

    def test_04_no_metrics_no_sources_never_invents_numbers(self):
        self.english()
        self.payload.update(metric=None,sources=[],facts=[])
        rec=self.invoke()
        self.assertEqual((rec["status"],rec["editable_slides"],rec["native_charts"]),("needs_confirmation",3,0))

    def test_05_one_confirmed_value_no_comparison(self):
        self.payload["metric"]["points"]=self.payload["metric"]["points"][0:1]
        rec=self.invoke()
        self.assertEqual(rec["native_charts"],0)
        self.assertIn("可比数据不足"," ".join(inspect(self.out/"brief.pptx")[0]))

    def test_06_all_numbers_unknown_no_workbook(self):
        self.payload["metric"]["points"]=self.payload["metric"]["points"][2:]
        rec=self.invoke()
        self.assertEqual(rec["native_charts"],0)
        self.assertEqual(inspect(self.out/"brief.pptx")[3],[])
        self.assertEqual(len(rec["missing_values"]),1)

    def test_07_separate_csv_and_json_fingerprints(self):
        self.payload["metric"]["points"]=[]
        csv="label,value,source,pending_reason\n甲队,10.25,S1,\n乙队,20,S1,\n丙队,,,仍在取数\n"
        rec=self.invoke(csv=csv)
        self.assertEqual(rec["metric_csv_sha256"],hashlib.sha256(csv.encode()).hexdigest())
        self.assertEqual(inspect(self.out/"brief.pptx")[2],[(["甲队","乙队"],[Decimal("10.25"),Decimal("20")])])
        self.assertEqual(rec["missing_values"][0]["metric"],"丙队")

    def test_08_does_not_merge_two_metric_sets(self):
        self.rejects("不能与另一套指标",csv="label,value,source,pending_reason\n")

    def test_09_fact_source_not_registered(self):
        self.payload["facts"][0]["source"]="MISSING"
        self.rejects("已登记的来源")

    def test_10_metric_source_not_registered(self):
        self.payload["metric"]["points"][0]["source"]="UNKNOWN"
        self.rejects("已登记的来源")

    def test_11_duplicate_source(self):
        self.payload["sources"].append(copy.deepcopy(self.payload["sources"][0]))
        self.rejects("必须唯一")

    def test_12_missing_value_needs_reason(self):
        self.payload["metric"]["points"][2]["pending_reason"]=None
        self.rejects("缺值原因")

    def test_13_value_rejects_uncertainty_conflict(self):
        self.payload["metric"]["points"][0]["pending_reason"]="尚未确认"
        self.rejects("不应同时")

    def test_14_discards_formula_style_category_by_rejecting_input(self):
        self.payload["metric"]["points"][0]["label"]="=1+1"
        self.rejects("像公式/外链")

    def test_15_label_casefold(self):
        self.english()
        self.payload["metric"]["points"][1]["label"]="PILOT"
        self.rejects("标签重复")

    def test_16_rejects_exponent_instead_of_reinterpreting(self):
        self.payload["metric"]["points"][0]["value"]="1e4"
        self.rejects("精确十进制")

    def test_17_rejects_json_nan(self):
        self.rejects("NaN",raw=b'{"value": NaN}')

    def test_18_rejects_duplicate_json_key(self):
        self.rejects("重复字段",raw=b'{"title":"a","title":"b"}')

    def test_19_rejects_source_limit(self):
        self.payload["sources"]=[{"id":f"S{i}","title":"Test","locator":"Page one"} for i in range(7)]
        self.rejects("来源 数量")

    def test_20_rejects_row_limit(self):
        self.payload["metric"]["points"]*=3
        self.rejects("指标点 数量")

    def test_21_rejects_input_size(self):
        self.rejects("128 KiB",raw=b"x"*(128*1024+1))

    def test_22_controls_rejected(self):
        self.payload["title"]="Title\nnot a second line"
        self.rejects("无控制字符")

    def test_23_long_text_layout_fails_before_output(self):
        self.payload["title"]="测"*54
        self.rejects("排版|放不下|缩短|版面")

    def test_24_rejects_unknown_path_fields_without_reading(self):
        marker=self.dir/"not_selected.txt"
        marker.write_text("PRIVATE-SYNTHETIC-ONLY")
        self.payload["attachment"]=str(marker)
        result=self.rejects("未定义字段")
        self.assertNotIn("PRIVATE-SYNTHETIC-ONLY",result.stderr+result.stdout)
        self.assertEqual(marker.read_text(),"PRIVATE-SYNTHETIC-ONLY")

    def test_25_rejects_symlink_file(self):
        target=self.dir/"input.json"
        target.write_text(json.dumps(self.payload))
        link=self.dir/"link.json"
        try:
            link.symlink_to(target)
        except OSError as exc:
            self.skipTest("Host cannot create a test symlink: "+str(exc))
        self.rejects("非符号链接",path=link)

    def test_26_existing_output_not_overwritten(self):
        self.out.mkdir(); marker=self.out/"brief.pptx";marker.write_text("preserve")
        result=self.invoke(report=False)
        self.assertEqual(result.returncode,2)
        self.assertIn("不覆盖",result.stderr)
        self.assertEqual(marker.read_text(),"preserve")

    def test_27_relative_output_rejected(self):
        self.rejects("新建绝对目录",out=Path("new-output"))
        self.assertFalse((self.dir/"new-output").exists())

    def test_28_local_permissions_and_source_unchanged(self):
        path=self.dir/"input.json";data=json.dumps(self.payload).encode();path.write_bytes(data)
        self.invoke(path=path)
        self.assertEqual(path.read_bytes(),data)
        if os.name=="posix":
            self.assertEqual(stat.S_IMODE(self.out.stat().st_mode),0o700)
            self.assertEqual(stat.S_IMODE((self.out/"brief.pptx").stat().st_mode),0o600)
            self.assertEqual(stat.S_IMODE((self.out/"qa.json").stat().st_mode),0o600)

    def test_29_csv_missing_columns(self):
        self.payload["metric"]["points"]=[]
        self.rejects("表头",csv="label,value,source\ntrial,23,S1\n")

    def test_30_linklike_source_rendered_as_text_not_a_link(self):
        self.payload["sources"][0]["locator"]="https://example.invalid/not-fetched"
        rec=self.invoke()
        self.assertEqual(rec["native_charts"],1)
        self.assertIn("https://example.invalid/not-fetched",inspect(self.out/"brief.pptx")[1])

    def test_31_pdf_invalid_path_has_no_fake_ppt(self):
        self.rejects("本机已安装",extra=("--pdf-with","soffice"))

    def test_32_pdf_visual_smoke(self):
        binary=os.environ.get("QA_SOFFICE")
        if not binary:self.skipTest("Set QA_SOFFICE to a trusted absolute local LibreOffice path")
        rec=self.invoke(demo=True,extra=("--pdf-with",binary))
        data=(self.out/"brief.pdf").read_bytes()
        self.assertTrue(rec["pdf_preview"] and data.startswith(b"%PDF-"))
        import shutil
        if shutil.which("pdfinfo"):
            info=subprocess.check_output(["pdfinfo",str(self.out/"brief.pdf")],text=True)
            self.assertRegex(info,r"(?m)^Pages:\s+7\s*$")

    def test_33_unused_source_omitted(self):
        self.payload["sources"].append({"id":"S9","title":"Unused source","locator":"Unused snippet"})
        rec=self.invoke()
        self.assertEqual(rec["sources_used"],["S1","S2"])
        self.assertNotIn("Unused snippet",inspect(self.out/"brief.pptx")[1])

    def test_34_actual_max_six_numeric_points(self):
        self.english()
        self.payload["metric"]["points"]=[
            {"label":f"Set {x}","value":str(x),"source":"S1","pending_reason":None}
            for x in range(1,7)
        ]
        rec=self.invoke()
        self.assertEqual(rec["native_charts"],1)
        self.assertEqual(len(inspect(self.out/"brief.pptx")[2][0][0]),6)


if __name__=="__main__":
    unittest.main(verbosity=2)
