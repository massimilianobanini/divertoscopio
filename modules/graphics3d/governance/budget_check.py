#!/usr/bin/env python3
"""Read-only budget gate; no network, commits or deployment. Python stdlib only."""
import argparse, collections, json, os, re, subprocess, sys
from pathlib import Path, PurePosixPath
POLICY=json.loads(Path(__file__).with_name('budget.json').read_text())

def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args])

def tree(root,ref):
    out={}
    for raw in git(root,'ls-tree','-r','-l','-z',ref).split(b'\0'):
        if not raw: continue
        meta,name=raw.split(b'\t',1);mode,kind,oid,size=meta.decode('ascii').split()
        p=name.decode('utf-8','surrogateescape')
        if kind!='blob' or mode not in ('100644','100755'):raise ValueError('unsupported tracked entry: '+p)
        out[p]=(int(size),oid)
    return out

def disk(root,prefix=''):
    import hashlib
    out={};root=Path(root)
    if not root.is_dir() or root.is_symlink():raise ValueError('invalid directory: '+str(root))
    for base,dirs,files in os.walk(root,followlinks=False):
        for name in dirs+files:
            if (Path(base)/name).is_symlink():raise ValueError('symlink not allowed: '+str(Path(base)/name))
        if '.git' in dirs:dirs.remove('.git')
        for name in files:
            f=Path(base)/name
            if not f.is_file():raise ValueError('nonregular file: '+str(f))
            p=prefix+f.relative_to(root).as_posix(); size=f.stat().st_size
            # SHA-1 Git blob hash for comparison, not for security.
            h=hashlib.sha1(f'blob {size}\0'.encode())
            with f.open('rb') as stream:
                for block in iter(lambda:stream.read(65536),b''):h.update(block)
            out[p]=(size,h.hexdigest())
    return out

def metrics(files):
    dirs=collections.defaultdict(set);depth=0
    for p in files:
        parts=PurePosixPath(p).parts
        if not parts or any(x in ('.','..') for x in parts) or p.startswith('/'):raise ValueError('invalid path')
        depth=max(depth,len(parts)-1)
        for i,k in enumerate(parts):dirs['/'.join(parts[:i])].add(k)
    total=sum(x[0] for x in files.values());graphics=sum(x[0] for p,x in files.items() if p.startswith('modules/graphics3d/'))
    biggest=max(files,key=lambda p:files[p][0],default='');widest=max(dirs,key=lambda p:len(dirs[p]),default='')
    return {'files':len(files),'tree_bytes':total,'graphics_bytes':graphics,'non_graphics_bytes':total-graphics,'file_bytes':files[biggest][0] if biggest else 0,'largest_file':biggest,'directory_entries':len(dirs[widest]) if dirs else 0,'widest_directory':widest,'directory_depth':depth}

def evaluate(files,base=None,extra=None,policy=POLICY):
    m=metrics(files)
    if base is not None:
        changed=set(files)|set(base); changed={p for p in changed if files.get(p)!=base.get(p)}
        m.update(changed_paths=len(changed),added_or_changed_bytes=sum(files[p][0] for p in changed if p in files))
    if extra:m.update(extra)
    checks=[]
    for k,v in policy.items():
        if not isinstance(v,dict) or not {'warn','stop'}<=v.keys():continue
        n=m.get(k);status='NOT_MEASURED' if n is None else 'STOP' if n>=v['stop'] else 'WARN' if n>=v['warn'] else 'PASS'
        checks.append({'metric':k,'value':n,'warn':v['warn'],'stop':v['stop'],'status':status})
    return {'metrics':m,'checks':checks,'measured_gate':'STOP' if any(c['status']=='STOP' for c in checks) else 'WARN' if any(c['status']=='WARN' for c in checks) else 'PASS','complete':not any(c['status']=='NOT_MEASURED' for c in checks)}

def main():
    p=argparse.ArgumentParser(description=__doc__);mode=p.add_mutually_exclusive_group(required=True);mode.add_argument('--repo',type=Path);mode.add_argument('--directory',type=Path,help='candidate directory with paths relative to repository root, not a private archive');p.add_argument('--ref',default='HEAD');p.add_argument('--base-ref');p.add_argument('--pages-dir',type=Path);p.add_argument('--overlay-graphics',type=Path,help='replace modules/graphics3d in ref by contents of this candidate module');p.add_argument('--history-bytes',type=int);p.add_argument('--traffic-bytes',type=int);p.add_argument('--deploy-seconds',type=int);p.add_argument('--initial-request-bytes',type=int);p.add_argument('--require-all',action='store_true');a=p.parse_args()
    if a.directory and (a.base_ref or a.overlay_graphics):p.error('base-ref/overlay require --repo')
    files=tree(a.repo,a.ref) if a.repo else disk(a.directory)
    base=tree(a.repo,a.base_ref) if a.base_ref else (dict(files) if a.overlay_graphics else None)
    if a.overlay_graphics:files={k:v for k,v in files.items() if not k.startswith('modules/graphics3d/')};files.update(disk(a.overlay_graphics,'modules/graphics3d/'))
    extra={k:v for k,v in [('git_history_bytes',a.history_bytes),('pages_monthly_bytes',a.traffic_bytes),('pages_deploy_seconds',a.deploy_seconds),('required_graphics_request_bytes',a.initial_request_bytes)] if v is not None}
    if any(v<0 for v in extra.values()):p.error('negative metric')
    if a.pages_dir:extra['pages_bytes']=sum(v[0] for v in disk(a.pages_dir).values())
    result=evaluate(files,base,extra);print(json.dumps(result,indent=2,ensure_ascii=True));return 2 if result['measured_gate']=='STOP' or (a.require_all and not result['complete']) else 0
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,subprocess.CalledProcessError) as e:print(str(e),file=sys.stderr);sys.exit(2)
