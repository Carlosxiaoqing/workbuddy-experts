"""Read only an explicit final ZIP; compare the same synthetic cases across releases.
python3 -I -B compare.py INPUT.zip --expected-sha256 HASH [--require-gate]
"""
import argparse, hashlib, json, pathlib, platform, subprocess, sys, tempfile, zipfile
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("archive",type=pathlib.Path)
p.add_argument("--expected-sha256",required=True)
p.add_argument("--require-gate",action="store_true")
a=p.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
actual=sha(a.archive.read_bytes())
if actual!=a.expected_sha256: sys.exit("unexpected artifact fingerprint")
cases=json.loads(pathlib.Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
res=[]
with tempfile.TemporaryDirectory(prefix="wb-subtitle-benchmark-") as td:
 t=pathlib.Path(td)
 with zipfile.ZipFile(a.archive) as z:
  names=[n for n in z.namelist() if n== "subtitle-handoff-preflight/scripts/preflight.py"]
  if len(names)!=1: sys.exit("missing/ambiguous packaged entry")
  scr=t/"preflight.py";scr.write_bytes(z.read(names[0]))
 for i,c in enumerate(cases):
  s=t/("s%02d.vtt"%i); out=t/("report%02d"%i)
  v=("WEBVTT\n\n00:00.000 --> 00:02.000"+(" "+c["setting"] if c["setting"] else "")+"\nK_SYNTH_42\n").encode("utf-8");s.write_bytes(v)
  run=subprocess.run([sys.executable,"-I","-B",str(scr),"--track",str(s),"--output-dir",str(out)],capture_output=True,timeout=10)
  if run.returncode:sys.exit("test program failed at case "+str(i))
  j=(out/"report.json").read_text(encoding="utf-8");m=(out/"report.md").read_text(encoding="utf-8")
  r=json.loads(j);tr=r["tracks"][0];issues=[x["code"] for x in tr["issues"]]
  nc=tr["cue_count"]==1 and tr["structural_complete"] is True and not any(x["severity"]=="error" for x in tr["issues"])
  priv=all(val not in j+m for val in ("K_SYNTH_42",str(t)))
  disp=tr["state"]=="review" and issues==[c["issue"]] and tr["issues"][0].get("severity")=="review" and tr["issues"][0].get("line")==3 and tr["issues"][0].get("cue")==1 if c["issue"] else tr["state"]=="no_indicators" and not issues
  res.append({"id":c["id"],"expected":c["issue"] or "no_indicators","observed":issues or tr["state"],"verdict_match":disp,"cue_preserved":nc,"input_unchanged":s.read_bytes()==v,"privacy":priv})
rows=[]
for cs in [("valid",False),("invalid",True)]:
 rr=[r for r in res if (r["expected"]!="no_indicators")==cs[1]];rows.append((cs[0],"%.0f/%d"%(sum(r["verdict_match"] for r in rr),len(rr))))
gate=all(r["verdict_match"] and r["cue_preserved"] and r["privacy"] and r["input_unchanged"] for r in res)
print(json.dumps({"python":platform.python_version(),"platform":platform.system(),"version_archive_sha256":actual,"corpus_sha256":sha(pathlib.Path(__file__).with_name("cases.json").read_bytes()),"score":dict(rows),"gate":gate,"cases":res},indent=2,ensure_ascii=False))
if a.require_gate and not gate: sys.exit(1)
