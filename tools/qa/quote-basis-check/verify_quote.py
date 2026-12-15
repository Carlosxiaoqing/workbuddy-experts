#!/usr/bin/env python3
"""Offline ZIP acceptance tests. Run with Python 3.9+ from the repository checkout."""
import unittest
import subprocess
import tempfile
import zipfile
import csv
import io
import json
import hashlib
import sys
from pathlib import Path
from html import escape
from xml.sax.saxutils import escape as xe
from decimal import Decimal as D

slug = "quote-basis-check"
base = Path(__file__).resolve().parent
zip_path = base.parents[2] / "skills" / slug / (slug+"-1.0.0.zip")
expected_sha = "02e10569d43b98f8e6f22f02aae2644affaf6c319125268a4fd8d0709f8b8a39"
required = {"SKILL.md","release.json","scripts/check.py","references/demo.csv","references/fields.md"}
SML = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PREL = "http://schemas.openxmlformats.org/package/2006/relationships"


def workbook(data, variant=""):
    # Synthetic OOXML: exercise shared and inline strings, direct numeric cells, and sheet selection.
    blob = io.BytesIO()
    with zipfile.ZipFile(blob, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/></Types>')
        z.writestr("_rels/.rels",f'<Relationships xmlns="{PREL}"><Relationship Id="rId1" Target="xl/workbook.xml" Type="{REL}/officeDocument"/></Relationships>')
        sheetlist='<sheet name="询价" sheetId="1" r:id="rId1"/>'
        links=f'<Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId3" Type="{REL}/sharedStrings" Target="sharedStrings.xml"/>'
        if variant=="multi":
            sheetlist+='<sheet name="其余" sheetId="2" r:id="rId2"/>'
            links+=f'<Relationship Id="rId2" Type="{REL}/worksheet" Target="/xl/worksheets/sheet2.xml"/>'
        z.writestr("xl/workbook.xml",f'<workbook xmlns="{SML}" xmlns:r="{REL}"><sheets>{sheetlist}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",f'<Relationships xmlns="{PREL}">{links}</Relationships>')
        z.writestr("xl/sharedStrings.xml",f'<sst xmlns="{SML}" count="1" uniqueCount="1"><si><t>物料编号</t></si></sst>')
        rows=[]
        for n,row in enumerate(data,1):
            attrs=' hidden="1"' if n==2 and variant=="hidden" else ""
            cell=[]
            for j,v in enumerate(row):
                pos=chr(65+j)+str(n)
                if not v: continue
                if pos=="A1": cell.append('<c r="A1" t="s"><v>0</v></c>')
                elif pos=="G2" and variant=="formula": cell.append('<c r="G2"><f>1+1</f><v>2</v></c>')
                elif pos=="A2" and variant=="number-id": cell.append('<c r="A2"><v>12</v></c>')
                elif n>1 and j in (4,6,9,10,11):
                    cell.append(f'<c r="{pos}"><v>{v}</v></c>')
                else: cell.append(f'<c r="{pos}" t="inlineStr"><is><t>{xe(v)}</t></is></c>')
            rows.append(f'<row r="{n}"{attrs}>'+''.join(cell)+'</row>')
        extra='<mergeCells><mergeCell ref="A2:A3"/></mergeCells>' if variant=="merge" else ''
        xml=f'<worksheet xmlns="{SML}"><sheetData>'+''.join(rows)+'</sheetData>'+extra+'</worksheet>'
        if variant=="dtd": xml='<!DOCTYPE worksheet [<!ENTITY n "invalid">]>'+xml
        if variant=="macro":z.writestr("xl/vbaProject.bin",b"test")
        z.writestr("xl/worksheets/sheet1.xml",xml)
        if variant=="multi": z.writestr("xl/worksheets/sheet2.xml",xml)
    return blob.getvalue()


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.home=Path(cls.tmp.name)
        assert hashlib.sha256(zip_path.read_bytes()).hexdigest() == expected_sha, "unexpected release ZIP hash"
        with zipfile.ZipFile(zip_path) as z:
            assert z.testzip() is None
            assert len(z.namelist())==len(required)
            assert set(z.namelist())=={slug+'/'+k for k in required}
            assert not any(i.flag_bits & 1 or i.file_size>100000 for i in z.infolist())
            z.extractall(cls.home)
        cls.pkg=cls.home/slug
        cls.entry=cls.pkg/"scripts/check.py"
        cls.demo=(cls.pkg/"references/demo.csv").read_bytes()
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def setUp(self):
        self.data=list(csv.reader(io.StringIO(self.demo.decode("utf-8-sig"))))
        self.rows=self.data[:3]
        self.out=self.home/(self._testMethodName+".json")
    def call(self, rows=None, ext="csv", raw=None, sheet=None, error=False, html=False, source_name=None):
        source = self.home/(source_name or "本地 询价."+ext)
        if raw is None:
            buf=io.StringIO(newline="")
            csv.writer(buf,delimiter="\t" if ext=="tsv" else ",").writerows(self.rows if rows is None else rows)
            raw=buf.getvalue().encode("utf-8-sig")
        source.write_bytes(raw)
        if html:self.out=self.out.with_suffix(".html")
        command=[sys.executable,"-I","-B",str(self.entry),str(source),"--out",str(self.out)]
        if sheet is not None:command+=["--sheet",sheet]
        res=subprocess.run(command,cwd=self.home,capture_output=True,text=True,timeout=12)
        self.assertEqual(source.read_bytes(),raw)
        self.assertNotIn("Traceback",res.stderr)
        if error:
            self.assertEqual(res.returncode,2,res.stdout)
            self.assertFalse(self.out.exists())
            return res.stderr
        self.assertEqual(res.returncode,0,res.stderr)
        self.stats=json.loads(res.stdout)
        answer=self.out.read_text(encoding="utf-8")
        if html:return answer
        doc=json.loads(answer)
        self.assertEqual(doc['source']['sha256'],hashlib.sha256(raw).hexdigest())
        return doc['groups']
    def blocked(self):
        group=self.call()[0]
        self.assertTrue(group["issues"])
        self.assertFalse(any("gap" in r for r in group["quotes"]))
        return group
    def test_01_demo(self):
        a,b=self.call(raw=self.demo,source_name="demo.csv")
        self.assertEqual(self.stats,{"quotes":5,"groups":2,"pending":1})
        self.assertEqual(self.demo,(base/"demo.csv").read_bytes())
        self.assertEqual(json.loads(self.out.read_text(encoding="utf-8")),json.loads((base/"expected.json").read_text(encoding="utf-8")))
        self.assertEqual([i["total"] for i in a["quotes"]],["1137.40","1090.00","1105.00"])
        self.assertEqual([i["gap"] for i in a["quotes"]],["47.40","0.00","15.00"])
        self.assertEqual([i["row"] for i in b["quotes"]],[5,6])
        self.assertNotIn("gap",b["quotes"][1])
        self.assertIsNone(b["quotes"][0]["total"])
    def test_02_tsv_bom(self):
        self.assertEqual(self.call(ext="tsv")[0]["quotes"][1]["total"],"1090.00")
    def test_03_half_up(self):
        self.rows[1][4:11]=["1","CNY","10.005","是","","0","1"]
        self.assertEqual(self.call()[0]["quotes"][0]["total"],"10.01")
    def test_04_tie(self):
        self.rows[1][6:10]=self.rows[2][6:10]
        self.assertIn("并列最低：样例甲、样例乙",self.call(html=True))
    def test_05_missing_tax(self):
        self.rows[1][8]="";self.blocked()
    def test_06_rate_fraction_ambiguous(self):
        self.rows[1][8]="0.13";self.blocked()
    def test_07_currency_conflict(self):
        self.rows[1][5]="USD";self.blocked()
    def test_08_minimum(self):
        self.rows[1][10]="101";self.blocked()
    def test_09_missing_shipping_not_zero(self):
        self.rows[2][9]="";self.blocked()
    def test_10_quantity(self):
        self.rows[1][4]="102";self.blocked()
    def test_11_supplier_revision(self):
        self.rows[2][1]=" 样例甲 ";self.blocked()
    def test_12_no_comparison_with_self(self):
        self.rows=self.rows[:2];self.blocked()
    def test_13_units(self):
        self.rows[1][3]="箱";self.blocked()
    def test_14_specs(self):
        self.rows[1][2]="不同规格";self.blocked()
    def test_15_duplicate_headers(self):
        self.rows[0][1]="SKU";self.call(error=True)
    def test_16_blank_sku(self):
        self.rows[1][0]="";self.call(error=True)
    def test_17_extraneous_discount(self):
        self.rows[0].append("折扣");self.call(error=True)
    def test_18_aliases(self):
        self.rows[0][0]="SKU";self.assertEqual(self.call()[0]["sku"],"A-01")
    def test_19_wrong_width(self):
        self.rows[1].pop();self.call(error=True)
    def test_20_escaping(self):
        self.rows[1][1]='<script>alert("x")</script>'
        out=self.call(html=True)
        self.assertNotIn("<script>",out)
        self.assertIn(escape(self.rows[1][1]),out)
        self.assertIn("default-src 'none'",out)
        self.assertIn("SHA-256",out)
    def test_21_invalid_encoding(self):
        self.call(raw=b"\xff\xfe",error=True)
    def test_22_unreadable_xlsx(self):
        self.call(raw=b"broken",ext="xlsx",error=True)
    def test_23_xlsx_values(self):
        a,b=self.call(raw=workbook(self.data),ext="xlsx")
        self.assertEqual(a["quotes"][0]["total"],"1137.40")
        self.assertEqual(b["quotes"][1]["row"],6)
    def test_24_xlsx_multisheet(self):
        self.call(raw=workbook(self.data,"multi"),ext="xlsx",error=True)
    def test_25_xlsx_select(self):
        self.assertEqual(self.call(raw=workbook(self.data,"multi"),ext="xlsx",sheet="其余")[0]["quotes"][0]["gap"],"47.40")
    def test_26_xlsx_formula(self):
        self.call(raw=workbook(self.data,"formula"),ext="xlsx",error=True)
    def test_27_xlsx_hidden(self):
        self.call(raw=workbook(self.data,"hidden"),ext="xlsx",error=True)
    def test_28_xlsx_merge(self):
        self.call(raw=workbook(self.data,"merge"),ext="xlsx",error=True)
    def test_29_xlsx_dtd(self):
        self.call(raw=workbook(self.data,"dtd"),ext="xlsx",error=True)
    def test_30_xlsx_macro(self):
        self.call(raw=workbook(self.data,"macro"),ext="xlsx",error=True)
    def test_31_xlsx_padded_id(self):
        self.call(raw=workbook(self.data,"number-id"),ext="xlsx",error=True)
    def test_32_no_overwrite(self):
        self.out.write_text("KEEP")
        res=subprocess.run([sys.executable,"-I","-B",str(self.entry),str(self.pkg/"references/demo.csv"),"--out",str(self.out)],capture_output=True)
        self.assertEqual(res.returncode,2)
        self.assertEqual(self.out.read_text(),"KEEP")
    def test_33_size_limit(self):
        self.call(raw=b"x"*(5*1024*1024+1),error=True)
    def test_34_zero_price(self):
        self.rows[2][6]="0";self.blocked()
    def test_35_negative_freight(self):
        self.rows[1][9]="-1";self.blocked()
    def test_36_invalid_numeric(self):
        self.rows[2][6]="NaN";self.blocked()
    def test_37_negative_quantity(self):
        self.rows[2][4]="-1";self.blocked()
    def test_38_unknown_currency(self):
        self.rows[2][5]="XYZ";self.blocked()
    def test_39_missing_header(self):
        self.rows[0].pop(1);self.call(error=True)
    def test_40_empty(self):
        self.call(rows=[],error=True)
    def test_41_wrong_extension(self):
        self.call(ext="xls",error=True)
    def test_42_order_invariance(self):
        data=self.call(rows=[self.rows[0],self.rows[2],self.rows[1]])
        self.assertEqual([r["gap"] for r in data[0]["quotes"]],["0.00","47.40"])
    def test_43_blank_lines(self):
        group=self.call(rows=[self.rows[0],[],self.rows[1],[],self.rows[2]])[0]
        self.assertEqual([i["row"] for i in group["quotes"]],[3,5])
    def test_44_many_quotes(self):
        rows=[self.rows[0]]
        for j in range(5000):
            rows.append([str(j//2),f"模拟{j}","A","套","2","CNY",str(j+1),"是","","0","2","",""])
        data=self.call(rows=rows)
        self.assertEqual(len(data),2500)
        self.assertEqual(self.stats["pending"],0)
        self.assertEqual(data[-1]["quotes"][-1]["gap"],"2.00")
    def test_45_too_many(self):
        self.call(rows=[self.rows[0]]+[self.rows[1]]*5001,error=True)

if __name__ == "__main__":
    print("Package SHA256:",hashlib.sha256(zip_path.read_bytes()).hexdigest(),flush=True)
    unittest.main(verbosity=2)
