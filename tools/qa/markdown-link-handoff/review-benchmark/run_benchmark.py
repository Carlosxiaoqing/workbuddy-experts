"""Replay identical synthetic review input using actual old and candidate ZIP in clean venvs."""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys, tempfile, venv, zipfile
from pathlib import Path
A=argparse.ArgumentParser()
A.add_argument("--old",type=Path,required=True);A.add_argument("--new",type=Path,required=True)
args=A.parse_args();fixture_path=Path(__file__).with_name("fixture.json");FIX=json.loads(fixture_path.read_text())
def digest(b):return hashlib.sha256(b).hexdigest()
def unpack(z,d):
    with zipfile.ZipFile(z) as f:
        assert f.testzip() is None
        for member in f.namelist():
            q=(d/member)
            assert q.resolve().is_relative_to(d.resolve())
            if not member.endswith("/"):
                q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(f.read(member))
    return d/"markdown-link-handoff/skills/markdown-link-core/scripts/check_links.py"
def python(env):
    venv.EnvBuilder(with_pip=False).create(env)
    return env/("Scripts/python.exe" if os.name=="nt" else "bin/python")
def command(py,entry,root,output,extra=()):
    cmd=[str(py),"-I","-B",str(entry),"--root",str(root),"--md",FIX["source_relative"],"--output-dir",str(output),*extra]
    p=subprocess.run(cmd,timeout=30,capture_output=True)
    d=None
    if output.is_dir() and (output/"report.json").is_file() and (output/"report.md").is_file():
        d=json.loads((output/"report.json").read_text())["documents"][0]
    e=d["entries"] if d else []
    anchors=[r.get("anchor_state","not_implemented") for r in e]
    sections=[r["coverage"] for r in d.get("sections",[]) if r["heading_line"] is not None] if d else []
    cov=[r.get("coverage","not_implemented") for r in e]
    return {"cli_exit":p.returncode,"report_pair":bool(d),"documents":1 if d else 0,"entries":len(e),
            "unverified":d.get("unverified",[]) if d else None,"parser":d.get("parser") if d else None,
            "anchor_results":anchors,"anchor_matches":sum(a==b for a,b in zip(anchors,FIX["expected_anchors"])),
            "entry_coverage_matches":sum(a==b for a,b in zip(cov,FIX["expected_cover"])),
            "sections":sections,"section_matches":sum(a==b for a,b in zip(sections,FIX["expected_sections"])),
            "writeback":d.get("writeback") if d else None}
with tempfile.TemporaryDirectory(prefix="md-review-benchmark-") as td:
    t=Path(td);old=unpack(args.old,t/"old");new=unpack(args.new,t/"new")
    py_clean=python(t/"empty")
    py_installed=python(t/"legacy")
    # Install only into this disposable baseline environment by copying verified, intact upstream wheel members.
    pure=Path(subprocess.check_output([str(py_installed),"-I","-c","import sysconfig;print(sysconfig.get_path('purelib'))"],text=True).strip())
    wheels={"markdown_it_py-4.4.0-py3-none-any.whl":"54aabf22be5c222fb6267aa11bed4c616658c7cee1ba0dc9bd87a1e3258395ad","mdurl-0.1.2-py3-none-any.whl":"84008a41e51615a49fc9966191ff91509e3c40b939176e643fd50a5c2196b8f8"}
    clean=subprocess.run([str(py_clean),"-I","-c","import importlib.util;assert importlib.util.find_spec('markdown_it') is None and importlib.util.find_spec('mdurl') is None"],check=True)
    for name,sha in wheels.items():
        q=new.parent.parent/"references"/name;assert digest(q.read_bytes())==sha
        with zipfile.ZipFile(q) as z:
            for n in z.namelist():
                x=pure/n
                assert x.resolve().is_relative_to(pure.resolve())
                if not n.endswith("/"):
                    x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(z.read(n))
    root=t/"input";(root/"docs").mkdir(parents=True)
    p=root/FIX["source_relative"];orig=b"\xef\xbb\xbf"+("\r\n".join(FIX["source_utf8_bom_crlf_lines"])+"\r\n").encode("utf8")
    p.write_bytes(orig);guide=root/"docs/guide.md";guide.write_text(FIX["target_markdown"],encoding="utf8")
    data=root/"docs/data.pdf";data.write_text(FIX["nonmarkdown_content"],encoding="utf8")
    target_hash=(digest(guide.read_bytes()),digest(data.read_bytes()))
    result={"old_no_installed_dependencies":command(py_clean,old,root,t/"r1"),
            "old_preinstalled_exact_dependencies":command(py_installed,old,root,t/"r2"),
            "new_no_installed_dependencies":command(py_clean,new,root,t/"r3")}
    result["default_inputs_unchanged"]=p.read_bytes()==orig and (digest(guide.read_bytes()),digest(data.read_bytes()))==target_hash
    result["old_explicit_writeback"]=command(py_installed,old,root,t/"r4",("--write-back",FIX["source_relative"]))
    assert p.read_bytes()==orig
    result["new_explicit_writeback"]=command(py_clean,new,root,t/"r5",("--show-section-titles","--write-back",FIX["source_relative"]))
    after=p.read_bytes();m=br"\r\n<!-- workbuddy-link-audit:v1 [^\r\n]* -->\r\n\r\n"
    result["new_annotations"]=len(re.findall(m,after))
    result["new_original_bytes_preserved"]=re.sub(m,b"",after)==orig
    result["other_targets_preserved"]=(digest(guide.read_bytes()),digest(data.read_bytes()))==target_hash
    a=result["new_no_installed_dependencies"];b=result["new_explicit_writeback"]
    result["gate"]=(a["entries"]==5 and a["anchor_matches"]==a["entry_coverage_matches"]==5 and a["section_matches"]==3 and b["writeback"]=="written" and result["new_annotations"]==5 and result["new_original_bytes_preserved"] and result["other_targets_preserved"] and result["default_inputs_unchanged"])
    print(json.dumps({"python":sys.version.split()[0],"platform":sys.platform,"fixture_sha256":digest(fixture_path.read_bytes()),"old_zip_sha256":digest(args.old.read_bytes()),"new_zip_sha256":digest(args.new.read_bytes()),"results":result},ensure_ascii=False,indent=2))
    if not result["gate"]:sys.exit(1)
