"""Time every Lemo-Opuscar style: run each demo's own build.sh, one at a time, with the picture capped at 10 s.

  python3 bench/run.py [slug ...]        LIB=~/lemo-opuscar  OUT=/tmp/lemo-bench-out

Needs patches/01 (LEMO_MAX_DUR) and patches/02 (LEMO_ASR_SOFT) applied. A style whose log already ends with
BENCH_EXIT is skipped, so a stopped run resumes; delete a log to rerun that style. Then: python3 bench/results_csv.py
"""
import os, signal, subprocess, sys, time
LIB = os.path.expanduser(os.environ.get('LIB', '~/lemo-opuscar')); OUT = os.environ.get('OUT', '/tmp/lemo-bench-out')
os.makedirs(OUT, exist_ok=True)
skip = {'README.md', '_template', 'my-style'}
slugs = sorted(s for s in os.listdir(f'{LIB}/styles') if s not in skip and os.path.isdir(f'{LIB}/styles/{s}'))
if len(sys.argv) > 1: slugs = [s for s in slugs if s in sys.argv[1:]]
env = dict(os.environ, LEMO_MAX_DUR='10', WORKERS='2', LEMO_ASR_SOFT='1')
for i, s in enumerate(slugs):
    log = f'{OUT}/{s}.log'
    if os.path.exists(log) and 'BENCH_EXIT' in open(log, errors='replace').read(): continue
    subprocess.run(['sh', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mkdirs.sh'), LIB])   # folders some demos forget to create
    t0 = time.time()
    with open(log, 'w') as f:
        # no arguments: in ~15 demos the first argument means a voice language, a content file or a cut range
        p = subprocess.Popen(['sh', f'styles/{s}/demo/build.sh'], cwd=LIB, env=env,
                             stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try: rc = p.wait(timeout=900)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL); p.wait(); rc = 'TIMEOUT'
        try: os.killpg(p.pid, signal.SIGKILL)   # leftover Chrome / ffmpeg
        except OSError: pass
        f.write(f'\nBENCH_EXIT {rc} wall {time.time()-t0:.0f}s\n')
    subprocess.run(['git', 'clean', '-fdXq', f'styles/{s}'], cwd=LIB)   # build output adds ~250 MB per style
    print(f'[{i+1}/{len(slugs)}] {s} {rc} {time.time()-t0:.0f}s', flush=True)
    time.sleep(20)   # spacing for Google Fonts / Wikimedia rate limits
