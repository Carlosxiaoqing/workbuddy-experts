"""Offline smoke and regression tests using the actual Skill ZIP."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SLUG = "image-pdf-to-excel"
ARCHIVE = ROOT/"skills"/SLUG/(SLUG+"-1.0.1.zip")


def available():
    if not shutil.which("tesseract"):
        return False
    result = subprocess.run(["tesseract", "--list-langs"],capture_output=True,text=True,timeout=10)
    return {"chi_sim", "eng"}.issubset(result.stdout.splitlines())


def page(rows, n=1, flags=None, name="例.png"):
    return {"file":name, "page":n, "rows":rows, "unsure":flags or []}


class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = tempfile.TemporaryDirectory()
        cls.addClassCleanup(base.cleanup)
        dest = Path(base.name)
        with ZipFile(ARCHIVE) as z:
            assert not z.testzip()
            assert len(z.namelist()) == 5
            for path in z.namelist():
                assert path.startswith(SLUG+"/") and ".." not in Path(path).parts
                assert z.read(path) == (HERE/"src"/Path(path).relative_to(SLUG)).read_bytes()
            z.extractall(dest)
        cls.entry = dest/SLUG/"scripts/tables.py"
        assert cls.entry.exists()
        for item in json.loads((ROOT/"index.json").read_text("utf-8"))["skills"]:
            if item["slug"] == SLUG:
                assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == item["sha256"]
                break

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.out = self.root/"result.xlsx"

    def invoke(self,*args,ok=True):
        initial = {p:p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        result = subprocess.run([sys.executable, "-IB", self.entry, "--out", self.out, *args],
                                cwd=self.root, timeout=120, capture_output=True, text=True)
        for p, data in initial.items():
            self.assertEqual(data,p.read_bytes())
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        self.assertNotIn("Traceback",result.stderr)
        if not ok:
            self.assertEqual(set(self.root.iterdir()),set(initial))
            return
        with ZipFile(self.out) as z:
            self.assertFalse(z.testzip())
            for name in z.namelist():
                self.assertNotIn(b"<f>", z.read(name))
                self.assertNotIn(b'TargetMode="External"', z.read(name))
        self.summary = json.loads(result.stdout)
        book = load_workbook(self.out)
        self.assertEqual(book.sheetnames,["表格明细","待核对","原表合计"])
        self.assertEqual(book.worksheets[0].max_row - 1,self.summary["details"])
        self.assertTrue(all(s.freeze_panes == "B2" for s in book))
        return book.worksheets

    def read(self,*pages,ok=True):
        path = self.root/"input.json"
        path.write_text(json.dumps(pages,ensure_ascii=False),encoding="utf-8")
        return self.invoke("--transcript",path,ok=ok)

    def test_demo_reorder(self):
        a,b,c = self.invoke("--demo")
        self.assertEqual([x.value for x in a["A"]][1:],["00041","00042","00043"])
        self.assertEqual(a["B4"].fill.fgColor.rgb, "FFFFF1BC")
        self.assertEqual(b["D2"].value,"B4")
        self.assertEqual(c["K2"].value,71.5)
        self.assertEqual(self.summary,dict(pages=2,details=3,review_cells=1,total_rows=1,review_totals=1,files_without_final_total=0))

    def test_pdf(self):
        a,b,c = self.invoke(HERE/"分店报价.pdf")
        self.assertEqual([r[:5] for r in list(a.values)[1:]],[
            ("00041","苹果",3,10.5,31.5),("00042","雪梨",2,8,16),("00043","香蕉",6,4,24)])
        self.assertEqual((a["G4"].value,a["H4"].value),(2,2))
        self.assertEqual(c["E2"].value,"71.60")
        self.assertTrue(c["L2"].value.startswith("金额不符"))
        self.assertEqual(b.max_row,1)

    @unittest.skipUnless(available(), "requires Tesseract 5, chi_sim and eng")
    def test_real_ocr(self):
        a,b,c = self.invoke("--ocr","chi_sim+eng",HERE/"截图.png",HERE/"扫描.pdf",HERE/"分店报价.pdf")
        self.assertEqual(self.summary["pages"],4)
        self.assertEqual(self.summary["details"],9)
        self.assertEqual(self.summary["total_rows"],3)
        self.assertEqual(self.summary["review_totals"],1)
        self.assertEqual([c.cell(n,11).value for n in range(2,5)],[71.5]*3)
        expected = [("00041","苹果",3,10.5,31.5),("00042","雪梨",2,8,16),("00043","香蕉",6,4,24)]
        flagged = {r[3] for r in list(b.values)[1:]}
        errors = []
        for i,row in enumerate(list(a.values)[1:7],2):
            truth = expected[(i-2)%3]
            self.assertEqual((row[0],*row[2:5]),(truth[0],*truth[2:]))
            if row[1] != truth[1]:
                self.assertIn("B"+str(i),flagged)
                errors.append(i)
        print("OCR data text differences flagged:",errors)

    def test_no_automatic_ocr(self):
        self.invoke(HERE/"扫描.pdf",ok=False)

    def test_bad_language(self):
        self.invoke("--ocr","../../eng",HERE/"截图.png",ok=False)

    def test_invalid_image(self):
        f = self.root/"bad.png"
        f.write_bytes(b"not an image")
        self.invoke("--ocr","eng",f,ok=False)

    def test_formula_safety(self):
        a,b,c = self.read(page([["=1+2","金额","备注"],["=SUM(A2)","+9","<x> & \""],["@a","-42","#N/A"]],name="=1+2.png"))
        self.assertEqual(a["B3"].value,-42)
        self.assertEqual(a["C2"].value,'<x> & "')
        for k in ["A1","A2","B2","C3","D2"]:
            self.assertEqual(a[k].data_type,"s")
        self.assertEqual(a["A2"].value,"=SUM(A2)")

    def test_missing_and_unsafe_numbers(self):
        a,b,c = self.read(page([["货号","金额"],["007","0.00"],["002",""],["009","1,20"],
                               ["000","9007199254740993"],["合计","15.70"]]))
        self.assertEqual((a["A2"].value,a["B2"].value),("007",0))
        self.assertEqual(a["B5"].value,"9007199254740993")
        self.assertEqual(self.summary["review_cells"],3)
        self.assertEqual(self.summary["review_totals"],1)
        self.assertFalse(c["H2"].value)

    def test_separate_files(self):
        a,b,c = self.read(page([["货号","金额"],["001","1,000.10"],["合计","1,000.10"]]),
                          page([["金额","货号"],["3.10","001"],["","合计"]],name="2.jpg"))
        self.assertEqual([r[0] for r in list(a.values)[1:]],["001","001"])
        self.assertEqual(c["H2"].value,1000.10)
        self.assertEqual(self.summary["total_rows"],2)
        self.assertEqual(self.summary["review_totals"],1)

    def test_subtotal(self):
        a,b,c = self.read(page([["品名","金额"],["甲","0.1"],["小计","0.1"],["乙","0.2"],
                                ["小计","0.2"],["合计","0.3"]]))
        self.assertEqual(self.summary["details"],2)
        self.assertEqual(self.summary["review_totals"],0)
        self.assertEqual([r[7] for r in list(c.values)[1:]],[0.1,0.2,0.3])

    def test_multiple_grand_totals(self):
        a,b,c = self.read(page([["品名","金额"],["甲","1"],["合计","1"],["乙","2"],["合计","3"]]))
        self.assertEqual(self.summary["review_totals"],2)
        self.assertFalse(c["H2"].value)
        self.assertFalse(c["H3"].value)

    def test_multiplication(self):
        a,b,c = self.read(page([["数量","单价","金额"],["2","3.00","5.00"]]))
        self.assertIn("单价",b["G2"].value)
        self.assertEqual(a["C2"].value,5)
        self.assertEqual(a["C2"].fill.fgColor.rgb,"FFFFF1BC")

    def test_spaced_label(self):
        _,_,c = self.read(page([["品名","金额"],["甲","3"],["合　 计 ：","4"]]))
        self.assertEqual((self.summary["details"],self.summary["review_totals"]),(1,1))
        self.assertEqual(c["A2"].value,"合　 计 ：")
        self.assertEqual(c["H2"].value,3)

    def test_amount_before_label_after_reordering(self):
        a,b,c = self.read(page([["货号","品名","金额"],["001","甲","2"],["","本页小计","2"]]),
                          page([["金额","品名","货号"],["3","乙","002"],["3","本 页 小 计",""],["5.10","合计",""]],2))
        self.assertEqual((self.summary["details"],self.summary["total_rows"],self.summary["review_totals"]),(2,3,1))
        self.assertEqual([r[-2] for r in list(c.values)[1:]],[2,3,5])
        self.assertEqual(c["C4"].value,"5.10")

    def test_tax_basis_needs_review(self):
        a,b,c = self.read(page([["货号","品名","金额"],["001","甲","2"],["","价税合计","2"]]))
        self.assertEqual(self.summary["details"],1)
        self.assertEqual(self.summary["review_totals"],1)
        self.assertEqual(self.summary["files_without_final_total"],1)
        self.assertIn(c["I2"].value,(None, ""))
        self.assertIn("税费", c["J2"].value)

    def test_flagged_amount_flows_to_affected_totals_only(self):
        a,b,c = self.read(page([["品名","金额"],["甲","1"],["小计","1"],["乙","2"],["小计","2"],["合计","3"]], flags=[[2,2]]),
                          page([["品名","金额"],["丙","4"],["合计","4"]],name="其他.png"))
        self.assertEqual(self.summary["review_totals"],2)
        self.assertEqual([r[-1].startswith("待核对") for r in list(c.values)[1:]], [True,False,True,False])

    def test_uncertain_header_flows_between_pages(self):
        a,b,c = self.read(page([["品名","金额"],["甲","3"]],flags=[[1,2]]),
                          page([["金额","品名"],["2","乙"],["5","合计"]],2))
        self.assertEqual(self.summary["review_totals"],1)
        self.assertEqual(c["H2"].value,5)
        self.assertNotIn("相符",c["I2"].value)
        self.assertEqual(c["I2"].fill.fgColor.rgb,"FFFFF1BC")

    def test_uncertain_printed_amount(self):
        a,b,c = self.read(page([["品名","金额"],["甲","3"],["合计","3"]],flags=[[3,2]]))
        self.assertEqual(self.summary["review_totals"],1)
        self.assertNotIn("相符",c["I2"].value)
        self.assertEqual(c["B2"].fill.fgColor.rgb,"FFFFF1BC")

    def test_label_in_detail_not_removed(self):
        a,b,c = self.read(page([["货号","品名","金额"],["001","合计","2"],["002","合计标签","1"],["","合计","3"]]))
        self.assertEqual((self.summary["details"],self.summary["review_totals"]),(2,1))
        self.assertEqual(a["A2"].value,"001")
        self.assertIn("行类型",b["G2"].value)

    def test_subtotal_without_grand_total(self):
        a,b,c = self.read(page([["描述","金额"],["甲","3"],["小计","3"]]))
        self.assertEqual(self.summary["review_totals"],0)
        self.assertEqual(self.summary["files_without_final_total"],1)

    def test_bad_width(self):
        self.read(page([["a","b"],["1"]]),ok=False)

    def test_bad_header(self):
        self.read(page([["a","b"],["1","2"]]),page([["a","c"],["1","3"]],2),ok=False)

    def test_duplicate_header(self):
        self.read(page([["b","b"],["a","z"]]),ok=False)

    def test_nontext(self):
        self.read(page([["a","b"],[42,"b"]]),ok=False)

    def test_out_of_range(self):
        self.read(page([["a","b"],["1","2"]],flags=[[3,2]]),ok=False)

    def test_missing_page(self):
        self.read(page([["a","b"],["1","2"]],2),ok=False)

    def test_duplicate_input(self):
        self.invoke(HERE/"分店报价.pdf",HERE/"分店报价.pdf",ok=False)

    def test_unexpected_control(self):
        self.read(page([["a","b"],["1","2\x00"]]),ok=False)

    def test_no_overwrite(self):
        self.out.write_bytes(b"unchanged")
        self.invoke("--demo",ok=False)


if __name__ == "__main__":
    unittest.main()
