#!/usr/bin/env python3
"""Exercise the user CLI, only after extracting the exact release ZIP."""
import json
import os
import re
import hashlib
import shutil
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[3]
SLUG="markdown-link-handoff"
CORE=f"{SLUG}/skills/markdown-link-core"
ZIP=ROOT/"experts"/SLUG/(SLUG+"-1.1.0.zip")
QA=Path(__file__).resolve().parent
MEMBERS={f"{SLUG}/.codebuddy-plugin/plugin.json",f"{SLUG}/agents/{SLUG}.md",
         f"{SLUG}/README.md",f"{SLUG}/avatars/expert.png",f"{CORE}/SKILL.md",
         f"{CORE}/scripts/check_links.py",f"{CORE}/references/requirements.txt",
         f"{CORE}/references/scope.md",f"{CORE}/references/VENDORED.md",
         f"{CORE}/references/markdown_it_py-4.4.0-py3-none-any.whl",f"{CORE}/references/mdurl-0.1.2-py3-none-any.whl",
         *(f"{CORE}/fixtures/demo/{x}" for x in (
             "manual/guide.md","assets/handout.txt","assets/Logo.svg","assets/示例 卡.txt"))}


class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.session=tempfile.TemporaryDirectory(prefix="markdown-expert-final-")
        cls.addClassCleanup(cls.session.cleanup)
        cls.temp=Path(cls.session.name).resolve()
        with zipfile.ZipFile(ZIP) as z:
            names=z.namelist()
            if set(names)!=MEMBERS or len(names)!=len(MEMBERS) or z.testzip() is not None:
                raise AssertionError("Unexpected final ZIP layout or CRC")
            for name in names:
                p=cls.temp/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(z.read(name))
        cls.entry=cls.temp/CORE/"scripts"/"check_links.py"
        cls.demo=cls.temp/CORE/"fixtures"/"demo"

    def test_display_name_platform_length(self):
        label=json.loads((self.temp/SLUG/'.codebuddy-plugin/plugin.json').read_text())['displayName']['zh']
        self.assertEqual(label,'Markdown链接核对')
        self.assertEqual(len(label),12)
        self.assertLessEqual(len(label.encode('utf-16-le'))//2,15)
        self.assertGreater(len('Markdown 交付链接核对专家'),15)

    def test_current_name_across_user_entry_and_listing(self):
        label='Markdown链接核对'
        for p in (self.temp/SLUG/'README.md', self.temp/SLUG/'agents'/(SLUG+'.md'), ROOT/'experts'/SLUG/'README.md', ROOT/'tools/listing'/(SLUG+'.md')):
            self.assertIn(label,p.read_text(encoding='utf-8'))
        ix=json.loads((ROOT/'index.json').read_text()); self.assertEqual(next(r for r in ix['experts'] if r['slug']==SLUG)['display_name_zh'],label)
        self.assertEqual(next(r for r in json.loads((ROOT/'tools/listing/listing.json').read_text())['assets'] if r['slug']==SLUG)['display_name']['zh'],label)

    def setUp(self):
        d=tempfile.TemporaryDirectory(dir=self.temp,prefix="case-")
        self.addCleanup(d.cleanup)
        self.dir=Path(d.name)
        self.root=self.dir/"SYNTHETIC-ROOT"
        self.root.mkdir()
        self.out=self.dir/"result"
        self.source="manual/SYNTHETIC-SOURCE.md"

    def content(self,name,text):
        p=self.root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(text.encode("utf-8") if isinstance(text,str) else text)
        return p

    def src(self,text):
        return self.content(self.source,text)

    def run_cli(self,*args):
        return subprocess.run([sys.executable,"-I","-B",str(self.entry),*map(str,args)],
                              cwd=self.dir,capture_output=True,text=True,encoding="utf-8",timeout=60)

    def report(self,*sources,demo=False):
        args=["--demo"] if demo else ["--root",self.root,*[x for s in sources or (self.source,) for x in ("--md",s)]]
        p=self.run_cli(*args,"--output-dir",self.out)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(p.stderr,"")
        r=(self.out/"report.json").read_text(encoding="utf-8")
        m=(self.out/"report.md").read_text(encoding="utf-8")
        for private in (str(self.dir),"SYNTHETIC-","example.invalid","DO-NOT-ECHO"):
            self.assertNotIn(private,r+m+p.stdout+p.stderr)
        self.assertEqual(set(json.loads(p.stdout)),{"states"})
        return json.loads(r),m

    def single(self,text,**files):
        self.src(text)
        for n,v in files.items():
            self.content(n,v)
        return self.report()[0]["documents"][0]

    def states(self,result):
        return [e["state"] for e in result["entries"]]

    def test_package_public_metadata(self):
        path=self.temp/SLUG/".codebuddy-plugin"/"plugin.json"
        m=json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(m["name"],SLUG)
        self.assertEqual(m["version"],"1.1.0")
        self.assertEqual(m["plugin"],m["name"])
        self.assertEqual(m["defaultInitPrompt"],m["quickPrompts"][0])
        self.assertEqual(len(m["tags"]),3)
        self.assertEqual(len(m["quickPrompts"]),3)
        self.assertIn(m["displayName"]["zh"],(self.temp/SLUG/"agents"/(SLUG+".md")).read_text(encoding="utf-8"))

    def test_demo_report(self):
        r,m=self.report(demo=True)
        d=r["documents"][0]
        self.assertTrue(r["synthetic_demo"])
        self.assertEqual(d["state"],"review",d)
        for k,n in {"case_or_unicode_mismatch":1,"missing_path":1,"outside_root":1,
                    "external_skipped":1,"anchor_only":1,"wrong_type":1,"html_not_checked":1,
                    "file_present":6}.items():
            self.assertEqual(d["counts"].get(k),n,d["counts"])
        self.assertIn("不把路径存在当成链接可打开或图片可显示",m)

    def test_golden_pair(self):
        self.report(demo=True)
        for n in ("report.json","report.md"):
            self.assertEqual((self.out/n).read_bytes(),(QA/"expected"/n).read_bytes())

    def test_zip_demo_matches_qa_copy(self):
        given={v.relative_to(self.demo).as_posix():v.read_bytes() for v in self.demo.rglob("*") if v.is_file()}
        other=QA/"samples"/"demo"
        self.assertEqual(given,{v.relative_to(other).as_posix():v.read_bytes() for v in other.rglob("*") if v.is_file()})

    def test_relative_and_root_path(self):
        d=self.single("[a](../assets/x.txt)\n\n[b](/assets/x.txt)\n",**{"assets/x.txt":"dummy"})
        self.assertEqual(self.states(d),["file_present"]*2)
        self.assertEqual(d["state"],"no_local_issue")

    def test_navigates_from_source_dir(self):
        d=self.single("[a](same.md)\n\n[b](../same.md)",**{"manual/same.md":"dummy"})
        self.assertEqual(self.states(d),["file_present","missing_path"])

    def test_case_mismatch_only_after_full_resolution(self):
        d=self.single("[a](/Assets/My.txt)\n\n[b](/Assets/no.txt)",**{"assets/My.txt":"dummy"})
        self.assertEqual(self.states(d),["case_or_unicode_mismatch","missing_path"])

    def test_unicode_normalization_mismatch(self):
        d=self.single("[a](/%65%CC%81.txt)",**{"é.txt":"dummy"})
        if self.states(d)==["file_present"]:
            self.skipTest("filesystem normalizes supplied directory names")
        self.assertEqual(self.states(d),["case_or_unicode_mismatch"])

    def test_fractional_case_choices_ambiguous(self):
        self.src("[a](/FILE.txt)\n\n[b](/File.txt)")
        self.content("File.txt","x")
        self.content("file.txt","x")
        if len([p for p in self.root.iterdir() if p.name.lower()=="file.txt"])!=2:
            self.skipTest("filesystem cannot store both spellings")
        d=self.report()[0]["documents"][0]
        self.assertEqual(self.states(d),["ambiguous_name","file_present"])
        self.assertEqual(d["state"],"partial")

    def test_image_reference_and_empty_titles(self):
        d=self.single('![art][ref]\n\n[ref]: ../image.png "synthetic Title"\n',**{"image.png":"no rendering"})
        self.assertEqual(self.states(d),["file_present"])
        self.assertEqual(d["entries"][0]["kind"],"image")

    def test_nested_image_in_link(self):
        d=self.single("[![art](../art.svg)](../doc.txt)",**{"art.svg":"x","doc.txt":"x"})
        self.assertEqual({(r["kind"],r["state"]) for r in d["entries"]},{("link","file_present"),("image","file_present")})

    def test_ordinary_directory_vs_image(self):
        d=self.single("[g](/assets/)\n\n![g](/assets/)",**{"assets/file":"x"})
        self.assertEqual(self.states(d),["directory_present","wrong_type"])

    def test_file_with_trailing_slash(self):
        d=self.single("[a](/file.txt/)",**{"file.txt":"x"})
        self.assertEqual(self.states(d),["wrong_type"])

    def test_percent_utf8_and_space(self):
        d=self.single("[a](/%E8%B5%84%E6%96%99%20A.txt)",**{"资料 A.txt":"synthetic"})
        self.assertEqual(self.states(d),["file_present"])

    def test_percent_decodes_only_once(self):
        d=self.single("[a](/x%2520y.txt)",**{"x%20y.txt":"synthetic"})
        self.assertEqual(self.states(d),["file_present"])

    def test_encoded_separator_rejected(self):
        d=self.single("[a](/dir%2Fchild)\n\n[b](/dir%5Cchild)",**{"dir/child":"synthetic"})
        self.assertEqual(self.states(d),["invalid_destination"]*2)

    def test_encoded_parent_checked_before_metadata(self):
        d=self.single("[a](/%2e%2e/SYNTHETIC-EXTERNAL)")
        self.assertEqual(self.states(d),["outside_root"])

    def test_unescaped_parent_is_ok_within_root(self):
        d=self.single("[a](../assets/../file.txt)",**{"file.txt":"synthetic"})
        self.assertEqual(self.states(d),["file_present"])

    def test_scope_skips_protocols(self):
        d=self.single("[a](https://example.invalid/SYNTHETIC-A)\n\n[b](//example.invalid/SYNTHETIC-B)\n\n[c](mailto:fake@example.invalid)\n\n[direct]<https://example.invalid/hello>")
        self.assertEqual(self.states(d),["external_skipped"]*4)

    def test_empty_and_anchor_only(self):
        d=self.single("[a]()\n\n[b](#SYNTHETIC-ANCHOR)")
        self.assertEqual(self.states(d),["empty_target","anchor_only"])
        self.assertEqual(d["entries"][1]["anchor_state"],"missing")
        self.assertFalse(d["entries"][1]["anchor_unchecked"])

    def test_query_fragment_are_opaque(self):
        d=self.single("[a](/file.txt?q=SYNTHETIC-X#SYNTHETIC-Y)",**{"file.txt":"synthetic"})
        self.assertEqual(self.states(d),["file_present"])
        self.assertTrue(d["entries"][0]["anchor_unchecked"] and d["entries"][0]["query_unchecked"])

    def test_code_samples_not_turned_into_refs(self):
        q="\x60[inline](hidden.txt)\x60\n\n\x60\x60\x60md\n[fenced](hidden2.txt)\n\x60\x60\x60\n"
        self.assertEqual(self.states(self.single(q)),[])

    def test_html_not_opened_or_parsed(self):
        d=self.single('<a href="SYNTHETIC-HTML">test</a>\n')
        self.assertEqual(d["counts"]["html_not_checked"],1)
        self.assertNotIn("missing_path",d["counts"])

    def test_table_cells_with_links(self):
        d=self.single("| col |\n|---|\n| [a](../missing.txt) |\n")
        self.assertEqual(self.states(d),["missing_path"])

    def test_block_span_no_false_precise_line(self):
        d=self.single("# Heading\n\nA continued\nparagraph with [bad](miss.md).\n\n")
        self.assertEqual(d["entries"][0]["block_lines"],[3,4])

    def test_undefined_reference_not_fabricated(self):
        d=self.single("[reference][not-defined]\n")
        self.assertEqual(self.states(d),[])

    def test_hidden_targets_skipped(self):
        d=self.single("[a](/.private/secret.txt)\n\n[b](/desktop.ini)",**{".private/secret.txt":"test"})
        self.assertEqual(self.states(d),["hidden_path_skipped"]*2)
        self.assertEqual(d["state"],"partial")

    def test_symbolic_file_not_followed(self):
        self.src("[a](/alias.txt)")
        p=self.dir/"foreign.txt";p.write_text("synthetic")
        try:(self.root/"alias.txt").symlink_to(p)
        except OSError:self.skipTest("symlinks not available")
        d=self.report()[0]["documents"][0]
        self.assertEqual(self.states(d),["symlink_skipped"])

    def test_symbolic_intermediate_not_followed(self):
        self.src("[a](/alias/foo.txt)")
        d=self.dir/"foreign";d.mkdir();(d/"foo.txt").write_text("synthetic")
        try:(self.root/"alias").symlink_to(d,target_is_directory=True)
        except OSError:self.skipTest("symlinks not available")
        self.assertEqual(self.states(self.report()[0]["documents"][0]),["symlink_skipped"])

    def test_symbolic_source_not_opened(self):
        (self.root/"manual").mkdir()
        p=self.dir/"foreign.md";p.write_text("[a](/Sensitive.txt)")
        try:(self.root/self.source).symlink_to(p)
        except OSError:self.skipTest("symlinks not available")
        d=self.report()[0]["documents"][0]
        self.assertIn("symlink_skipped",d["unverified"])

    def test_multiple_missing_and_valid(self):
        self.src("empty doc")
        self.content("second.markdown","[a](not-present)")
        d=self.report(self.source,"missing.md","second.markdown")[0]["documents"]
        self.assertEqual([i["id"] for i in d],["D001","D002","D003"])
        self.assertEqual([i["state"] for i in d],["no_local_issue","not_checked","review"])

    def test_invalid_utf8(self):
        self.content(self.source,b"\xff")
        self.assertEqual(self.report()[0]["documents"][0]["unverified"],["source_encoding"])

    def test_utf8_bom(self):
        self.content(self.source,b"\xef\xbb\xbf[bad](missing)")
        self.assertEqual(self.states(self.report()[0]["documents"][0]),["missing_path"])

    def test_same_doc_utf8_heading_marks(self):
        d=self.single("# Résumé **版本**\n\n[good](#résumé-版本)\n\n[bad](#missing)\n")
        self.assertEqual([e["anchor_state"] for e in d["entries"]],["found","missing"])
        self.assertEqual(d["state"],"review")
        self.assertEqual(d["sections"][0]["coverage"],"checked")

    def test_duplicate_heading_collision_and_setext(self):
        d=self.single("# X\n# X-1\n# X\n\n**中文**   Example\n-----\n\n[a](#x-2) [b](#x-1) [c](#中文---example)")
        self.assertEqual([e["anchor_state"] for e in d["entries"]],["found"]*3)

    def test_target_markdown_titles_inlined_and_percent_decode(self):
        d=self.single("[a](other.md#api-中文-v2) [b](other.md#caf%C3%A9) [c](other.md#API-中文-v2)",
                      **{"manual/other.md":"# API [中文](docs.md) `v2`!\n\n## Café"})
        self.assertEqual([e["anchor_state"] for e in d["entries"]],["found","found","missing"])

    def test_linked_non_md_not_opened_for_anchors(self):
        d=self.single("[a](../item.txt#title)",**{"item.txt":"# title"})
        self.assertEqual(d["entries"][0]["anchor_state"],"unchecked")
        self.assertEqual(d["entries"][0]["coverage"],"partial")

    def test_html_custom_id_is_not_guessed_but_known_heading_found(self):
        d=self.single("# standard\n\nSome <a id='custom'></a> text.\n\n[a](#custom) [b](#standard)")
        links=[e for e in d["entries"] if e["kind"]=="link"]
        self.assertEqual([e["anchor_state"] for e in links],["unchecked","found"])

    def test_complex_heading_unknown_not_guessed(self):
        d=self.single("# normal\n# ![pic](art.png) complex\n\n[a](#normal) [b](#complex)")
        links=[e for e in d["entries"] if e["kind"]=="link"]
        self.assertEqual([e["anchor_state"] for e in links],["found","unchecked"])

    def test_section_coverage_and_title_opt_in(self):
        self.src("# 快速开始\n\n[a](#快速开始) [b](other.md#intro)\n\n# 进阶\n\n[c](other.md#not-there) [d](x.txt#h)\n\n# 收尾\n\n[e](https://example.invalid)")
        self.content("manual/other.md","# Intro")
        self.content("manual/x.txt","x")
        p=self.run_cli("--root",self.root,"--md",self.source,"--show-section-titles","--output-dir",self.out)
        self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads((self.out/"report.json").read_text())["documents"][0]
        self.assertEqual([(e["title"],e["coverage"]) for e in d["sections"]],[("快速开始","checked"),("进阶","partial"),("收尾","not_checked")])

    def test_anchor_file_bound_and_no_hidden(self):
        for i in range(17):self.content("manual/a%d.md"%i,"# title")
        d=self.single(" ".join("[x](a%d.md#title)"%i for i in range(17))+" [hidden](/.private/foo.md#title)",
                      **{".private/foo.md":"# title"})
        self.assertEqual(sum(e["anchor_state"]=="found" for e in d["entries"]),16)
        self.assertEqual(d["entries"][16]["anchor_state"],"unchecked")
        self.assertEqual(d["entries"][17]["state"],"hidden_path_skipped")

    def test_offline_bundle_is_used_with_isolated_python(self):
        d=self.single("# Heading\n\n[a](#heading)")
        self.assertEqual(d["parser"],"bundled_verified")
        self.assertEqual(d["entries"][0]["anchor_state"],"found")

    def test_writeback_default_off_and_one_file_only_bom_crlf(self):
        orig=b"\xef\xbb\xbf"+("# Heading\r\n\r\n[good](#heading)\r\n\r\n[bad](missing.txt)\r\n").encode()
        p=self.src(orig);other=self.content("manual/untouched.md","[a](none)")
        before=other.read_bytes()
        self.assertEqual(self.run_cli("--root",self.root,"--md",self.source,"--md","manual/untouched.md","--output-dir",self.out).returncode,0)
        self.assertEqual(p.read_bytes(),orig);self.assertEqual(other.read_bytes(),before)
        self.out=self.dir/"result2"
        run=self.run_cli("--root",self.root,"--md",self.source,"--md","manual/untouched.md","--write-back",self.source,"--output-dir",self.out)
        self.assertEqual(run.returncode,0,run.stderr)
        d=json.loads((self.out/"report.json").read_text())["documents"][0]
        self.assertEqual(d["writeback"],"written")
        self.assertEqual(other.read_bytes(),before)
        result=p.read_bytes()
        self.assertIn(b"path=missing_path",result)
        self.assertEqual(re.sub(br"\r\n<!-- workbuddy-link-audit:v1 [^\r\n]* -->\r\n\r\n",b"",result),orig)

    def test_no_final_line_ending_keeps_previous_crlf_style(self):
        orig=b"# Heading\r\n\r\n[good](#heading)"
        p=self.src(orig)
        run=self.run_cli("--root",self.root,"--md",self.source,"--write-back",self.source,"--output-dir",self.out)
        self.assertEqual(run.returncode,0,run.stderr)
        result=p.read_bytes()
        self.assertTrue(result.startswith(orig+b"\r\n"))
        self.assertNotIn(b"\n",result.replace(b"\r\n",b""))
        self.assertEqual(json.loads((self.out/"report.json").read_text())["documents"][0]["writeback"],"written")

    def test_writeback_other_target_rejected(self):
        p=self.src("[a](missing)");other=self.content("manual/b.md","[b](missing)")
        old=(p.read_bytes(),other.read_bytes())
        r=self.run_cli("--root",self.root,"--md",self.source,"--write-back","manual/b.md","--output-dir",self.out)
        self.assertNotEqual(r.returncode,0);self.assertEqual((p.read_bytes(),other.read_bytes()),old)
        self.assertFalse(self.out.exists())

    @unittest.skipUnless(hasattr(os,"link"),"hard-link support needed")
    def test_writeback_shared_hard_link_refused(self):
        p=self.src("[a](missing)")
        try:os.link(p,self.dir/"outside.md")
        except OSError:self.skipTest("hard links unavailable")
        r=self.run_cli("--root",self.root,"--md",self.source,"--write-back",self.source,"--output-dir",self.out)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads((self.out/"report.json").read_text())["documents"][0]["writeback"],"not_written_shared_file")
        self.assertEqual(p.read_text(),"[a](missing)")

    def test_writeback_does_not_change_links_or_repeat_annotation(self):
        p=self.src("# Heading\n\n[a](#heading)\n")
        self.assertEqual(self.run_cli("--root",self.root,"--md",self.source,"--write-back",self.source,"--output-dir",self.out).returncode,0)
        first=p.read_bytes()
        self.out=self.dir/"second"
        self.assertEqual(self.run_cli("--root",self.root,"--md",self.source,"--write-back",self.source,"--output-dir",self.out).returncode,0)
        d=json.loads((self.out/"report.json").read_text())["documents"][0]
        self.assertEqual(len(d["entries"]),1);self.assertEqual(d["entries"][0]["anchor_state"],"found")
        self.assertEqual(d["writeback"],"not_written_existing_annotations");self.assertEqual(p.read_bytes(),first)

    def test_writeback_markup_change_safely_refused(self):
        p=self.src("- [x](other)\n- second item\n");original=p.read_bytes()
        r=self.run_cli("--root",self.root,"--md",self.source,"--write-back",self.source,"--output-dir",self.out)
        self.assertEqual(r.returncode,0,r.stderr)
        d=json.loads((self.out/"report.json").read_text())["documents"][0]
        self.assertEqual(d["writeback"],"not_written_markup_would_change")
        self.assertEqual(p.read_bytes(),original)

    def test_missing_or_tampered_bundled_dependency_fails_closed(self):
        broken=self.dir/"broken"
        shutil.copytree(self.temp/CORE,broken)
        (broken/"references"/"mdurl-0.1.2-py3-none-any.whl").write_bytes(b"corrupt")
        p=self.src("# Heading\n\n[a](#heading)")
        # Force package lookup to be empty, even if test interpreter has the old dependencies.
        env=self.dir/"without-site"
        import venv
        venv.EnvBuilder(with_pip=False).create(env)
        py=env/("Scripts/python.exe" if os.name=="nt" else "bin/python")
        r=subprocess.run([str(py),"-I","-B",str(broken/"scripts/check_links.py"),"--root",str(self.root),"--md",self.source,"--output-dir",str(self.out)],capture_output=True,timeout=30)
        self.assertEqual(r.returncode,0,r.stderr)
        d=json.loads((self.out/"report.json").read_text())["documents"][0]
        self.assertEqual(d["unverified"],["missing_dependency"])
        self.assertEqual(d["entries"],[])
        self.assertEqual(p.read_text(),"# Heading\n\n[a](#heading)")

    def test_max_source_bytes_plus_one(self):
        self.content(self.source,b"a"*524289)
        self.assertIn("source_limit",self.report()[0]["documents"][0]["unverified"])

    def test_max_source_bytes_accepted(self):
        self.content(self.source,b"a\n"*262144)
        self.assertEqual(self.report()[0]["documents"][0]["state"],"no_local_issue")

    def test_entry_cap_explicit(self):
        self.src("\n\n".join(["[a](/does-not-exist)"]*1201))
        d=self.report()[0]["documents"][0]
        self.assertEqual(len(d["entries"]),1200)
        self.assertEqual(d["state"],"partial")
        self.assertIn("candidate_limit",d["unverified"])

    def test_above_twelve_sources_rejected(self):
        q=self.run_cli("--root",self.root,*[v for i in range(13) for v in ("--md",self.source)],"--output-dir",self.out)
        self.assertNotEqual(q.returncode,0)
        self.assertFalse(self.out.exists())

    def test_absolute_source_refused(self):
        d=self.report(self.root/self.source)[0]["documents"][0]
        self.assertEqual(d["unverified"],["source_path_invalid"])

    def test_outside_source_refused(self):
        d=self.report("../SYNTHETIC-NOT-READ.md")[0]["documents"][0]
        self.assertEqual(d["unverified"],["outside_root"])

    def test_output_inside_input_root_refused(self):
        r=self.run_cli("--root",self.root,"--md",self.source,"--output-dir",self.root/"bad-output")
        self.assertNotEqual(r.returncode,0)
        self.assertFalse((self.root/"bad-output").exists())

    def test_output_existing_refused_and_preserved(self):
        self.out.mkdir()
        item=self.out/"report.md";item.write_text("unchanged")
        q=self.run_cli("--demo","--output-dir",self.out)
        self.assertNotEqual(q.returncode,0)
        self.assertEqual(item.read_text(),"unchanged")

    def test_bad_cli_does_not_echo_arguments(self):
        q=self.run_cli("--ignored","SYNTHETIC-SECRET")
        self.assertNotEqual(q.returncode,0)
        self.assertNotIn("SYNTHETIC-",q.stderr)

    def test_no_source_or_target_writes(self):
        p=self.src("[a](/file.txt)")
        t=self.content("file.txt","synthetic not opened")
        before=(p.read_bytes(),t.read_bytes())
        self.report()
        self.assertEqual(before,(p.read_bytes(),t.read_bytes()))
        self.assertEqual({i.name for i in self.out.iterdir()},{"report.md","report.json"})

    @unittest.skipUnless(os.name=="posix","POSIX mode bits only")
    def test_reports_private_mode(self):
        self.report(demo=True)
        for path in [self.out,*self.out.iterdir()]:
            self.assertEqual(stat.S_IMODE(path.stat().st_mode)&0o077,0)

    def test_guarded_worker_no_network_or_target_reads(self):
        source=self.src("[a](/target.txt)\n\n[b](https://example.invalid/SYNTHETIC-B)")
        target=self.content("target.txt","synthetic target")
        guard="""import os,runpy,sys
entry,source_root,item,target=sys.argv[1:]
def guard(event,args):
    if event.startswith("socket."): raise SystemExit(73)
    if event=="open" and isinstance(args[0],(str,bytes)) and os.fsdecode(args[0])==target:
        raise SystemExit(74)
sys.addaudithook(guard)
sys.argv=[entry,"--internal-worker",source_root,item]
runpy.run_path(entry,run_name="__main__")
"""
        p=subprocess.run([sys.executable,"-I","-B","-c",guard,str(self.entry),str(self.root),self.source,str(target)],
                         capture_output=True,encoding="utf-8",timeout=15)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(self.states(json.loads(p.stdout)),["file_present","external_skipped"])


if __name__=="__main__":
    unittest.main(verbosity=2)
