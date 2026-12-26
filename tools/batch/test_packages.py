"""Run each shipped entry point offline, using only temporary and synthetic data."""

from pathlib import Path
import json, subprocess, sys, tempfile, unittest, os, runpy, shutil
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from openpyxl import Workbook, load_workbook
import yaml

ROOT = Path(__file__).resolve().parents[2]


class Pack(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name).resolve()
        folder = os.environ.get("BATCH_CANDIDATES")
        zpath = (
            Path(folder) / (self.slug + ".zip")
            if folder
            else next((ROOT / "skills" / self.slug).glob("*.zip"))
        )
        with ZipFile(zpath) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            self.assertTrue(
                all(
                    2 <= len(Path(x).parts) <= 3
                    and ".." not in x
                    and x.startswith(self.slug + "/")
                    for x in z.namelist()
                )
            )
            z.extractall(self.d)
        self.p = self.d / self.slug
        self.f = self.p / "scripts" / (self.script + ".py")
        self.ref = self.p / "references"
        self.out = self.d / "结果 1"
        self.meta = json.loads((self.p / "release.json").read_bytes())
        fm = yaml.safe_load((self.p / "SKILL.md").read_text().split("---\n")[1])
        self.assertEqual(
            (fm["name"], fm["version"], fm["display_name"]),
            (self.slug, self.meta["version"], self.meta["displayName"]["zh"]),
        )
        self.assertEqual(len(fm["examples_zh"]), 3)
        self.assertLessEqual(len(fm["display_name"]), 15)

    def call(self, *args, out=None, fail=False):
        p = subprocess.run(
            [sys.executable, "-IB", self.f, *args, "--out", out or self.out],
            cwd=self.d,
            capture_output=True,
            text=True,
            timeout=40,
        )
        self.assertNotIn("Traceback", p.stderr)
        if fail:
            self.assertNotEqual(p.returncode, 0)
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)


class Invoices(Pack):
    slug, script = "invoice-expense-sheet", "expense"

    def setUp(self):
        super().setUp()
        self.out = self.out.with_suffix(".xlsx")
        self.extract = runpy.run_path(str(self.f))["extract"]
        self.base = "发票号码：00123456789012345678\n开票日期：2026年12月1日\n价税合计（小写）￥1,230.01"

    def test_report(self):
        self.assertEqual(
            self.call("--demo"),
            dict(inputs=7, included=3, total_cents=54550, pending=3),
        )
        w = load_workbook(self.out)
        self.assertEqual(w.sheetnames, ["报销单", "逐票明细", "重复与冲突", "缺项待核"])
        self.assertEqual(w.worksheets[0]["C7"].value, 545.50)
        self.assertEqual(w.worksheets[1]["D4"].value, "0" * 19 + "1")
        self.assertEqual(w.worksheets[2].max_row, 7)
        self.assertEqual(w.worksheets[3].max_row, 6)
        self.assertEqual(
            [r[9].value for r in list(w.worksheets[1].rows)[6:9]], [0, 0, 0]
        )

    def test_money(self):
        r = self.extract(self.base)
        self.assertEqual(
            (r["date"], r["cents"], r["errors"]), ("2026-12-01", 123001, [])
        )

    def test_reject_ambiguous(self):
        for bad in [
            self.base * 2,
            self.base + "\n价税合计：20.00",
            self.base + "作废",
            self.base.replace("12345678", "1"),
            self.base.replace("12月", "13月"),
            self.base.replace("1,230.01", "0.001"),
            self.base.replace("￥", "-"),
            self.base + "美元",
        ]:
            with self.subTest(bad=bad):
                self.assertTrue(self.extract(bad)["errors"])

    def test_legacy_code(self):
        t = self.base.replace("00123456789012345678", "00000001")
        self.assertTrue(self.extract(t)["errors"])
        self.assertFalse(self.extract(t + "\n发票代码:1111111111")["errors"])

    def test_bad_pdf_and_literal_name(self):
        a = self.d / "=1+1.pdf"
        a.write_bytes(b"not-a-pdf")
        r = self.call("--files", a, self.ref / "sample-2.pdf")
        self.assertEqual((r["pending"], r["total_cents"]), (1, 36000))
        self.assertEqual(load_workbook(self.out).worksheets[1]["C4"].data_type, "s")
        self.assertEqual(a.read_bytes(), b"not-a-pdf")

    def test_image_or_multipage(self):
        from pypdf import PdfWriter

        files = []
        for n in (1, 2):
            w = PdfWriter()
            for i in range(n):
                w.add_blank_page(width=300, height=400)
            f = self.d / f"{n}.pdf"
            w.write(f)
            files.append(f)
        r = self.call("--files", *files)
        self.assertEqual((r["pending"], r["total_cents"]), (2, 0))

    def test_no_overwrite(self):
        self.out.write_bytes(b"keep")
        self.call("--demo", fail=True)
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_only_pdf(self):
        self.call("--files", self.p / "release.json", fail=True)
        self.assertFalse(self.out.exists())


