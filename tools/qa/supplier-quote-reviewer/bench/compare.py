"""Two exact product ZIPs receive the same synthetic user files. No real account or procurement data."""
import argparse,hashlib,json,platform,subprocess,sys,tempfile,zipfile
from pathlib import Path
H=Path(__file__).resolve().parent
OLD='b20af9335aa7ab9aba4bcc060822e7f25aafb8475d9c4a0ab8d7543dcc010edb'
NEW='11dafcb85de2d8296bed02b173010a6464ad30e593b887fe2449a6d3e979b3c2'
FIELDS=['six_rows','two_groups','decimal_tax_36_42_cny','other_36_63_cny','lowest_eligible_A','preserve_expired_no_win','retain_pending_no_win','unknown_freight_not_zero_and_no_winner','literal_statement','all_3_boundaries','no_current_evidence_no_winner_with_numeric_facts']
dig=lambda b:hashlib.sha256(b).hexdigest()
def stage(zp,w):
 sha=dig(zp.read_bytes());assert sha in (OLD,NEW)
 with zipfile.ZipFile(zp) as z:
  assert not z.testzip()
  for n in z.namelist():
   assert n.startswith('supplier-quote-reviewer/') and not set(Path(n).parts)&{'..','.'}
  z.extractall(w)
 return sha,next(w.rglob('review.py'))
def call(entry,tmp,tag,args):
 out=tmp/(tag+'.json')
 r=subprocess.run([sys.executable,'-I','-B',str(entry),*map(str,args),'--out',str(out)],capture_output=True,text=True,timeout=10)
 assert 'Traceback' not in r.stderr and all(x not in r.stdout+r.stderr for x in ('合成甲','合成试验轮',str(tmp)))
 return json.loads(out.read_text()) if out.exists() else {},r.returncode
def bench(zp):
 with tempfile.TemporaryDirectory() as t:
  w=Path(t);sha,entry=stage(zp,w);current=H/'quote-1003.csv';rules=H/'review_rules.md';confirm=H/'confirmed.synthetic.txt'
  orig={p:dig(p.read_bytes()) for p in [current,rules,confirm]}; base=['--current',current,'--rules',rules]
  full,rc=call(entry,w,'confirmed',[*base,'--round-source',confirm])
  partial,rcp=call(entry,w,'unconfirmed',base)
  if sha==OLD:
   # Old CLI cannot accept rule or evidence files. Show its best native route separately.
   old,rcn=call(entry,w,'legacy-native',['--current',current,'--current-label','合成试验轮','--current-confirmed'])
   assert rc!=0 and rcp!=0 and rcn==0 and old['status']=='blocked' and len(old['materials'])==0
  rows=full.get('明细',[]);groups=full.get('结论',{});g=groups.get('逐物料',[]);partialrows=partial.get('明细',[])
  vals=[len(rows)==6,len(g)==2, bool(rows) and (rows[0]['含税到货总额'],rows[0]['币种'])==('36.42','CNY'),bool(rows) and rows[1]['含税到货总额']=='36.63',bool(g) and g[0]['最低供应商']==['合成甲'],
        bool(rows) and rows[2]['归类']=='排除' and '有效期不足' in rows[2]['原因'],bool(rows) and rows[3]['归类']=='排除' and '待补录' in rows[3]['原因'],bool(rows) and rows[4]['含税到货总额'] is None and g[1]['最低供应商'] is None,
        groups.get('用户声明')==['本表仅供本次采购演示，不构成下单授权。'],groups.get('原规则边界')==['不跨币种比较。','不把待确认的运费视为零。','不按文件名或时间推断当前轮。'],
        bool(partialrows) and partialrows[0]['含税到货总额']=='36.42' and all(q['最低供应商'] is None for q in partial['结论']['逐物料'])]
  assert all(dig(p.read_bytes())==a for p,a in orig.items())
  return {'zip_sha256':sha,'interpreter':platform.python_version(),'system':platform.system(),'scope':'synthetic 6-row example; not platform evaluation files','fixture_sha256':{p.name:a for p,a in orig.items()},'criteria':dict(zip(FIELDS,vals)),'score':sum(vals),'total':len(vals),'native_status':'blocked, 0 materials' if sha==OLD else '6 details / 2 conclusions'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('candidate',type=Path);a=p.parse_args()
 old,new=bench(a.baseline),bench(a.candidate);assert old['score']==0 and new['score']==len(FIELDS)
 print(json.dumps({'old':old,'new':new},ensure_ascii=False,indent=2))
