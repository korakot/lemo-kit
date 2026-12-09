"""Read bench/run.py logs and print a CSV: slug, frames, secs, per10s24 (render seconds per 10 s at 24 fps), status, error."""
import csv, glob, os, re, sys
OUT=os.environ.get('OUT','/tmp/lemo-bench-out'); rows=[]
noise = re.compile(r'^\s*$|^\s*at |^Node\.js|^\s*\^|^BENCH_EXIT|%|━|#{3,}|#=#|^\s*[{}]\s*$')
for log in sorted(glob.glob(f'{OUT}/*.log')):
    slug=os.path.basename(log)[:-4]; L=open(log,errors='replace').read().splitlines()
    m=[re.match(r'done (\S+) (\d+) frames (\d+)s', l) for l in L]; m=[x for x in m if x]
    ex=[l for l in L if l.startswith('BENCH_EXIT')]; rc=ex[-1].split()[1] if ex else 'RUNNING'
    frames=secs=per=''; err=''
    if m:
        frames=sum(int(x[2]) for x in m); secs=sum(int(x[3]) for x in m); per=round(secs*240/frames,1)
    if rc=='RUNNING': continue
    if rc=='0': status='ok'
    elif rc=='TIMEOUT': status='timeout'
    else: status='failed'
    if status!='ok':
        cand=[l.strip() for l in L if not noise.search(l)]
        pri=[l for l in cand if re.search(r'error|Error|✗|DIFF|failed|not found|No such|denied|429|403|Traceback|must|missing', l)]
        err=(pri or cand or [''])[-1][:200]
    if status!='ok' and m: status+='-after-render'
    rows.append(dict(slug=slug,frames=frames,secs=secs,per10s24=per,status=status,error=err))
w=csv.DictWriter(sys.stdout,fieldnames=['slug','frames','secs','per10s24','status','error']); w.writeheader(); w.writerows(rows)
