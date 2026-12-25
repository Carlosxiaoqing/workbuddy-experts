"""Exercise the actual shipping CLI with fixed public synthetic cases; do not import it."""
import argparse, hashlib, json, os, platform, subprocess, sys, tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SLUG='eml-evidence-index'
def sha(b):return hashlib.sha256(b).hexdigest()
def run(archive):
    cases=json.loads((HERE/'cases.json').read_text())
    with tempfile.TemporaryDirectory() as td:
        t=Path(td)
        with ZipFile(archive) as z:
            assert z.testzip() is None
            assert all(n.startswith(SLUG+'/') and '..' not in Path(n).parts and len(Path(n).parts)<=3 for n in z.namelist())
            z.extractall(t)
        argv=[sys.executable,'-I','-B',str(t/SLUG/'scripts/inventory.py')]
        files=[]
        for i,(_,header,_,_) in enumerate(cases):
            p=t/('private-'+str(i)+'.eml')
            p.write_bytes(('From: synthetic@private.invalid\r\nSubject: DO-NOT-LOG-SUBJECT\r\nDate: '+header+
                           '\r\nContent-Type: text/plain\r\n\r\nDO-NOT-LOG-BODY\r\n').encode('ascii'))
            argv+=['--file',str(p)];files.append(p)
        before=[sha(p.read_bytes()) for p in files]
        runs={}
        for label,extra in [('default',[]),('opt_in',['--include-day'])]:
            out=t/label
            cp=subprocess.run(argv+extra+['--output-dir',str(out)],check=True,capture_output=True,timeout=15)
            assert sorted(x.name for x in out.iterdir())==['inventory.json','inventory.md']
            blob=b'\n'.join([cp.stdout,cp.stderr,*[p.read_bytes() for p in out.iterdir()]])
            for token in [b'synthetic@private.invalid',b'DO-NOT-LOG',b'private-0.eml',os.fsencode(td)]:
                assert token not in blob
            runs[label]=json.loads((out/'inventory.json').read_bytes())['records']
            if label=='default':
                assert not any(str(c[3]).encode() in blob for c in cases if c[3] is not None)
        isolated=t/'guarded'
        subprocess.run([sys.executable,'-I','-B',str(HERE/'offline_guard.py'),argv[3],str(isolated),
                        *argv[4:],'--include-day'],capture_output=True,check=True,timeout=15)
        assert (isolated/'inventory.json').read_bytes()==(t/'opt_in'/'inventory.json').read_bytes()
        assert (isolated/'inventory.md').read_bytes()==(t/'opt_in'/'inventory.md').read_bytes()
        assert before==[sha(p.read_bytes()) for p in files]
        detail=[]
        for (case,_,kind,target),r,d in zip(cases,runs['opt_in'],runs['default']):
            assert 'header_utc_day' not in d and d['flags']==r['flags']
            assert 'header_utc_day' in r
            expected_flag={'unknown':'unknown_date_timezone','invalid':'ambiguous_or_invalid_date'}.get(kind)
            ok=(r['header_utc_day']==target and r['flags']==([expected_flag] if expected_flag else [])
                and r['state']==('inventoried' if kind=='known' else 'review'))
            detail.append(dict(case=case,kind=kind,expected=target,actual=r['header_utc_day'],state=r['state'],flags=r['flags'],passed=ok))
        return dict(zip_sha256=sha(Path(archive).read_bytes()),cases_sha256=sha((HERE/'cases.json').read_bytes()),python=platform.python_version(),system=platform.system(),offline_audit="pass",detail=detail,passed=sum(1 for r in detail if r['passed']),total=len(detail))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('zip',type=Path);p.add_argument('--record-only',action='store_true');args=p.parse_args()
    result=run(args.zip);print(json.dumps(result,indent=2))
    if not args.record_only and result['passed']!=result['total']:sys.exit(1)
