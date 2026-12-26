"""Convert explicitly supplied, local inputs to new files. No uploads or installation."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal as D, ROUND_CEILING
from hashlib import sha256
from html import escape as esc
from pathlib import Path
import argparse, csv, io, json, os, re, sys, math
from urllib.parse import unquote

def check(ok,message):
    if not ok: raise ValueError(message)

def txt(v,cap=180):
    check(isinstance(v,str) and 0<len(v.strip())<=cap and not re.search(r'[\x00-\x1f\x7f]',v),'文本含空值、换行、控制符或超过长度。')
    return v.strip()

def number(v,minimum=1,maximum=1000000):
    check(type(v) is int and minimum<=v<=maximum,'数量超出范围或不是整数。')
    return v

def money(v,negative=False):
    v=txt(v)
    check(re.fullmatch(r'-?(?:0|[1-9][0-9]{0,10})(?:\.[0-9]{1,2})?',v) and (negative or not v.startswith('-')),'金额须为同一币种的十进制字符串，最多两位小数。')
    return D(v)

def items(obj,key,limit=200,minimum=1):
    rows=obj[key]
    check(type(rows) is list and minimum<=len(rows)<=limit,'请核对 '+key+' 的条数及数组格式。')
    return rows

def csvfile(rows):
    buf=io.StringIO(newline='');w=csv.writer(buf,quoting=csv.QUOTE_ALL)
    for row in rows:
        w.writerow([("'"+v if isinstance(v,str) and (v.lstrip().startswith(("=","+","-","@")) or re.fullmatch(r"0\d+|\d{15,}",v)) else v) for v in row])
    return buf.getvalue().encode('utf-8-sig')

def selected(path,cap=8_000_000):
    p=Path(path)
    check(p.is_absolute() and not p.is_symlink() and p.is_file() and p.stat().st_size<=cap,'仅接受点名的普通本地文件绝对路径，请核对路径及文件大小。')
    return p

def html(title,body,script=''):
    policy="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
    css="""body{font:16px/1.7 -apple-system,BlinkMacSystemFont,'PingFang SC',sans-serif;margin:3% auto;max-width:920px;padding:16px;background:#f5f4ee;color:#143d42;overflow-wrap:anywhere}b,em,small{color:#136759}h1,h2{line-height:1.4}article{background:white;border-radius:14px;padding:20px;margin:12px 0;border:1px solid #d9e3de}button,a{cursor:pointer;color:#005949}button{font:inherit;border:1px solid #006458;background:#e6f1ec;padding:8px 14px;border-radius:8px;margin:6px 8px 6px 0}progress{width:100%;accent-color:#136759}a{margin-right:10px}small{font-size:14px}svg{width:100%;max-height:470px}article:target{border:3px solid #007864}"""
    return (f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{policy}"><title>{esc(title)}</title><style>{css}</style><main><h1>{esc(title)}</h1>{body}</main><script>{script}</script></html>').encode()

def strict(d):
    check(len(dict(d))==len(d),'输入包含重复字段。')
    return dict(d)

def main():
    parser=argparse.ArgumentParser()
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo',action='store_true');source.add_argument('--input',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    arg=parser.parse_args()
    check(not arg.out.exists() and arg.out.parent.is_dir() and not arg.out.is_symlink(),'请提供尚未使用的输出目录。')
    obj=DEMO if arg.demo else json.loads(selected(arg.input).read_text(encoding='utf-8-sig'),object_pairs_hook=strict)
    check(type(obj) is dict and set(obj)<=set(DEMO)|set(globals().get('OPTIONAL',[])),'输入字段与说明不一致。')
    files=run(obj)
    arg.out.mkdir(mode=0o700)
    for name,raw in files.items():
        with (arg.out/name).open('xb') as w:w.write(raw)
    print(json.dumps({'demo':arg.demo,'files':list(files)},ensure_ascii=False))
