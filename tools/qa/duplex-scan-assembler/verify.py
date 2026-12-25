#!/usr/bin/env python3
"""Exercise the final released ZIP's user CLI, using only synthetic pages."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
import pypdf
from pypdf.generic import (DictionaryObject as D, NameObject as N, ArrayObject as A,
                           DecodedStreamObject, NumberObject, TextStringObject)
ROOT=Path(__file__).resolve().parents[3]
SLUG="duplex-scan-assembler"
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.0.0.zip")
BASE=f"{SLUG}/skills/duplex-scan-core"
def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def pdf(path, labels, *, annotate=False, form=False, sign=False, action=False,
        names=False, encrypt=False, rotate=False, external=False, metadata=False):
    writer=pypdf.PdfWriter()
    font = writer._add_object(D({N("/Type"):N("/Font"),N("/Subtype"):N("/Type1"),
                                  N("/BaseFont"):N("/Helvetica")}))
    for i,label in enumerate(labels):
        page=writer.add_blank_page(240+10*i,320+10*i)
        if label is not None:
            page[N("/Resources")]=D({N("/Font"):D({N("/F1"):font})})
            stream=DecodedStreamObject()
            stream.set_data(("q 0.85 0.91 0.96 rg 18 25 200 240 re f Q "
                             "BT /F1 26 Tf 36 150 Td ("+label+") Tj ET").encode("ascii"))
            if external:
                stream[N("/F")]=TextStringObject("not-opened.bin")
            page[N("/Contents")]=writer._add_object(stream)
        if rotate and i==0:
            page.rotate(90); page.cropbox.lower_left=(5,10)
        if annotate and i==0:
            page[N("/Annots")]=A([writer._add_object(D({N("/Type"):N("/Annot"),N("/Subtype"):N("/Text"),
                N("/Rect"):A([NumberObject(x) for x in (10,10,30,30)]),N("/Contents"):TextStringObject("Synthetic")}))])
    if form:
        writer.root_object[N("/AcroForm")]=D({N("/Fields"):A()})
    if sign:
        writer.root_object[N("/Perms")]=D({N("/DocMDP"):writer._add_object(D({N("/Type"):N("/Sig"),N("/ByteRange"):A([NumberObject(x) for x in (0,1,2,3)])}))})
    if action:
        writer.root_object[N("/OpenAction")]=D({N("/S"):N("/JavaScript"),N("/JS"):TextStringObject("/* synthetic non-executable fixture */")})
    if names:
        writer.root_object[N("/Names")]=D()
    if metadata:
        writer.add_metadata({"/Author":"SYNTHETIC_PRIVATE"})
    if encrypt:writer.encrypt("synthetic")
    with Path(path).open("wb") as f:writer.write(f)
def labels(path):
    with Path(path).open("rb") as f:
        return [p.extract_text().strip() for p in pypdf.PdfReader(f,strict=True).pages]

class QA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=TemporaryDirectory()
        cls.temp=Path(cls.tmp.name)
        assert pypdf.__version__=="7.4.1"
        with ZipFile(ZIP) as z:
            assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
            assert all(n.startswith(SLUG+"/") and len(n.split("/"))>=2 and ".." not in n.split("/") for n in z.namelist())
            z.extractall(cls.temp)
        cls.pkg=cls.temp/SLUG; cls.skill=cls.pkg/"skills/duplex-scan-core"; cls.entry=cls.skill/"scripts/assemble.py"
        cls.demo=cls.skill/"references"
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):
        self.tmp2=TemporaryDirectory(dir=self.temp);self.addCleanup(self.tmp2.cleanup);self.work=Path(self.tmp2.name)
        self.front=self.work/"front.pdf";self.back=self.work/"back.pdf";self.out=self.work/"result"
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"])
        pdf(self.back,["PAGE 6","PAGE 4","PAGE 2"])
    def cli(self,*args,code=0):
        r=subprocess.run([sys.executable,"-I","-B",str(self.entry),*map(str,args)],cwd=self.work,capture_output=True,text=True,encoding="utf-8",timeout=100)
        self.assertEqual(r.returncode,code,r.stderr+r.stdout);self.assertNotIn("Traceback",r.stderr)
        self.assertNotIn(str(self.work),r.stdout+r.stderr);return r
    def execute(self,*extra,code=0,order="descending",out=None,front=None,back=None):
        a=front or self.front;b=back or self.back;out=out or self.out
        return self.cli("--front",a,"--back",b,"--back-order",order,"--output-dir",out,*extra,code=code)
    def assembled(self):return labels(self.out/"assembled.pdf")
    def report(self):return json.loads((self.out/"mapping.json").read_text())
    def test_01_metadata(self):
        manifest=json.loads((self.pkg/".codebuddy-plugin/plugin.json").read_text());self.assertEqual(manifest["name"],SLUG)
        self.assertEqual(manifest["version"],"1.0.0");self.assertEqual(set(manifest["author"]),{"name","email"})
        self.assertIn("@",manifest["author"]["email"]);self.assertEqual(manifest["plugin"],SLUG);self.assertEqual(manifest["expertType"],"agent")
        self.assertEqual(len(manifest["tags"]),3);self.assertEqual(manifest["categoryId"],"10-ProjectQuality")
        avatar=(self.pkg/manifest["avatar"]).read_bytes()
        self.assertEqual(avatar[:8],b"\x89PNG\r\n\x1a\n");self.assertEqual(int.from_bytes(avatar[16:20],"big"),512)
        self.assertEqual(int.from_bytes(avatar[20:24],"big"),512);self.assertLessEqual(len(avatar),500000)
        self.assertEqual(len(manifest["quickPrompts"]),3)
        self.assertEqual(manifest["quickPrompts"][0],manifest["defaultInitPrompt"]);self.assertLessEqual(len(manifest["displayName"]["zh"]),15)
        self.assertTrue(40<=len(manifest["displayDescription"]["zh"])<=50)
        self.assertTrue(all((self.pkg/p).exists() for p in manifest["agents"]+manifest["skills"]))
    def test_02_demo(self):
        self.cli("--demo","--output-dir",self.out)
        self.assertEqual(self.assembled(),[f"PAGE {i}" for i in range(1,7)])
        self.assertEqual(self.report()["page_mapping"],[
            {"output_page":i,"sheet":(i+1)//2,"source":"front" if i%2 else "back",
             "source_page":(i+1)//2 if i%2 else 4-i//2} for i in range(1,7)])
    def test_03_descending(self):
        self.execute();self.assertEqual(self.assembled(),[f"PAGE {i}" for i in range(1,7)])
    def test_04_ascending(self):
        pdf(self.back,["PAGE 2","PAGE 4","PAGE 6"]);self.execute(order="ascending")
        self.assertEqual(self.assembled(),[f"PAGE {i}" for i in range(1,7)])
    def test_05_origins_and_output_digest(self):
        a,b=digest(self.front),digest(self.back);self.execute()
        self.assertEqual((digest(self.front),digest(self.back)),(a,b))
        self.assertEqual((self.report()["front"]["sha256"],self.report()["back"]["sha256"]),(a,b))
        self.assertEqual(self.report()["output"]["sha256"],digest(self.out/"assembled.pdf"))
        self.assertEqual(self.report()["checks"]["visual_review"],"not_run")
    def test_06_missing_order(self):
        self.cli("--front",self.front,"--back",self.back,"--output-dir",self.out,code=2);self.assertFalse(self.out.exists())
    def test_07_demo_conflict(self):
        self.cli("--demo","--front",self.front,"--output-dir",self.out,code=2);self.assertFalse(self.out.exists())
    def test_08_count_mismatch(self):
        pdf(self.back,["PAGE 4","PAGE 2"]);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_09_confirmed_last_unpaired(self):
        pdf(self.back,["PAGE 4","PAGE 2"]);self.execute("--allow-unpaired-front")
        self.assertEqual(self.assembled(),[f"PAGE {i}" for i in range(1,6)])
        self.assertTrue(self.report()["unpaired_last_front"])
    def test_10_confirmed_last_unpaired_ascending(self):
        pdf(self.back,["PAGE 2","PAGE 4"]);self.execute("--allow-unpaired-front",order="ascending")
        self.assertEqual(self.assembled(),[f"PAGE {i}" for i in range(1,6)])
    def test_11_multiple_missing_even_with_allow(self):
        pdf(self.back,["PAGE 2"]);self.execute("--allow-unpaired-front",code=2);self.assertFalse(self.out.exists())
    def test_12_excess_back(self):
        pdf(self.back,["PAGE 8","PAGE 6","PAGE 4","PAGE 2"]);self.execute("--allow-unpaired-front",code=2)
        self.assertFalse(self.out.exists())
    def test_13_blank_preserved(self):
        pdf(self.front,["PAGE 1",None,"PAGE 5"]);self.execute()
        self.assertEqual(self.assembled(),["PAGE 1","PAGE 2","","PAGE 4","PAGE 5","PAGE 6"])
    def test_14_page_geometry(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],rotate=True);self.execute()
        with self.front.open("rb") as a,self.back.open("rb") as b,(self.out/"assembled.pdf").open("rb") as o:
            fp,bp,op=[pypdf.PdfReader(x).pages for x in (a,b,o)]
            expected=[fp[0],bp[2],fp[1],bp[1],fp[2],bp[0]]
            for x,y in zip(op,expected):self.assertEqual((list(x.mediabox),list(x.cropbox),x.rotation),(list(y.mediabox),list(y.cropbox),y.rotation))
    def test_15_existing_directory(self):
        self.out.mkdir();(self.out/"keep").write_text("KEEP");self.execute(code=2)
        self.assertEqual([p.name for p in self.out.iterdir()],["keep"])
    def test_16_existing_file(self):
        self.out.write_text("KEEP");self.execute(code=2);self.assertEqual(self.out.read_text(),"KEEP")
    def test_17_same_file(self):
        self.execute(back=self.front,code=2);self.assertFalse(self.out.exists())
    def test_18_same_bytes_distinct_files(self):
        shutil.copyfile(self.front,self.back);self.execute(code=2);self.assertFalse(self.out.exists())
    @unittest.skipUnless(hasattr(os,"link"),"hard link unavailable")
    def test_19_hardlink(self):
        alias=self.work/"hard.pdf";os.link(self.front,alias);self.execute(back=alias,code=2);self.assertFalse(self.out.exists())
    @unittest.skipUnless(hasattr(os,"symlink"),"symlink unavailable")
    def test_20_link_input(self):
        alias=self.work/"sym.pdf";alias.symlink_to(self.front);self.execute(front=alias,code=2);self.assertFalse(self.out.exists())
    @unittest.skipUnless(hasattr(os,"symlink"),"symlink unavailable")
    def test_21_link_output_parent(self):
        alias=self.work/"sym";alias.symlink_to(self.work,target_is_directory=True);self.execute(out=alias/"new",code=2)
        self.assertFalse((self.work/"new").exists())
    def test_22_relative(self):
        self.execute(front="front.pdf",code=2);self.assertFalse(self.out.exists())
    def test_23_missing_parent(self):
        self.execute(out=self.work/"missing"/"out",code=2);self.assertFalse(self.out.exists())
    def test_24_encrypted(self):
        pdf(self.back,["PAGE 6","PAGE 4","PAGE 2"],encrypt=True);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_25_sign(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],sign=True);self.assertIn("签名",self.execute(code=2).stderr);self.assertFalse(self.out.exists())
    def test_26_form(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],form=True);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_27_annotation(self):
        pdf(self.back,["PAGE 6","PAGE 4","PAGE 2"],annotate=True);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_28_action(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],action=True);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_29_name_tree(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],names=True);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_30_external_file_stream(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],external=True);self.execute(code=2);self.assertFalse(self.out.exists())
    def test_31_corrupt(self):
        self.front.write_bytes(b"%PDF-1.7\nINVALID");self.execute(code=2);self.assertFalse(self.out.exists())
    def test_32_empty(self):
        self.back.write_bytes(b"");self.execute(code=2);self.assertFalse(self.out.exists())
    def test_33_metadata_and_mapping_privacy(self):
        pdf(self.front,["PAGE 1","PAGE 3","PAGE 5"],metadata=True);self.execute()
        self.assertNotIn("SYNTHETIC_PRIVATE",str(pypdf.PdfReader(str(self.out/"assembled.pdf")).metadata))
        self.assertNotIn("PAGE 1",(self.out/"mapping.json").read_text())
        self.assertNotIn(str(self.work),(self.out/"mapping.json").read_text())
    def test_34_unicode_paths(self):
        front=self.work/"正面 资料.pdf";back=self.work/"背面 资料.pdf";self.front.rename(front);self.back.rename(back)
        self.execute(front=front,back=back);self.assertEqual(self.assembled()[0],"PAGE 1")
    def test_35_no_source_mutation_on_failure(self):
        a,b=digest(self.front),digest(self.back);self.cli("--front",self.front,"--back",self.back,"--back-order","unknown","--output-dir",self.out,code=2)
        self.assertEqual((digest(self.front),digest(self.back)),(a,b));self.assertFalse(self.out.exists())
    def test_36_single_pair(self):
        pdf(self.front,["PAGE 1"]);pdf(self.back,["PAGE 2"]);self.execute()
        self.assertEqual(self.assembled(),["PAGE 1","PAGE 2"])
    @unittest.skipUnless(shutil.which("pdftoppm"),"Poppler unavailable; no render comparison")
    def test_37_rendered_pixels_match_each_source(self):
        self.execute()
        def image(pdf,idx):
            r=subprocess.run(["pdftoppm","-r","72","-f",str(idx),"-l",str(idx),"-singlefile",str(pdf)],
                             capture_output=True,timeout=20,check=True)
            return r.stdout
        for row in self.report()["page_mapping"]:
            self.assertEqual(image(self.out/"assembled.pdf",row["output_page"]),
                             image(self.front if row["source"]=="front" else self.back,row["source_page"]))

    @unittest.skipUnless(shutil.which("pdftoppm"),"Poppler unavailable; no render comparison")
    def test_38_image_only_scan_pages_preserved(self):
        def raster(filename, colors):
            writer=pypdf.PdfWriter()
            for rgb in colors:
                page=writer.add_blank_page(200,200)
                image=DecodedStreamObject()
                image.set_data(bytes(rgb)*4)
                image.update(D({N("/Type"):N("/XObject"),N("/Subtype"):N("/Image"),
                    N("/Width"):NumberObject(2),N("/Height"):NumberObject(2),
                    N("/ColorSpace"):N("/DeviceRGB"),N("/BitsPerComponent"):NumberObject(8)}))
                page[N("/Resources")]=D({N("/XObject"):D({N("/Scan"):writer._add_object(image)})})
                stream=DecodedStreamObject();stream.set_data(b"q 180 0 0 180 10 10 cm /Scan Do Q")
                page[N("/Contents")]=writer._add_object(stream)
            with filename.open("wb") as out:writer.write(out)
        raster(self.front,[(230,110,70),(65,170,130)])
        raster(self.back,[(160,90,200),(20,120,220)])
        self.execute()
        def pixel_data(path,idx):
            return subprocess.run(["pdftoppm","-r","72","-f",str(idx),"-l",str(idx),"-singlefile",str(path)],
                capture_output=True,timeout=20,check=True).stdout
        for row in self.report()["page_mapping"]:
            original=self.front if row["source"]=="front" else self.back
            self.assertEqual(pixel_data(self.out/"assembled.pdf",row["output_page"]),pixel_data(original,row["source_page"]))
        self.assertEqual(self.assembled(),[""]*4)
    def test_39_oversize_input(self):
        with self.front.open("r+b") as handle:handle.truncate(48*1024**2+1)
        self.execute(code=2);self.assertFalse(self.out.exists())
    def test_40_page_cap(self):
        pdf(self.front,[None]*501);self.execute(code=2);self.assertFalse(self.out.exists())

if __name__=="__main__":unittest.main(verbosity=2)
