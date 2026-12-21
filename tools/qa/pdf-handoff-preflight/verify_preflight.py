#!/usr/bin/env python3
"""Run the user-facing entry from the final ZIP, only with synthetic PDFs."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from pypdf import PdfWriter, __version__ as pypdf_version
from pypdf.generic import (
    ArrayObject as A, BooleanObject as B, DecodedStreamObject as Stream,
    DictionaryObject as D, NameObject as N, NumberObject as I, TextStringObject as T,
)

ROOT = Path(__file__).resolve().parents[3]
SLUG = "pdf-handoff-preflight"
ZIP = ROOT / "skills" / SLUG / (SLUG+"-1.0.0.zip")
MEMBERS = {"SKILL.md", "release.json", "scripts/preflight.py", "references/demo.pdf",
           "references/requirements.txt", "references/scope.md"}


def d(*pairs):
    return D({N(k): v for k, v in pairs})


def assoc(w):
    child = Stream()
    child.set_data(b"SYNTHETIC-NEVER-READ-ATTACHED-CONTENT")
    child[N("/Type")] = N("/EmbeddedFile")
    return d(("/Type", N("/Filespec")), ("/F", T("SYNTHETIC-NOT-IN-REPORT.txt")),
             ("/EF", d(("/F", w._add_object(child)))))


def annotation(w, subtype):
    m = d(("/Type", N("/Annot")), ("/Subtype", N(subtype)),
          ("/Rect", A([I(10), I(12), I(50), I(45)])),
          ("/Contents", T("SYNTHETIC-NEVER-ECHO-ANNOTATION")))
    if subtype == "/FileAttachment":
        m[N("/FS")] = w._add_object(assoc(w))
    if subtype == "/Link":
        m[N("/A")] = d(("/S", N("/URI")), ("/URI", T("https://example.invalid/SYNTHETIC-NEVER-OPEN")))
    return w._add_object(m)


def image(w, mask=False):
    x = Stream()
    x.set_data(b"\0")
    for k,v in (("/Type", N("/XObject")), ("/Subtype", N("/Image")), ("/Width", I(1)),
                ("/Height", I(1)), ("/BitsPerComponent", I(1 if mask else 8))):
        x[N(k)] = v
    if mask:
        x[N("/ImageMask")] = B(True)
    else:
        x[N("/ColorSpace")] = N("/DeviceGray")
    return w._add_object(x)


class FinalZip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if pypdf_version != "7.4.2":
            raise RuntimeError("Run in a venv with the test requirements; expected pypdf==7.4.2")
        cls.tmp = TemporaryDirectory(prefix="pdf-preflight-final-")
        cls.addClassCleanup(cls.tmp.cleanup)
        root = Path(cls.tmp.name)
        with zipfile.ZipFile(ZIP) as z:
            expected = {SLUG+"/"+x for x in MEMBERS}
            actual = z.namelist()
            if z.testzip() is not None or set(actual)!=expected or len(actual)!=len(expected):
                raise RuntimeError("ZIP members or CRC do not match the release layout")
            for n in actual:
                target = root / n
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(n))
        cls.pkg = root / SLUG
        cls.entry = cls.pkg / "scripts" / "preflight.py"
        cls.demo = cls.pkg / "references" / "demo.pdf"

    def setUp(self):
        folder = TemporaryDirectory(prefix="case-", dir=self.tmp.name)
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.out = self.dir/"test output"

    def write(self, customize=None, name="稿件 SYNTHETIC-NOT-IN-REPORT.pdf"):
        w = PdfWriter()
        p = w.add_blank_page(180,120)
        if customize:
            customize(w,p)
        path = self.dir/name
        with path.open("wb") as f:
            w.write(f)
        return path

    def invoke(self,*args):
        return subprocess.run([sys.executable,"-I","-B",str(self.entry),*map(str,args)],
                              cwd=self.dir,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              check=False,text=True,encoding="utf-8",timeout=50)

    def report(self,*paths):
        switches = ["--demo"] if not paths else [v for p in paths for v in ("--pdf",p)]
        q = self.invoke(*switches,"--output-dir",self.out)
        self.assertEqual(q.returncode,0,q.stderr)
        m = (self.out/"report.md").read_text(encoding="utf-8")
        s = (self.out/"report.json").read_text(encoding="utf-8")
        for secret in ("SYNTHETIC-","example.invalid",str(self.dir),str(self.pkg)):
            self.assertNotIn(secret,m+s+q.stdout+q.stderr)
        self.assertEqual(q.stderr,"")
        r = json.loads(s)
        self.assertEqual(set(json.loads(q.stdout)),{"states"})
        self.assertEqual(len(r["documents"]),len(paths) or 1)
        return r, m

    def one(self,p):
        return self.report(p)[0]["documents"][0]

    def test_manifest_metadata(self):
        a = json.loads((self.pkg/"release.json").read_text())
        self.assertEqual(a["name"],SLUG)
        self.assertEqual(a["version"],"1.0.0")
        self.assertEqual(a["displayName"]["zh"],"PDF 发出前检查")
        self.assertIn("name: "+SLUG,(self.pkg/"SKILL.md").read_text(encoding="utf-8"))

    def test_synthetic_demo_expected(self):
        r,m = self.report()
        v = r["documents"][0]
        self.assertIs(r["synthetic_demo"],True)
        self.assertEqual(v["state"],"review")
        self.assertEqual(v["page_objects_read"],4)
        self.assertEqual(v["document"]["embedded_files_name_tree"],{"entries":1,"declared_embedded":1})
        self.assertEqual(v["page_details"][0]["annotations"],{"markup":1})
        self.assertEqual([p["page"] for p in v["page_details"]
                          if p["image_resource_evidence"]["image_page_candidate"]],[2])
        self.assertIn("不等于扫描件或无文字层",m)
        self.assertIn("未见标记不等于已脱敏",m)

    def test_demo_duplicates_repository_fixture(self):
        self.assertEqual(self.demo.read_bytes(),(Path(__file__).parent/"samples"/"demo.pdf").read_bytes())

    def test_blank_is_bounded_no_indicators(self):
        v = self.one(self.write())
        self.assertEqual(v["state"],"no_indicators")
        self.assertEqual(v["page_objects_read"],1)
        self.assertEqual(v["page_details"][0]["annotations"],{})
        self.assertFalse(v["page_details"][0]["image_resource_evidence"]["image_page_candidate"])

    def test_sha_matches_and_input_unchanged(self):
        p = self.write()
        original = p.read_bytes()
        self.assertEqual(self.one(p)["sha256"],hashlib.sha256(original).hexdigest())
        self.assertEqual(p.read_bytes(),original)

    def test_outputs_only_report_pair(self):
        self.report()
        self.assertEqual({p.name for p in self.out.iterdir()},{"report.md","report.json"})

    @unittest.skipUnless(os.name=="posix","POSIX permission bits only")
    def test_output_modes_private(self):
        self.report()
        self.assertEqual(stat.S_IMODE(self.out.stat().st_mode) & 0o077,0)
        self.assertTrue(all(stat.S_IMODE(p.stat().st_mode) & 0o077 == 0 for p in self.out.iterdir()))

    def test_valid_then_missing_then_valid(self):
        a = self.write()
        r,_ = self.report(self.demo,self.dir/"missing.pdf",a)
        self.assertEqual([x["state"] for x in r["documents"]],["review","not_checked","no_indicators"])
        self.assertEqual([x["id"] for x in r["documents"]],["P001","P002","P003"])

    def test_wrong_extension(self):
        self.assertIn("wrong_extension",self.one(self.write(name="test.txt"))["unknowns"])

    def test_missing_file(self):
        self.assertEqual(self.one(self.dir/"absent.pdf")["unknowns"],["input_unreadable"])

    def test_folder_is_not_input(self):
        p=self.dir/"folder.pdf";p.mkdir()
        self.assertEqual(self.one(p)["unknowns"],["input_unreadable"])

    def test_symbolic_input_rejected(self):
        p=self.dir/"alias.pdf"
        try:
            p.symlink_to(self.demo)
        except OSError:
            self.skipTest("symbolic links unavailable")
        self.assertEqual(self.one(p)["unknowns"],["input_unreadable"])

    def test_oversized_is_unchecked(self):
        p=self.dir/"long.pdf"
        with p.open("wb") as f:
            f.truncate(24*1024*1024+1)
        self.assertEqual(self.one(p)["unknowns"],["input_limit"])

    def test_fake_pdf(self):
        p=self.dir/"bad.pdf";p.write_bytes(b"SYNTHETIC-NOT-PDF")
        self.assertEqual(self.one(p)["unknowns"],["invalid_pdf"])

    def test_pdf_header_but_incomplete(self):
        p=self.dir/"header.pdf";p.write_bytes(b"%PDF-1.7\n%%EOF\n")
        self.assertEqual(self.one(p)["unknowns"],["invalid_pdf"])

    def test_encrypted_not_attempted(self):
        q=self.write(lambda w,p:w.encrypt("synthetic-value-not-a-real-secret",algorithm="RC4-128"))
        v=self.one(q)
        self.assertEqual(v["unknowns"],["encrypted_not_checked"])
        self.assertEqual(v["page_objects_read"],0)

    def test_reject_existing_output(self):
        self.out.mkdir()
        original=self.out/"report.md";original.write_text("untouched")
        r=self.invoke("--demo","--output-dir",self.out)
        self.assertNotEqual(r.returncode,0)
        self.assertEqual(original.read_text(),"untouched")

    def test_reject_over_six_inputs(self):
        r=self.invoke(*[v for _ in range(7) for v in ("--pdf",self.demo)],"--output-dir",self.out)
        self.assertNotEqual(r.returncode,0)
        self.assertFalse(self.out.exists())

    def test_accept_six_inputs(self):
        r,_=self.report(*([self.demo]*6))
        self.assertEqual([v["id"] for v in r["documents"]],["P001","P002","P003","P004","P005","P006"])

    def test_output_relative_rejected(self):
        self.assertNotEqual(self.invoke("--demo","--output-dir","relative").returncode,0)
        self.assertFalse((self.dir/"relative").exists())

    def test_input_relative_rejected(self):
        self.assertNotEqual(self.invoke("--pdf","relative.pdf","--output-dir",self.out).returncode,0)
        self.assertFalse(self.out.exists())

    def test_output_missing_parent_rejected(self):
        self.assertNotEqual(self.invoke("--demo","--output-dir",self.dir/"badparent"/"reports").returncode,0)

    def test_no_ocr_option(self):
        self.assertNotEqual(self.invoke("--demo","--ocr","--output-dir",self.out).returncode,0)
        self.assertFalse(self.out.exists())

    def test_annotation_kinds_and_no_link_target(self):
        def f(w,p):
            p[N("/Annots")]=A([annotation(w,s) for s in ("/Link","/Redact","/Widget","/Text","/FileAttachment","/Sound")])
        v=self.one(self.write(f));row=v["page_details"][0]
        self.assertEqual(row["annotations"],{"file_attachment":1,"link":1,"markup":1,"other":1,"redact_marker":1,"widget":1})
        self.assertEqual(row["attachment_annotations_declaring_embedded"],1)

    def test_annotation_partial_preserves_readable_comments(self):
        def f(w,p):p[N("/Annots")]=A([annotation(w,"/Text"),I(5)])
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"partial")
        self.assertEqual(v["page_details"][0]["annotations"],{"markup":1})
        self.assertIn("annotation_metadata_unavailable",v["page_details"][0]["unknowns"])

    def test_annotation_dictionary_where_array_required(self):
        def f(w,p):p[N("/Annots")]=D()
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"partial")
        self.assertIsNone(v["page_details"][0]["annotations"])

    def test_associated_files_at_both_levels(self):
        def f(w,p):
            ref=w._add_object(assoc(w))
            p[N("/AF")]=A([ref])
            w.root_object[N("/AF")]=A([ref])
        v=self.one(self.write(f))
        self.assertEqual(v["document"]["associated_files"],{"entries":1,"declared_embedded":1})
        self.assertEqual(v["page_details"][0]["associated_files"],{"entries":1,"declared_embedded":1})

    def test_associated_reference_without_embedded_marker(self):
        def f(w,p):
            w.root_object[N("/AF")]=A([d(("/Type",N("/Filespec")),("/F",T("SYNTHETIC-NOT-IN-REPORT")))])
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"review")
        self.assertEqual(v["document"]["associated_files"],{"entries":1,"declared_embedded":0})

    def test_malformed_attachment_name_tree(self):
        def f(w,p):
            w.root_object[N("/Names")]=d(("/EmbeddedFiles",d(("/Names",A([T("SYNTHETIC-ORPHAN")])))))
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"partial")
        self.assertIn("attachment_metadata_unavailable",v["unknowns"])
        self.assertIsNone(v["document"]["embedded_files_name_tree"])

    def test_attachment_name_tree_children(self):
        def f(w,p):
            kid=d(("/Names",A([T("SYNTHETIC-NAME"),w._add_object(assoc(w))])))
            w.root_object[N("/Names")]=d(("/EmbeddedFiles",d(("/Kids",A([w._add_object(kid)])))))
        v=self.one(self.write(f))
        self.assertEqual(v["document"]["embedded_files_name_tree"],{"entries":1,"declared_embedded":1})

    def test_associated_wrong_type_is_partial(self):
        def f(w,p):p[N("/AF")]=I(1)
        v=self.one(self.write(f))
        self.assertIn("attachment_metadata_unavailable",v["page_details"][0]["unknowns"])

    def test_over_page_limit_not_checked(self):
        def f(w,p):w.root_object["/Pages"][N("/Count")]=I(251)
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"not_checked")
        self.assertEqual(v["unknowns"],["page_limit"])
        self.assertEqual(v["page_objects_read"],0)

    def test_mismatched_page_count_not_checked(self):
        def f(w,p):w.root_object["/Pages"][N("/Count")]=I(2)
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"not_checked")
        self.assertEqual(v["unknowns"],["page_tree_unavailable"])

    def test_exactly_250_pages(self):
        def f(w,p):
            for _ in range(249):w.add_blank_page(180,120)
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"no_indicators")
        self.assertEqual(v["page_objects_read"],250)

    def test_broken_resource_does_not_mask_annotation(self):
        def f(w,p):
            p[N("/Resources")]=I(17)
            p[N("/Annots")]=A([annotation(w,"/Highlight")])
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"partial")
        self.assertEqual(v["page_details"][0]["annotations"],{"markup":1})
        self.assertIn("resource_metadata_unavailable",v["page_details"][0]["unknowns"])

    def test_mask_not_image_candidate(self):
        def f(w,p):p[N("/Resources")]=d(("/XObject",d(("/Im",image(w,True)))))
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"no_indicators")
        self.assertEqual(v["page_details"][0]["image_resource_evidence"]["nonmask_image_objects"],0)

    def test_unused_image_is_candidate_only(self):
        def f(w,p):p[N("/Resources")]=d(("/XObject",d(("/Im",image(w)))))
        v=self.one(self.write(f))
        self.assertTrue(v["page_details"][0]["image_resource_evidence"]["image_page_candidate"])
        self.assertEqual(v["state"],"review")

    def test_nested_form_resources(self):
        def f(w,p):
            form=Stream();form.set_data(b"/Im Do\n")
            form[N("/Subtype")]=N("/Form")
            form[N("/Resources")]=d(("/XObject",d(("/Im",image(w)))))
            p[N("/Resources")]=d(("/XObject",d(("/Fm",w._add_object(form)))))
        v=self.one(self.write(f))
        self.assertTrue(v["page_details"][0]["image_resource_evidence"]["image_page_candidate"])

    def test_image_and_font_are_not_image_candidate(self):
        def f(w,p):
            font=d(("/Type",N("/Font")),("/Subtype",N("/Type1")),("/BaseFont",N("/Helvetica")))
            p[N("/Resources")]=d(("/XObject",d(("/Im",image(w)))),("/Font",d(("/F1",font))))
        e=self.one(self.write(f))["page_details"][0]["image_resource_evidence"]
        self.assertEqual(e,{"nonmask_image_objects":1,"font_resources_seen":True,"image_page_candidate":False})

    def test_case_insensitive_pdf_suffix(self):
        self.assertEqual(self.one(self.write(name="demo.PDF"))["state"],"no_indicators")


    def test_recorded_report_matches_final_zip(self):
        self.report()
        guide=Path(__file__).parent/"expected"
        for name in ("report.json","report.md"):
            self.assertEqual((self.out/name).read_text(encoding="utf-8"),
                             (guide/name).read_text(encoding="utf-8"))

    def test_resource_without_subtype_unchecked(self):
        def f(w,p):
            x=Stream();x.set_data(b"")
            p[N("/Resources")]=d(("/XObject",d(("/Unclassified",w._add_object(x)))))
        v=self.one(self.write(f))
        self.assertEqual(v["state"],"partial")
        self.assertIn("resource_metadata_unavailable",v["page_details"][0]["unknowns"])

if __name__=="__main__":
    unittest.main(verbosity=2)
