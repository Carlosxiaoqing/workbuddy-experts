"""Exercise the installed CLI with synthetic local files only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from openpyxl import Workbook, load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SLUG = HERE.name


class MergeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        root = Path(cls.tmp.name)
        item = next(i for i in json.loads((ROOT/"index.json").read_text())["skills"] if i["slug"] == SLUG)
        archive = ROOT/item["file"]
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == item["sha256"]
        with zipfile.ZipFile(archive) as z:
            assert len(z.namelist()) == 5 and not z.testzip()
            for name in z.namelist():
                assert name.startswith(SLUG+"/") and ".." not in Path(name).parts
                assert z.read(name) == (HERE/"src"/Path(name).relative_to(SLUG)).read_bytes()
            z.extractall(root)
        cls.entry = root/SLUG/"scripts/merge.py"

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.a = self.root/"东.xlsx"
        self.b = self.root/"西.csv"
        self.out = self.root/"结果.xlsx"
        self.book = Workbook()
        self.sheet = self.book.active
        self.sheet.title = "订单"
        self.sheet.append(["编号", "备注"])
        self.sheet.append(["007","甲"])
        self.b.write_text("金额,编号\n8,007\n9,7\n10,\n11,=1+1\n",encoding="utf-8-sig")

    def invoke(self,*args,ok=False):
        self.book.save(self.a)
        before = {p:p.read_bytes() for p in self.root.iterdir()}
        t = subprocess.run([sys.executable,"-IB",str(self.entry),*args,"--out",str(self.out)],
                           capture_output=True,text=True,timeout=15)
        for p,raw in before.items():
            self.assertEqual(raw,p.read_bytes())
        self.assertNotIn("Traceback",t.stderr)
        self.assertEqual(t.returncode,0 if ok else 2,t.stderr)
        if ok:
            return load_workbook(self.out)
        self.assertEqual(set(self.root.iterdir()), set(before))

    def check_pair(self,*extra,ok=False):
        return self.invoke(self.a,self.b,"--key","编号",*extra,ok=ok)

    def test_demo(self):
        w = self.invoke("--demo",ok=True)
        self.assertEqual(w.sheetnames,["汇总","合并明细","重复与缺号"])
        self.assertEqual(list(w["汇总"].values)[-1][2:5], (5,2,1))
        self.assertEqual(w["重复与缺号"].max_row,4)

    def test_mixed(self):
        w = self.check_pair(ok=True)
        rows = list(w["合并明细"].values)
        self.assertEqual(rows[1][2:],("订单",2,"007","甲",None))
        self.assertEqual(rows[2][2:],("CSV",2,"007",None,"8"))
        self.assertEqual([r[0] for r in rows[1:]], ["重复","重复","唯一","缺号","唯一"])
        self.assertEqual(w["合并明细"]["E6"].data_type,"s")
        self.assertEqual(w["合并明细"]["E6"].value,"=1+1")
        self.assertEqual(w["汇总"]["F2"].value,"金额")

    def test_formula(self):
        self.sheet["B2"]="=1+1"
        self.check_pair()

    def test_numeric_id(self):
        self.sheet["A2"]=7
        self.check_pair()

    def test_repeated_header(self):
        self.sheet["B1"]=" 编号 "
        self.check_pair()

    def test_dup_file(self):
        self.invoke(self.a,self.a,"--key","编号")

    def test_sheet_selection(self):
        self.book.create_sheet("另表")
        self.check_pair()
        self.check_pair("--sheet","订单",ok=True)

    def test_hidden(self):
        self.sheet.row_dimensions[2].hidden=True
        self.check_pair()

    def test_existing(self):
        self.out.write_bytes(b"preserve")
        self.check_pair()

    def test_bad_csv(self):
        self.b.write_text("编号,金额\n123\n")
        self.check_pair()

    def test_missing_key(self):
        self.invoke(self.a,self.b,"--key","未知")

    def test_demo_isolation(self):
        self.invoke(self.a,self.b,"--demo")

    def test_whitespace(self):
        self.sheet["A2"]=" 123"
        self.check_pair()

    def test_empty(self):
        self.b.write_text("编号,金额\n")
        self.check_pair()

    def test_large_csv_cell(self):
        self.b.write_text("编号,备注\n123,"+"x"*32768)
        self.check_pair()


if __name__ == "__main__":
    unittest.main(verbosity=2)