class Organizer(Pack):
    slug, script = "rename-plan-preflight", "organize"

    def setUp(self):
        super().setUp()
        self.src = self.d / "来源"
        self.src.mkdir()
        self.files = {
            "甲.txt": b"a",
            "乙.txt": b"a",
            "相片.jpg": b"b",
            "预算.xlsx": b"c",
        }
        for n, v in self.files.items():
            (self.src / n).write_bytes(v)
        self.plan = self.out / "plan.json"
        self.dest = self.d / "整理"

    def preview(self):
        return self.call(
            "--root", self.src, "--preview", *self.files, "--prefix", "资料"
        )

    def apply(self, fail=False):
        return self.call(
            "--root", self.src, "--apply", self.plan, out=self.dest, fail=fail
        )

    def test_round_trip(self):
        self.assertEqual(self.preview()["duplicate_groups"], 1)
        self.assertFalse((self.out / "files").exists())
        self.apply()
        self.assertEqual((self.dest / "files/图片/资料-003.jpg").read_bytes(), b"b")
        restored = self.d / "恢复"
        self.call(
            "--root",
            self.dest / "files",
            "--restore",
            self.dest / "plan.json",
            out=restored,
        )
        for p in (self.src, restored / "files"):
            self.assertEqual({f.name: f.read_bytes() for f in p.iterdir()}, self.files)

    def test_demo(self):
        self.assertEqual(self.call("--demo")["duplicate_groups"], 1)
        self.assertTrue((self.out / "文件对照.html").exists())

    def test_no_overwrite(self):
        self.out.mkdir()
        self.call("--demo", fail=True)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_modified_source(self):
        self.preview()
        (self.src / "甲.txt").write_bytes(b"Z")
        self.apply(True)
        self.assertFalse(self.dest.exists())

    def test_traversal(self):
        self.preview()
        d = json.loads(self.plan.read_bytes())
        d["rows"][0]["target"] = "../escape"
        self.plan.write_text(json.dumps(d))
        self.apply(True)
        self.assertFalse(self.dest.exists())

    def test_links(self):
        (self.src / "link").symlink_to(self.src / "甲.txt")
        self.call("--root", self.src, "--preview", "link", fail=True)
        self.assertFalse(self.out.exists())

    def test_hardlink(self):
        os.link(self.src / "甲.txt", self.src / "alias")
        self.call("--root", self.src, "--preview", "甲.txt", "alias")
        self.assertEqual(
            json.loads(self.plan.read_bytes())["rows"][1]["alias"], "F0001"
        )

    def test_conflicts(self):
        for a in [["甲.txt", "甲.txt"], ["../甲.txt"], ["a", "A"], ["CON.txt"]]:
            self.call("--root", self.src, "--preview", *a, fail=True)

    def test_modified_copy(self):
        self.preview()
        self.apply()
        (self.dest / "files/图片/资料-003.jpg").write_bytes(b"Z")
        self.call(
            "--root",
            self.dest / "files",
            "--restore",
            self.plan,
            out=self.d / "recover",
            fail=True,
        )
        self.assertFalse((self.d / "recover").exists())

    def test_inside_root(self):
        self.call(
            "--root",
            self.src,
            "--preview",
            "甲.txt",
            out=self.src / "unsafe",
            fail=True,
        )

    def test_duplicate_engine(self):
        with ZipFile(next((ROOT / "skills/exact-duplicate-files").glob("*.zip"))) as z:
            self.assertEqual(
                z.read("exact-duplicate-files/scripts/find.py"),
                (self.p / "scripts/find.py").read_bytes(),
            )


class MailMerge(Pack):
    slug, script = "word-template-confirmed", "batch"

    def setUp(self):
        super().setUp()
        self.x = self.ref / "roster.xlsx"
        self.template = self.ref / "notice.docx"
        self.w = load_workbook(self.x)

    def create(self, *args, fail=False):
        self.w.save(self.x)
        return self.call(
            "--list", self.x, "--template", self.template, *args, fail=fail
        )

    def test_demo(self):
        before = [f.read_bytes() for f in (self.x, self.template)]
        self.assertEqual(self.call("--demo"), dict(created=2, review=1, skipped=0))
        paths = sorted(self.out.glob("*.docx"))
        self.assertEqual(len(paths), 2)
        for i, f in enumerate(paths):
            self.assertIn("陈晓", f.name)
            with ZipFile(f) as z:
                text = "".join(ET.fromstring(z.read("word/document.xml")).itertext())
                self.assertIn(["00001234567890123456", "00007"][i], text)
                self.assertNotIn("{{", text)
        self.assertIn(
            "部门", load_workbook(self.out / "生成清单.xlsx").active["D4"].value
        )
        self.assertEqual(before, [f.read_bytes() for f in (self.x, self.template)])

    def test_formula_and_precision(self):
        self.w.active["A2"] = "=4+1"
        self.w.active["B3"] = 12345678901234567
        self.assertEqual(self.create()["review"], 3)
        self.assertFalse(list(self.out.glob("*.docx")))

    def test_multisheet(self):
        self.w.create_sheet("其他")
        self.create(fail=True)
        self.assertEqual(self.create("--sheet", "名单")["created"], 2)

    def test_missing(self):
        self.w.active["D1"] = "未识别"
        self.create(fail=True)

    def test_duplicate(self):
        self.w.active["D1"] = "姓名"
        self.create(fail=True)

    def test_hidden(self):
        self.w.active.row_dimensions[2].hidden = True
        self.create(fail=True)

    def test_no_overwrite(self):
        self.out.mkdir()
        self.call("--demo", fail=True)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_filename(self):
        self.w.active["A2"] = "../../bad"
        self.create("--name-column", "姓名")
        self.assertEqual(len(list(self.out.glob("*.docx"))), 2)
        self.assertFalse((self.d / "bad.docx").exists())

    def test_unselected_formula(self):
        self.w.active["E1"] = "备注"
        self.w.active["E2"] = "=1+1"
        self.assertEqual(self.create()["created"], 2)


if __name__ == "__main__":
    unittest.main()
