#!/usr/bin/env python3
"""Run 36 acceptance tests from the actually packaged WorkBuddy Skill."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

SLUG="xlsx-handoff-preflight"
ROOT=Path(__file__).resolve().parents[3]
ZIP=ROOT/"skills"/SLUG/(SLUG+"-1.0.0.zip")

S="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P="http://schemas.openxmlformats.org/package/2006/relationships"
CT="http://schemas.openxmlformats.org/package/2006/content-types"
T="http://schemas.microsoft.com/office/spreadsheetml/2018/threadedcomments"
T_TYPE="http://schemas.microsoft.com/office/2017/10/relationships/threadedComment"
XLSX="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
WB="xl/workbook.xml"; WB_R="xl/_rels/workbook.xml.rels"
SH="xl/worksheets/sheet1.xml"; SH_R="xl/worksheets/_rels/sheet1.xml.rels"


def links(*rows):
    return f'<Relationships xmlns="{P}">'+"".join(
        f'<Relationship Id="{i}" Type="{R+"/"+kind if "://" not in kind else kind}" Target="{target}"'+
        (' TargetMode="External"/>' if ext else '/>') for i,kind,target,ext in rows)+'</Relationships>'


def book(sheet_xml="",wb_xml="",sheet_decl='<sheet name="DemoHiddenName" sheetId="1" r:id="x1"/>',ns=S):
    return {"[Content_Types].xml":f'<Types xmlns="{CT}"><Override PartName="/{WB}" ContentType="{XLSX}"/></Types>',
        "_rels/.rels":links(("r","officeDocument",WB,False)),
        WB:f'<workbook xmlns="{ns}" xmlns:r="{R}"><sheets>{sheet_decl}</sheets>{wb_xml}</workbook>',
        WB_R:links(("x1","worksheet","worksheets/sheet1.xml",False)),
        SH:f'<worksheet xmlns="{ns}" xmlns:r="{R}">{sheet_xml or "<sheetData/>"}</worksheet>'}


class Shipping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp=tempfile.TemporaryDirectory(prefix="xlsx-check-release-")
        cls.addClassCleanup(tmp.cleanup);cls.tmp=Path(tmp.name)
        with ZipFile(ZIP) as z:
            expected={SLUG+"/"+n for n in ("SKILL.md","release.json","scripts/preflight.py","references/scope.md","references/demo.xlsx")}
            assert set(z.namelist())==expected and len(z.namelist())==len(expected)
            assert z.testzip() is None
            for f in z.infolist():
                p=PurePosixPath(f.filename)
                assert not p.is_absolute() and ".." not in p.parts and not stat.S_ISLNK(f.external_attr>>16)
            z.extractall(cls.tmp)
        cls.pkg=cls.tmp/SLUG;cls.entry=cls.pkg/"scripts"/"preflight.py";cls.demo=cls.pkg/"references"/"demo.xlsx"

    def setUp(self):
        self.root=self.tmp/self._testMethodName;self.root.mkdir()
        self.out=self.root/"new-output";self.i=0

    def write(self,parts=None,name=None):
        self.i+=1;p=self.root/(name or f"local-private-{self.i}.xlsx")
        with ZipFile(p,"w",compression=8) as z:
            for k,v in (parts or book()).items():z.writestr(k,v)
        return p

    def launch(self,files=(),demo=False,out=None,extra=()):
        cmd=[sys.executable,"-I","-B",str(self.entry),"--output-dir",str(out or self.out)]
        if demo:cmd.append("--demo")
        for p in files:cmd.extend(("--workbook",str(p)))
        return subprocess.run(cmd+list(extra),cwd=self.root,capture_output=True,text=True,timeout=20)

    def check(self,files=(),demo=False):
        r=self.launch(files,demo)
        self.assertEqual(r.returncode,0,r.stderr);self.assertNotIn(str(self.root),r.stdout)
        self.assertEqual({p.name for p in self.out.iterdir()},{"report.md","report.json"})
        return json.loads((self.out/"report.json").read_bytes())["workbooks"]

    def inspect(self,map=None):
        return self.check((self.write(map),))[0]

    @staticmethod
    def flags(r):
        return {f["code"] for f in r["findings"]}

    @staticmethod
    def gaps(r):
        return {f["code"] for f in r["not_fully_inspected"]}

    @staticmethod
    def first(r,k):
        return next(f for f in r["findings"] if f["code"]==k)

    def test_01_workbuddy_release_and_frontmatter(self):
        d=json.loads((self.pkg/"release.json").read_bytes())
        self.assertEqual(d,{"name":SLUG,"version":"1.0.0","displayName":{"zh":"Excel 发出前检查","en":"Excel Handoff Preflight"}})
        fm=(self.pkg/"SKILL.md").read_text().split("---\n")[1]
        self.assertIn("display_name: Excel 发出前检查",fm);self.assertIn("examples_zh:",fm)
        self.assertNotIn("allowed-tools",fm)

    def test_02_demo_real_openpyxl_generated_book(self):
        r=self.check(demo=True)[0]
        self.assertEqual((r["total_sheet_objects"],r["inspected_worksheets"],r["final_state"]),(3,3,"review"))
        self.assertEqual(self.first(r,"hidden_rows")["ranges"],[[8,9]])
        self.assertEqual(self.first(r,"hidden_columns")["ranges"],[["D","F"]])
        self.assertEqual(self.first(r,"classic_notes")["cells"],["C4"])
        self.assertEqual(self.first(r,"external_hyperlinks")["cells"],["B2"])
        self.assertEqual(self.first(r,"hidden_sheet")["location"],"S002")
        self.assertEqual(self.first(r,"very_hidden_sheet")["location"],"S003")

    def test_03_raw_demo_metadata_never_written(self):
        self.check(demo=True)
        both="".join(x.read_text() for x in self.out.iterdir())
        for x in ("合成作者","合成批注，仅定位","合成外发清单","合成样例单元格","合成内部备注","合成深度隐藏","example.invalid","demo.xlsx"):
            self.assertNotIn(x,both)

    def test_04_no_indicators_is_not_clear_to_share(self):
        r=self.inspect()
        self.assertEqual(r["final_state"],"no_indicators")
        self.assertEqual(r["findings"],[])
        self.assertIn("不能当作已脱敏",(self.out/"report.md").read_text())

    def test_05_missing_mixed_inputs_do_not_drop_good_rows(self):
        r=self.check((self.root/"missing.xlsx",self.write()))
        self.assertEqual([x["final_state"] for x in r],["not_checked","no_indicators"])
        self.assertEqual([x["id"] for x in r],["W001","W002"])

    def test_06_malformed_zip_is_not_checked(self):
        p=self.root/"corrupt.xlsx";p.write_bytes(b"not a ZIP")
        r=self.check((p,))[0];self.assertIn("bad_archive",self.gaps(r));self.assertEqual("not_checked",r["final_state"])

    def test_07_other_extensions_never_read(self):
        p=self.write(name="ordinary.xlsm")
        r=self.check((p,))[0];self.assertIn("extension_unsupported",self.gaps(r));self.assertIsNone(r["sha256"])

    def test_08_dir_is_not_read(self):
        p=self.root/"dir.xlsx";p.mkdir()
        r=self.check((p,))[0];self.assertIn("not_regular_or_unreadable",self.gaps(r));self.assertIsNone(r["sha256"])

    def test_09_symbolic_link_not_read(self):
        p=self.root/"link.xlsx"
        try:p.symlink_to(self.write())
        except OSError:self.skipTest("Cannot create a file-level symlink on this OS")
        r=self.check((p,))[0];self.assertIn("not_regular_or_unreadable",self.gaps(r));self.assertIsNone(r["sha256"])

    def test_10_file_size_limit_checked_before_fingerprinting(self):
        p=self.root/"large.xlsx"
        with p.open("wb") as f:f.truncate(32*1024**2+1)
        r=self.check((p,))[0];self.assertIn("input_limit",self.gaps(r));self.assertIsNone(r["sha256"])

    def test_11_mime_type_is_checked_not_extension_alone(self):
        a=book();a["[Content_Types].xml"]=a["[Content_Types].xml"].replace(XLSX,"unknown/spreadsheet+xml")
        r=self.inspect(a);self.assertIn("ambiguous_workbook",self.gaps(r));self.assertEqual(r["final_state"],"not_checked")

    def test_12_workbook_entry_must_resolve_uniquely(self):
        a=book();a["_rels/.rels"]=links(("a","officeDocument",WB,False),("b","officeDocument",WB,False))
        r=self.inspect(a);self.assertIn("ambiguous_workbook",self.gaps(r))

    def test_13_relatively_named_opc_path_resolves(self):
        a=book();a[WB_R]=links(("x1","worksheet","/xl/worksheets/sheet1.xml",False))
        self.assertEqual(self.inspect(a)["inspected_worksheets"],1)

    def test_14_unsupported_xml_encoding_is_partial(self):
        a=book();a[SH]=a[SH].encode("utf-16")
        r=self.inspect(a);self.assertIn("invalid_xml",self.gaps(r));self.assertEqual(r["final_state"],"partial")

    def test_15_malformed_sheet_blocks_claimed_pass_only_where_needed(self):
        a=book();a[SH]='<worksheet'
        r=self.inspect(a);self.assertEqual(r["final_state"],"partial");self.assertIn("invalid_xml",self.gaps(r))

    def test_16_open_xml_relationship_is_missing(self):
        a=book();a.pop(SH)
        r=self.inspect(a);self.assertEqual(r["final_state"],"partial");self.assertIn("missing_part",self.gaps(r))

    def test_17_shared_sheet_target_not_counted_twice(self):
        a=book(sheet_decl='<sheet name="X" r:id="x1"/><sheet name="Y" r:id="x2"/>')
        a[WB_R]=links(("x1","worksheet","worksheets/sheet1.xml",False),("x2","worksheet","worksheets/sheet1.xml",False))
        r=self.inspect(a);self.assertEqual(r["total_sheet_objects"],2);self.assertEqual(r["inspected_worksheets"],1)
        self.assertIn("invalid_relationship",self.gaps(r))

    def test_18_visibility_unknown_kept_as_a_gap(self):
        r=self.inspect(book(sheet_decl='<sheet name="X" r:id="x1" state="unknown"/>'))
        self.assertEqual(r["final_state"],"partial");self.assertIn("sheet_visibility_unknown",self.gaps(r))

    def test_19_default_hidden_is_not_extrapolated(self):
        r=self.inspect(book('<sheetFormatPr zeroHeight="1"/><sheetData><row r="4" hidden="1"/></sheetData>'))
        self.assertIn("default_hidden_rows",self.flags(r));self.assertEqual(self.first(r,"hidden_rows")["count"],1)

    def test_20_row_ranges_merge_only_adjacent_intervals(self):
        r=self.inspect(book('<sheetData><row r="5" hidden="false"/><row r="4" hidden="true"/><row r="2" hidden="1"/><row r="3" hidden="1"/><row r="8" hidden="1"/></sheetData>'))
        self.assertEqual(self.first(r,"hidden_rows")["ranges"],[[2,4],[8,8]])

    def test_21_last_excel_column_boundary_preserved(self):
        r=self.inspect(book('<cols><col min="16383" max="16384" hidden="1"/></cols><sheetData/>'))
        self.assertEqual(self.first(r,"hidden_columns")["ranges"],[["XFC","XFD"]])

    def test_22_column_range_out_of_bounds_or_reversed_is_partial(self):
        r=self.inspect(book('<cols><col min="5" max="4" hidden="1"/></cols>'))
        self.assertIn("worksheet_metadata_invalid",self.gaps(r));self.assertEqual(r["final_state"],"partial")

    def test_23_hidden_name_count_without_formula(self):
        r=self.inspect(book(wb_xml='<definedNames><definedName name="SECRET_NAME" hidden="1">SECRET_FORMULA</definedName><definedName name="visible" hidden="0">Unused</definedName></definedNames>'))
        self.assertEqual(self.first(r,"hidden_names")["count"],1)
        self.assertNotIn("SECRET_",(self.out/"report.json").read_text())

    def test_24_threaded_comments_located_without_author_or_text(self):
        a=book();a[SH_R]=links(("c",T_TYPE,"../threadedComments/tc.xml",False))
        a["xl/threadedComments/tc.xml"]=f'<ThreadedComments xmlns="{T}"><threadedComment ref="A2" personId="MOCK-SECRET-ID"><text>MOCK-SECRET-TEXT</text></threadedComment><threadedComment ref="A2"><text>Second</text></threadedComment></ThreadedComments>'
        r=self.inspect(a);f=self.first(r,"threaded_comments")
        self.assertEqual((f["count"],f["cells"]),(2,["A2"]))
        self.assertNotIn("MOCK-SECRET",(self.out/"report.json").read_text())

    def test_25_bad_comment_refs_can_never_echo_text(self):
        a=book();a[SH_R]=links(("c","comments","../a.xml",False))
        a["xl/a.xml"]=f'<comments xmlns="{S}"><commentList><comment ref="SECRET_OR_INVALID"><text>Not reported</text></comment></commentList></comments>'
        r=self.inspect(a);self.assertIn("comment_metadata_invalid",self.gaps(r))
        self.assertEqual(self.first(r,"classic_notes")["cells"],[])
        self.assertNotIn("SECRET_OR_INVALID",(self.out/"report.json").read_text())

    def test_26_declared_but_missing_comment_never_records_zero(self):
        a=book();a[SH_R]=links(("m","comments","../not-here.xml",False))
        r=self.inspect(a);self.assertEqual(r["final_state"],"partial");self.assertIsNone(self.first(r,"classic_notes")["count"])

    def test_27_document_location_internal_not_external_hyperlink(self):
        r=self.inspect(book('<hyperlinks><hyperlink ref="A1" location="A2"/></hyperlinks>'))
        self.assertNotIn("external_hyperlinks",self.flags(r))

    def test_28_external_source_reference_does_not_open_source(self):
        a=book(wb_xml='<externalReferences><externalReference r:id="ex"/></externalReferences>')
        a[WB_R]=links(("x1","worksheet","worksheets/sheet1.xml",False),("ex","externalLink","externalLinks/ext.xml",False))
        a["xl/externalLinks/ext.xml"]=b"intentionally not parsed: synthetic private cache"
        a["xl/externalLinks/_rels/ext.xml.rels"]=links(("t","externalLinkPath","https://example.invalid/only-test",True))
        r=self.inspect(a)
        self.assertEqual(self.first(r,"external_workbook_references")["count"],1)
        self.assertEqual(self.first(r,"external_relationships")["by_type"],{"externalLinkPath":1})
        result=(self.out/"report.json").read_text()
        self.assertNotIn("synthetic private cache",result);self.assertNotIn("example.invalid",result)

    def test_29_conn_and_embed_inventory_only(self):
        a=book();a["xl/connections.xml"]="FAKE DATA NOT LOADED";a["xl/embeddings/test.bin"]="FAKE OBJECT NOT OPENED"
        r=self.inspect(a)
        self.assertTrue({"data_connection_markers","embedded_object_markers"}<=self.flags(r))
        self.assertNotIn("FAKE",(self.out/"report.json").read_text())

    def test_30_chart_sheet_only_reports_not_checked(self):
        a=book();a[WB_R]=links(("x1","chartsheet","chartsheets/sheet1.xml",False))
        r=self.inspect(a)
        self.assertEqual(r["final_state"],"partial");self.assertIn("sheet_nonworksheet",self.gaps(r))

    def test_31_strict_namespace_base_sheet(self):
        a=book(ns="http://purl.oclc.org/ooxml/spreadsheetml/main")
        self.assertEqual(self.inspect(a)["final_state"],"no_indicators")

    def test_32_outputs_unchanged_source_and_private_permissions(self):
        p=self.write();old=p.read_bytes()
        r=self.check((p,))[0];self.assertEqual(p.read_bytes(),old)
        self.assertEqual(r["sha256"],hashlib.sha256(old).hexdigest())
        self.assertNotIn("local-private",(self.out/"report.md").read_text())
        if os.name=="posix":
            self.assertEqual(stat.S_IMODE(self.out.stat().st_mode),0o700)
            self.assertTrue(all(stat.S_IMODE(x.stat().st_mode)==0o600 for x in self.out.iterdir()))

    def test_33_existing_output_is_not_overwritten(self):
        self.out.mkdir();p=self.out/"keep.txt";p.write_text("keep")
        r=self.launch((self.write(),));self.assertEqual(r.returncode,2);self.assertEqual(p.read_text(),"keep")

    def test_34_no_account_or_upload_option(self):
        r=self.launch((self.write(),),extra=("--upload",))
        self.assertEqual(r.returncode,2);self.assertFalse(self.out.exists())

    def test_35_sheet_xml_cap_partial(self):
        a=book();a[SH]=a[SH]+(" "*(6*1024**2))
        r=self.inspect(a);self.assertIn("xml_limit",self.gaps(r));self.assertEqual(r["final_state"],"partial")

    def test_36_optional_relations_never_interpret_cell_values(self):
        a=book('<sheetData><row r="1"><c r="B1"><f>MOCK_PRIVATE_FORMULA</f><v>MOCK_PRIVATE_VALUE</v></c></row></sheetData>')
        r=self.inspect(a)
        self.assertEqual(r["final_state"],"no_indicators")
        self.assertNotIn("MOCK_PRIVATE",(self.out/"report.json").read_text())


if __name__=="__main__":
    unittest.main(verbosity=2)
