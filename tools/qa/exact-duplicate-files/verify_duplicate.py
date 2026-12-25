"""Execute the actual shipped ZIP's CLI in isolated synthetic temporary directories."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

SLUG = "exact-duplicate-files"
ZIP = Path(__file__).resolve().parents[3] / "skills" / SLUG / (SLUG + "-1.0.0.zip")
class FinalZip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tm = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tm.name).resolve()
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None
            assert set(z.namelist()) == {SLUG+"/"+n for n in ("SKILL.md", "release.json", "references/schema.md", "scripts/find.py")}
            assert all(2 <= len(n.split("/")) <= 3 for n in z.namelist())
            z.extractall(cls.base)
        cls.script = cls.base/SLUG/"scripts/find.py"
        spec = importlib.util.spec_from_file_location("dupe", cls.script)
        cls.engine = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.engine)

    @classmethod
    def tearDownClass(cls):
        cls.tm.cleanup()

    def setUp(self):
        self.tm2 = tempfile.TemporaryDirectory(dir=self.base)
        self.work = Path(self.tm2.name)
        self.root = self.work/"selected-dir"
        self.root.mkdir()
        self.out = self.work/"result"
        self.manifest = self.work/"confirmed.json"

    def tearDown(self):
        self.tm2.cleanup()

    def write(self, rel, content):
        p=self.root/rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(content)
        return p

    def command(self, *args):
        return subprocess.run([sys.executable,"-I","-B",str(self.script),*map(str,args)],capture_output=True,text=True,timeout=10)

    def run_cli(self, names, expected=0):
        self.manifest.write_text(json.dumps({"files":names},ensure_ascii=False),encoding="utf-8")
        p=self.command("--root",self.root,"--manifest",self.manifest,"--output-dir",self.out)
        self.assertEqual(p.returncode,expected,p.stderr+p.stdout)
        if expected == 0:
            d=json.loads((self.out/"report.json").read_text("utf-8"))
            self.assertEqual(d["counts"],json.loads(p.stdout)["counts"])
            self.assertEqual(len(d["records"]),len(names))
            self.assertEqual(sum(d["counts"].values()),len(names))
            self.assertEqual(d["selected"],len(names))
            return d
        return p

    def assert_status(self,d,statuses):
        self.assertEqual([x["status"] for x in d["records"]],statuses)

    def test_01_demo_real_entry(self):
        p=self.command("--demo","--output-dir",self.out)
        self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads((self.out/"report.json").read_text("utf-8"))
        self.assertEqual(d["counts"],dict(exact_duplicate=2,unique_among_checked=2,same_file_alias=1,blocked=1))
        self.assertEqual(d["groups"][0]["files"],["F0001","F0003"])
        self.assertEqual(d["records"][4]["canonical"],"F0001")

    def test_02_same_size_different_bytes(self):
        self.write("a",b"foo");self.write("b",b"bar")
        self.assert_status(self.run_cli(["a","b"]),["unique_among_checked"]*2)

    def test_03_same_name_different_contents(self):
        self.write("L/a.txt",b"foo"); self.write("R/a.txt",b"bar")
        self.assert_status(self.run_cli(["L/a.txt","R/a.txt"]),["unique_among_checked"]*2)

    def test_04_exact_short_bytes(self):
        self.write("a",b"x"); self.write("b",b"x")
        d=self.run_cli(["a","b"]);self.assert_status(d,["exact_duplicate"]*2)
        self.assertEqual(len(d["groups"]),1)

    def test_05_zero_byte(self):
        self.write("a",b""); self.write("b",b"")
        d=self.run_cli(["a","b"]);self.assertEqual(d["groups"][0]["size_bytes_each"],0)

    def test_06_multi_chunk(self):
        payload=b"x"*(1024**2)+b"z";self.write("a",payload);self.write("b",payload);self.write("c",payload[:-1]+b"w")
        self.assert_status(self.run_cli(["a","b","c"]),["exact_duplicate","exact_duplicate","unique_among_checked"])

    def test_07_alias_literal(self):
        self.write("a",b"x")
        self.assert_status(self.run_cli(["a","a","a"]),["unique_among_checked","same_file_alias","same_file_alias"])

    def test_08_alias_hardlink(self):
        a=self.write("a",b"x");os.link(a,self.root/"b")
        self.assert_status(self.run_cli(["a","b"]),["unique_among_checked","same_file_alias"])

    def test_09_hardlink_plus_copy(self):
        a=self.write("a",b"foo");os.link(a,self.root/"b");self.write("c",b"foo")
        d=self.run_cli(["a","b","c"]);self.assert_status(d,["exact_duplicate","same_file_alias","exact_duplicate"])
        self.assertEqual(d["groups"][0]["files"],["F0001","F0003"])

    def test_10_symlink_file(self):
        a=self.write("a",b"x");(self.root/"b").symlink_to(a)
        self.assert_status(self.run_cli(["a","b"]),["unique_among_checked","blocked"])

    def test_11_symlink_parent(self):
        outside=self.work/"outside";outside.mkdir();(outside/"a").write_bytes(b"x")
        (self.root/"linked").symlink_to(outside,target_is_directory=True)
        self.assert_status(self.run_cli(["linked/a"]),["blocked"])

    def test_12_traversal(self):
        self.assert_status(self.run_cli(["../confirmed.json","/etc/passwd","a/../a","a//b","C:/x","a\\b","CON.txt"]),["blocked"]*7)

    def test_13_missing_directory_and_fifo(self):
        (self.root/"dir").mkdir()
        names=["missing","dir"]
        if hasattr(os,"mkfifo"):
            os.mkfifo(self.root/"pipe")
            names.append("pipe")
        d=self.run_cli(names);self.assertEqual(d["coverage"],"partial");self.assert_status(d,["blocked"]*len(names))

    def test_14_unselected_files_never_join(self):
        self.write("selected",b"x");self.write("not-selected",b"x")
        d=self.run_cli(["selected"]);self.assertEqual(d["groups"],[]);self.assertEqual(d["coverage"],"complete_selected_set")

    def test_15_privacy_and_source_bytes(self):
        a=self.write("SECRET-CUSTOMER-001.txt",b"UNIQUE-SECRET");b=self.write("SECRET-COPY.txt",b"UNIQUE-SECRET")
        before=[(p.stat().st_mtime_ns,p.stat().st_ctime_ns,p.read_bytes()) for p in (a,b)]
        self.run_cli([a.name,b.name])
        text="".join(p.read_text("utf-8") for p in self.out.iterdir())
        for value in (str(self.root),a.name,b.name,"UNIQUE-SECRET",hashlib.sha256(b"UNIQUE-SECRET").hexdigest()):
            self.assertNotIn(value,text)
        self.assertEqual(before,[(p.stat().st_mtime_ns,p.stat().st_ctime_ns,p.read_bytes()) for p in (a,b)])

    def test_16_no_overwrite(self):
        self.write("a",b"x");self.out.mkdir();existing=self.out/"report.json";existing.write_text("keep")
        self.run_cli(["a"],2);self.assertEqual(existing.read_text(),"keep")

    def test_17_no_output_inside_root(self):
        self.write("a",b"x");self.out=self.root/"report"
        self.run_cli(["a"],2);self.assertFalse(self.out.exists())

    def test_18_invalid_manifest(self):
        for obj in ([],{"items":[]},{"files":[]},{"files":["a"]*513},{"files":[],"extra":[]}):
            self.manifest.write_text(json.dumps(obj))
            p=self.command("--root",self.root,"--manifest",self.manifest,"--output-dir",self.out)
            self.assertEqual(p.returncode,2)
            self.assertFalse(self.out.exists())

    def test_19_nonstring_manifest_value(self):
        self.assert_status(self.run_cli([None,42,{},""]),["blocked"]*4)

    def test_20_insufficient_modes(self):
        p=self.command("--output-dir",self.out)
        self.assertEqual(p.returncode,2);self.assertFalse(self.out.exists())

    def test_21_multiple_groups_deterministic(self):
        for n,p in (("a",b"x"),("b",b"y"),("c",b"y"),("d",b"x")): self.write(n,p)
        d=self.run_cli(["b","d","a","c"])
        self.assertEqual([g["files"] for g in d["groups"]],[["F0001","F0004"],["F0002","F0003"]])

    def test_22_unicode_names(self):
        self.write("中文/客户资料.txt",b"x");self.write("备份/📄.txt",b"x")
        self.assert_status(self.run_cli(["中文/客户资料.txt","备份/📄.txt"]),["exact_duplicate"]*2)

    def test_23_bounded_scan(self):
        p=self.root/"sparse"
        with p.open("wb") as s: s.truncate(2*1024**3+1)
        self.run_cli(["sparse"],2);self.assertFalse(self.out.exists())

    def test_24_digest_collision_injected(self):
        self.write("a",b"aa");self.write("b",b"bb")
        with patch.object(self.engine,"hash_file",return_value=b"collision"):
            d=self.engine.inspect(self.root,["a","b"])
        self.assert_status(d,["unique_among_checked"]*2)

    def test_25_changed_between_snapshot_and_hash(self):
        a=self.write("a",b"same");self.write("b",b"same")
        original=self.engine.hash_file
        def mutate(root,item):
            if item["parts"] == ["a"]: a.write_bytes(b"longer")
            return original(root,item)
        with patch.object(self.engine,"hash_file",side_effect=mutate):
            d=self.engine.inspect(self.root,["a","b"])
        self.assert_status(d,["blocked","unique_among_checked"]);self.assertEqual(d["coverage"],"partial")

    def test_26_changed_between_hash_and_compare(self):
        a=self.write("a",b"same");self.write("b",b"same")
        original=self.engine.equal_files
        def mutate(root,one,two):
            a.write_bytes(b"longer")
            return original(root,one,two)
        with patch.object(self.engine,"equal_files",side_effect=mutate):
            d=self.engine.inspect(self.root,["a","b"])
        self.assert_status(d,["blocked","blocked"])

    def test_27_changed_after_compare(self):
        a=self.write("a",b"same");self.write("b",b"same")
        original=self.engine.equal_files
        def mutate(root,one,two):
            value=original(root,one,two)
            a.write_bytes(b"longer")
            return value
        with patch.object(self.engine,"equal_files",side_effect=mutate):
            d=self.engine.inspect(self.root,["a","b"])
        self.assert_status(d,["blocked","blocked"])

    def test_28_duplicate_json_key(self):
        self.manifest.write_text('{"files":["first"],"files":["second"]}')
        p=self.command("--root",self.root,"--manifest",self.manifest,"--output-dir",self.out)
        self.assertEqual(p.returncode,2);self.assertFalse(self.out.exists())
    
    def test_29_root_link_refused(self):
        self.write("a",b"x");link=self.work/"root-link";link.symlink_to(self.root,target_is_directory=True)
        self.manifest.write_text('{"files":["a"]}')
        p=self.command("--root",link,"--manifest",self.manifest,"--output-dir",self.out)
        self.assertEqual(p.returncode,2);self.assertFalse(self.out.exists())

    def test_30_oracle_equivalence_classes(self):
        # Independent pairwise content oracle on randomly selected filenames and identities.
        import random
        rng=random.Random(1837)
        values=[bytes(rng.randrange(4) for _ in range(rng.randrange(0,9))) for _ in range(16)]
        data={}
        for i in range(50):
            key=f"file-{i}";data[key]=rng.choice(values);self.write(key,data[key])
        names=list(data);rng.shuffle(names)
        d=self.run_cli(names);actual={frozenset(g["files"]) for g in d["groups"]}
        candidates={}
        for i,n in enumerate(names,1): candidates.setdefault(data[n],set()).add(f"F{i:04d}")
        expected={frozenset(group) for group in candidates.values() if len(group)>1}
        self.assertEqual(actual,expected)
        self.assertEqual(d["coverage"],"complete_selected_set")
    
    def test_31_no_network_audit(self):
        # A Python audit hook guards the shipped CLI, no monkeypatch of actual finding logic.
        self.write("a",b"one");self.write("b",b"one");self.manifest.write_text('{"files":["a","b"]}')
        guard="""import sys,runpy
def check(event,args):
    if event.startswith('socket.'):
        raise AssertionError('unexpected network activity')
sys.addaudithook(check)
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
"""
        p=subprocess.run([sys.executable,"-I","-B","-c",guard,str(self.script),"--root",str(self.root),"--manifest",str(self.manifest),"--output-dir",str(self.out)],capture_output=True,text=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout)["counts"]["exact_duplicate"],2)

if __name__=="__main__":
    unittest.main(verbosity=2)
