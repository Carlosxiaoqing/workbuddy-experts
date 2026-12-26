"""Build a self-contained, printable HTML file from explicitly selected local materials."""
import argparse, base64, csv, hashlib, html, io, json, os, re, subprocess, sys, tempfile, zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--demo",action="store_true")
p.add_argument("--out",required=True,type=Path)
p.add_argument("--input",type=Path,nargs="+")


def check(ok,msg):
    if not ok: raise ValueError(msg)


def esc(value):
    return html.escape("" if value is None else str(value),quote=True)


def table(head,rows):
    cells=lambda xs,tag:"<tr>"+"".join("<"+tag+">"+esc(x)+"</"+tag+">" for x in xs)+"</tr>"
    return ("<table><thead>"+cells(head,"th")+"</thead><tbody>"+
            "".join(cells(row,"td") for row in rows)+"</tbody></table>" if rows else "<p>没有符合条件的记录。</p>")


def run(name,*args):
    job=subprocess.run([sys.executable,"-IB",str(ROOT/name),*map(str,args)],capture_output=True,text=True,timeout=160)
    check(job.returncode==0,(job.stderr or "处理未完成，请检查依赖与输入格式。")[-320:])


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def input_list(a,low=1,high=1):
    check(low<=len(a.input)<=high,"输入文件数量不符合要求。")
    return a.input


def main():
    args=p.parse_args()
    check(bool(args.demo)!=bool(args.input),"请单独使用 --demo 或 --input。")
    out=args.out
    check(out.suffix.lower()==".html" and not os.path.lexists(out) and out.parent.is_dir(),"请提供已有目录中的新 HTML 文件名。")
    if args.input:
        for path in args.input:
            check(not path.is_symlink() and path.is_file() and path.stat().st_size<=42*1024**2,"仅接受用户点名的本地普通文件，单件最多 42 MiB。")
        args.input=[f.resolve() for f in args.input]
    with tempfile.TemporaryDirectory() as folder:
        title,note,body=report(args,Path(folder).resolve())
    page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';img-src data:;base-uri 'none'">
<style>*{box-sizing:border-box}body{max-width:1090px;margin:auto;padding:4%;font:16px/1.6 system-ui,sans-serif;color:#173b45;overflow-wrap:anywhere}
small{color:#206354}h1{font-size:1.85rem;margin:.4em 0}h2{font-size:1.2rem;margin-top:1.6em}table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:.55em;border:1px solid #c9d5d2;text-align:left}
th{background:#e4f4ed}section{break-inside:avoid;border:1px solid #bacac6;margin:1em 0;padding:.8em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1em}.tile{border:1px dashed #8aaba4;padding:1em;text-align:center;break-inside:avoid}
.tile img{width:100%;height:175px;object-fit:contain}.badge{height:56mm;width:88mm;padding:6mm;border:1px dashed #6e918d;text-align:center;display:inline-block;vertical-align:top;break-inside:avoid}
.big{display:block;font-size:1.7em;margin:.3em 0}tr{break-inside:avoid}@page{size:A4;margin:12mm}@media print{body{padding:0;color:#132b36}thead{display:table-header-group}th,td{font-size:10pt}.grid{grid-template-columns:1fr 1fr 1fr}}</style>"""
    page+=f"<title>{esc(title)}</title><body><small>{'模拟材料' if args.demo else '本地生成'}　/　请核对后使用</small><h1>{esc(title)}</h1><p>{esc(note)}</p>{body}</body></html>"
    with os.fdopen(os.open(out,os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600),'wb') as f:
        f.write(page.encode("utf-8"))
    print(json.dumps({"title":title,"file":out.name,"demo":args.demo},ensure_ascii=False))
