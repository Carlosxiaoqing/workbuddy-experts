"""Optional stronger terminal smoke: run the unchanged, extracted user entry with an audit hook."""
import json, os, runpy, sys
from pathlib import Path
entry,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
def guard(event,args):
    if event.startswith(('socket.','subprocess.')) or event in {'os.system','os.posix_spawn'}:
        raise RuntimeError('external side effect denied')
    if event in ('open','os.mkdir','os.remove','os.rename','os.rmdir'):
        if event=='open' and not (args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC)):
            return
        candidates=args[:2] if event=='os.rename' else args[:1]
        for p in candidates:
            if isinstance(p,(str,bytes)):
                path=Path(os.fsdecode(p)).resolve()
                if path!=out and out not in path.parents:
                    raise RuntimeError('write outside permitted output denied')
sys.addaudithook(guard)
sys.argv=[str(entry),*sys.argv[3:],'--output-dir',str(out)]
runpy.run_path(str(entry),run_name='__main__')
