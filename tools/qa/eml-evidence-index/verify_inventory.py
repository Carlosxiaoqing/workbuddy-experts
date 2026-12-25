#!/usr/bin/env python3
"""Acceptance tests against the extracted, shipping WorkBuddy Skill ZIP."""
import hashlib
import json
import os
from pathlib import Path,PurePosixPath
import stat
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

SLUG="eml-evidence-index"
ROOT=Path(__file__).resolve().parents[3]
ASSET=ROOT/"skills"/SLUG/(SLUG+"-1.0.1.zip")
BASE="From: synthetic@example.invalid\nDate: Tue, 1 Dec 2026 00:30:00 +0800\nSubject: SECRET-SYNTHETIC-SUBJECT\n"
NAMES=("demo-inquiry.eml","demo-reply.eml","demo-forward.eml","demo-partial.eml")


class ShippingZip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp=tempfile.TemporaryDirectory(prefix="eml-evidence-release-test-")
        cls.addClassCleanup(tmp.cleanup);cls.tmp=Path(tmp.name)
        with ZipFile(ASSET) as z:
            expected={"SKILL.md","release.json","scripts/inventory.py","references/privacy.md",*("references/"+n for n in NAMES)}
            assert set(z.namelist())=={SLUG+"/"+n for n in expected} and len(z.namelist())==len(expected)
            assert z.testzip() is None
            for f in z.infolist():
                p=PurePosixPath(f.filename)
                assert not p.is_absolute() and ".." not in p.parts and not stat.S_ISLNK(f.external_attr>>16)
            z.extractall(cls.tmp)
        cls.pkg=cls.tmp/SLUG
        cls.entry=cls.pkg/"scripts"/"inventory.py"
        cls.refs=cls.pkg/"references"

    def setUp(self):
        self.d=self.tmp/self._testMethodName
        self.d.mkdir();self.out=self.d/"new"
        self.n=0

    def file(self,s,name=None):
        self.n+=1;p=self.d/(name or f"input-{self.n}.eml")
        p.write_bytes(s.encode() if isinstance(s,str) else s)
        return p

    def mock(self,extra="",body="PRIVATE BODY",prefix=BASE):
        return self.file(prefix+extra+"\n"+body+"\n")

    def run_cli(self,paths=(),extra=(),demo=False,out=None):
        out=self.out if out is None else out
        cmd=[sys.executable,"-I","-B",str(self.entry),"--output-dir",str(out)]
        if demo:cmd.append("--demo")
        for p in paths:cmd+=["--file",str(p)]
        return subprocess.run(cmd+list(extra),cwd=self.d,text=True,capture_output=True,timeout=40)

    def check(self,*paths,extra=(),demo=False):
        q=self.run_cli(paths,extra,demo)
        self.assertEqual(q.returncode,0,q.stderr)
        self.assertEqual(set(p.name for p in self.out.iterdir()),{"inventory.json","inventory.md"})
        r=json.loads((self.out/"inventory.json").read_bytes())
        self.assertEqual(r["states"],json.loads(q.stdout)["states"])
        self.assertNotIn(str(self.d),q.stdout+(self.out/"inventory.md").read_text(encoding="utf-8"))
        return r

    def fail(self,pattern,*paths,extra=(),demo=False,out=None):
        q=self.run_cli(paths,extra,demo,out);self.assertEqual(q.returncode,2,q.stderr)
        self.assertRegex(q.stderr,pattern);self.assertNotIn("Traceback",q.stderr);return q

    def test_01_shipping_metadata_and_no_external_connector(self):
        t=(self.pkg/"SKILL.md").read_text(encoding="utf-8").split("---\n")[1]
        fields=dict(line.split(": ",1) for line in t.splitlines() if ": " in line and not line.startswith(" "))
        rel=json.loads((self.pkg/"release.json").read_bytes())
        self.assertEqual(rel,{"name":SLUG,"version":"1.0.1","displayName":{"zh":"本地 EML 邮件清点","en":"Local EML Evidence Index"}})
        self.assertEqual(fields["name"],SLUG)
        self.assertEqual(fields["display_name"],"本地 EML 邮件清点")
        self.assertIn("description_zh",fields);self.assertIn("description_en",fields)
        self.assertNotIn("dependencies",fields);self.assertNotIn("network_allowlist",fields)

    def test_02_demo_actual_entry_and_counts(self):
        r=self.check(demo=True)
        self.assertTrue(r["synthetic_demo"]);self.assertEqual(r["supplied_files"],5)
        self.assertEqual(r["states"],{"duplicate":1,"inventoried":2,"review":2})
        self.assertEqual(r["records"][-1]["same_bytes_as"],"E001")

    def test_03_sensitive_mail_metadata_never_written(self):
        self.check(demo=True)
        text="".join(f.read_text(encoding="utf-8") for f in self.out.iterdir())
        for deny in ("@example.invalid","@sample.invalid","privacy-inquiry","remote-private-pixel",
                     "private-mismatch.pdf","BODY-PRIVATE-SYNTHETIC","PRIVATE NESTED BODY",
                     "private-inline.png","demo-inquiry.eml","original-private.eml","private-name",
                     "secret-synthetic-cid","c3ludGhldGlj","合成报价问询","SYNTHETIC-REPLY-PRIVATE"):
            self.assertNotIn(deny,text)
        self.assertNotIn("http:",text)
        self.assertNotIn("https:",text)

    def test_04_mixed_alternative_and_rfc2231_name_are_only_mime_metadata(self):
        r=self.check(self.refs/NAMES[0])["records"][0]
        x={p["part"]:(p["kind"],p["family"]) for p in r["parts"]}
        self.assertEqual(x["1.1"],("container","alternative"))
        self.assertEqual(x["1.1.1"],("body_part","plain_text"))
        self.assertEqual(x["1.1.2"],("body_part","html"))
        self.assertEqual(x["1.2"],("attachment","pdf"))
        self.assertEqual(r["part_counts"]["attachments"],1)

    def test_05_gbk_subject_does_not_break_reply_or_inline_tracking(self):
        r=self.check(self.refs/NAMES[0],self.refs/NAMES[1])["records"][1]
        self.assertEqual(r["reply_link"],{"parent":"E001","basis":"in_reply_to"})
        self.assertEqual(r["part_counts"]["inline"],1)
        self.assertNotIn("attachments",r["part_counts"])

    def test_06_forwarded_mail_nests_parts_without_expanding_body(self):
        r=self.check(self.refs/NAMES[2])["records"][0]
        x={p["part"]:p for p in r["parts"]}
        self.assertEqual(x["1.2"]["kind"],"forwarded")
        self.assertTrue(x["1.2.1.2"]["inside_forwarded"])
        self.assertEqual(r["part_counts"]["forwarded"],1)
        self.assertEqual(r["part_counts"]["attachments"],1)
        self.assertIn("filename_and_mime_differ",r["flags"])
        self.assertIn("filename_pathlike_or_unusual",r["flags"])
        self.assertIn("invalid_base64_shape",r["flags"])
        self.assertFalse((self.d/"private-mismatch.pdf").exists())

    def test_07_missing_mime_closer_preserved(self):
        r=self.check(self.refs/NAMES[3])["records"][0]
        self.assertIn("missing_closing_mime_boundary",r["flags"])
        self.assertIn("attachment_name_missing",r["flags"])
        self.assertEqual(r["state"],"review")

    def test_08_every_source_hash_exact_and_source_unchanged(self):
        p=self.file((self.refs/NAMES[0]).read_bytes(),"TOP-SECRET-NAME.eml")
        raw=p.read_bytes()
        r=self.check(p)["records"][0]
        self.assertEqual(hashlib.sha256(raw).hexdigest(),r["sha256"])
        self.assertEqual(len(raw),r["size_bytes"])
        self.assertEqual(p.read_bytes(),raw)
        self.assertNotIn("TOP-SECRET-NAME",(self.out/"inventory.json").read_text())

    def test_09_invalid_raw_duplicates_are_not_promoted(self):
        p=self.file("not an RFC message\n\nhi")
        r=self.check(p,p)["records"]
        self.assertEqual([x["state"] for x in r],["not_inventoried","duplicate"])
        self.assertEqual(r[1]["original_state"],"not_inventoried")

    def test_10_same_id_not_same_bytes_never_silently_deduplicated(self):
        a=self.mock("Message-ID: <thread@sample.invalid>\n")
        b=self.mock("Message-ID: <thread@sample.invalid>\n","BODY TWO")
        q=self.mock("In-Reply-To: <thread@sample.invalid>\n")
        r=self.check(a,b,q)["records"]
        for v in r[:2]:
            self.assertIn("same_message_id_different_bytes",v["flags"])
            self.assertEqual(v["state"],"review")
        self.assertIn("ambiguous_parent_in_batch",r[2]["flags"])
        self.assertNotIn("reply_link",r[2])

    def test_11_threads_can_point_to_later_input_without_name_guess(self):
        r=self.check(self.refs/NAMES[1],self.refs/NAMES[0])["records"]
        self.assertEqual(r[0]["reply_link"]["parent"],"E002")

    def test_12_missing_parent_doesnt_merge_similar_subject(self):
        a=self.mock("Message-ID: <aaa@sample.invalid>\n")
        b=self.mock("In-Reply-To: <bbb@sample.invalid>\n")
        r=self.check(a,b)["records"][1]
        self.assertIn("parent_not_in_batch",r["flags"]);self.assertNotIn("reply_link",r)

    def test_13_references_fallback_explicit_heuristic(self):
        a=self.mock("Message-ID: <local@sample.invalid>\n")
        b=self.mock("References: <else@sample.invalid>\n <local@sample.invalid>\n")
        r=self.check(a,b)["records"][1]
        self.assertEqual(r["reply_link"],{"parent":"E001","basis":"references_tail"})

    def test_14_multiple_parent_hint_not_picked(self):
        a=self.mock("Message-ID: <a@sample.invalid>\n")
        b=self.mock("In-Reply-To: <a@sample.invalid> <b@sample.invalid>\n")
        r=self.check(a,b)["records"][1]
        self.assertIn("ambiguous_or_invalid_reply_header",r["flags"])
        self.assertNotIn("reply_link",r)

    def test_15_reply_hints_never_form_a_cycle(self):
        a=self.mock("Message-ID: <a@sample.invalid>\nIn-Reply-To: <b@sample.invalid>\n")
        b=self.mock("Message-ID: <b@sample.invalid>\nIn-Reply-To: <a@sample.invalid>\n")
        for r in self.check(a,b)["records"]:
            self.assertIn("cyclic_reply_headers",r["flags"]);self.assertNotIn("reply_link",r)

    def test_16_default_no_date(self):
        r=self.check(self.mock())["records"][0]
        self.assertNotIn("header_utc_day",r)

    def test_17_opt_in_day_is_utc_and_not_exact_time(self):
        r=self.check(self.mock(),extra=("--include-day",))["records"][0]
        self.assertEqual(r["header_utc_day"],"2026-11-30")
        self.assertNotIn("00:30:00",(self.out/"inventory.md").read_text())

    def test_18_unknown_date_timezone_never_assumed(self):
        p=self.mock(prefix=BASE.replace("+0800","-0000"))
        r=self.check(p,extra=("--include-day",))["records"][0]
        self.assertIsNone(r["header_utc_day"]);self.assertIn("unknown_date_timezone",r["flags"])

    def test_19_invalid_and_duplicate_date_not_taken_as_fact(self):
        p=self.mock("Date: Wed, 2 Dec 2026 00:30:00 +0800\n")
        r=self.check(p,extra=("--include-day",))["records"][0]
        self.assertIsNone(r["header_utc_day"]);self.assertIn("ambiguous_or_invalid_date",r["flags"])

    def test_20_eml_content_recognizer_keeps_other_input_unfinished(self):
        a=self.file("just a text file\n\nnot EML\n")
        b=self.mock()
        r=self.check(a,b)["records"]
        self.assertEqual(r[0]["flags"],["not_recognized_as_eml"])
        self.assertEqual(r[1]["state"],"inventoried")

    def test_21_wrong_suffix_and_missing_file_are_separate_from_real_eml(self):
        a=self.file("header only",name="unrelated.msg")
        b=self.d/"missing-private.eml"
        c=self.mock()
        r=self.check(a,b,c)["records"]
        self.assertEqual(r[0]["flags"],["not_eml_extension"])
        self.assertEqual(r[1]["flags"],["file_missing_or_unreadable"])
        self.assertEqual(r[2]["state"],"inventoried")

    def test_22_file_symlink_not_read(self):
        real=self.mock()
        alias=self.d/"link.eml"
        try:alias.symlink_to(real)
        except OSError:self.skipTest("Host does not allow symlink tests")
        r=self.check(alias)["records"][0]
        self.assertEqual(r["flags"],["symbolic_link_not_read"])
        self.assertNotIn("sha256",r)

    def test_23_directory_named_eml_not_scanned(self):
        target=self.d/"folder.eml";target.mkdir()
        (target/"private.eml").write_text(BASE)
        r=self.check(target)["records"][0]
        self.assertEqual(r["flags"],["not_regular_file"])

    def test_24_size_and_batch_limits_never_fake_success(self):
        # Sparse files test the per-file cap without populating real message data.
        p=self.d/"limited.eml"
        with p.open("wb") as f:f.truncate(8*1024*1024+1)
        r=self.check(p)["records"][0]
        self.assertEqual(r["flags"],["file_over_8_mib"]);self.assertNotIn("sha256",r)

    def test_25_many_files_limit_rejects_whole_request(self):
        self.fail("最多 40",*(self.mock() for _ in range(41)))
        self.assertFalse(self.out.exists())

    def test_26_missing_header_boundary_is_kept_unfinished(self):
        p=self.file(BASE+"X-Long: "+("h"*65536)+"\n\nb")
        r=self.check(p)["records"][0]
        self.assertEqual(r["flags"],["top_header_missing_or_over_64_kib"])

    def test_27_no_relative_inputs_or_existing_output(self):
        path=self.mock()
        self.fail("本地绝对",Path(path.name))
        self.out.mkdir();sentinel=self.out/"inventory.md";sentinel.write_text("keep")
        self.fail("不覆盖",path)
        self.assertEqual(sentinel.read_text(),"keep")

    def test_28_declared_active_name_only_issues_a_type_warning(self):
        r=self.check(self.mock('Content-Disposition: attachment; filename="synthetic-active.js"\n'
              'Content-Type: application/octet-stream\n','SYNTHETIC NONEXECUTABLE TEXT ONLY'))["records"][0]
        self.assertIn("filename_declares_active_format",r["flags"])
        self.assertNotIn("synthetic-active.js",(self.out/"inventory.json").read_text())

    def test_29_encrypted_envelope_no_decryption(self):
        p=self.mock("Content-Type: application/pkcs7-mime\nContent-Transfer-Encoding: base64\n","c3ludGhldGlj")
        r=self.check(p)["records"][0]
        self.assertIn("encrypted_or_opaque_mime_not_opened",r["flags"])
        self.assertEqual(len(r["parts"]),1)

    def test_30_mime_part_limit_reported(self):
        raw=BASE+'Content-Type: multipart/mixed; boundary="P"\n\n'+(
            "--P\nContent-Type: text/plain\n\nexample\n"*305)+"--P--\n"
        r=self.check(self.file(raw))["records"][0]
        self.assertIn("part_limit_reached",r["flags"])
        self.assertLessEqual(len(r["parts"]),300)

    def test_31_mime_depth_limit_reported(self):
        body="Content-Type: text/plain\n\nsynthetic\n"
        for i in range(24):
            body=f'Content-Type: multipart/mixed; boundary="B{i}"\n\n--B{i}\n'+body+f'--B{i}--\n'
        r=self.check(self.file(BASE+body))["records"][0]
        self.assertIn("depth_limit_reached",r["flags"])

    def test_32_offline_outputs_permission_and_only_two_files(self):
        self.check(demo=True)
        if os.name=="posix":
            self.assertEqual(stat.S_IMODE(self.out.stat().st_mode),0o700)
            self.assertTrue(all(stat.S_IMODE(p.stat().st_mode)==0o600 for p in self.out.iterdir()))

    def test_33_malformed_encoded_subject_doesnt_appear_in_report(self):
        p=self.mock(prefix=BASE.replace("SECRET-SYNTHETIC-SUBJECT","=?invalid?B?BAD-UTF8?="))
        self.check(p)
        self.assertNotIn("BAD-UTF8",(self.out/"inventory.json").read_text())

    def test_34_malformed_html_is_never_rendered(self):
        p=self.mock("Content-Type: text/html\n","<script>MOCK-NO-CODE-RUN</script>")
        r=self.check(p)["records"][0]
        self.assertEqual(r["parts"][0]["family"],"html")
        self.assertNotIn("MOCK-NO-CODE-RUN",(self.out/"inventory.md").read_text())

    def test_35_embedded_message_id_not_linked_as_outer_mail(self):
        a=self.refs/NAMES[2]
        b=self.mock("In-Reply-To: <private-inner@sample.invalid>\n")
        r=self.check(a,b)["records"][1]
        self.assertIn("parent_not_in_batch",r["flags"]);self.assertNotIn("reply_link",r)

    def test_36_outside_path_never_read_even_if_mime_name_looks_like_file(self):
        p=self.file("PRIVATE SENTINEL NEVER SHOWN",name="lookalike-target.txt")
        b=self.mock(f'Content-Disposition: attachment; filename="{p}"\nContent-Type: text/plain\n',"synthetic declared text")
        r=self.check(b)["records"][0]
        self.assertIn("filename_pathlike_or_unusual",r["flags"])
        self.assertNotIn("PRIVATE SENTINEL",(self.out/"inventory.json").read_text())
        self.assertEqual(p.read_text(),"PRIVATE SENTINEL NEVER SHOWN")


if __name__=="__main__":
    unittest.main(verbosity=2)
