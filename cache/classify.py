"""Which gitignored files in a Lemo checkout are downloaded inputs (worth caching) vs build outputs.
Inputs: fonts anywhere; raw/, sources/, assets/, data/, foley/, vendor/, lib/; music/audio files named src/source/orig.
Outputs: out/, parts/, frames/, stills/, voices (TTS), music renders, mix.wav, .venv, node_modules, __pycache__, .models, extracted frames (assets/fr).
usage: python3 classify.py <lemo-dir> [slug…]   -> prints  <class>\t<size>\t<path>  for every ignored file"""
import os, re, subprocess, sys
FONT = re.compile(r'\.(ttf|otf|woff2?|ttc)$', re.I)
SKIP = {'.venv', 'node_modules', '__pycache__', '.models', 'out', 'parts', 'frames', 'stills', 'fr'}
def cls(p):
    parts = p.split('/')
    if len(parts) < 4 or parts[0] != 'styles' or parts[2] != 'demo' or SKIP & set(parts): return 'out'
    top = parts[3]
    if FONT.search(p): return 'in'
    if top in ('raw', 'sources', 'assets', 'data', 'foley', 'vendor', 'lib') or '/raw/' in p or '/sources/' in p: return 'in'
    if top in ('music', 'audio') and re.search(r'src|source|orig|download', p, re.I): return 'in'
    if top == 'kit' and 'objects' in parts: return 'in'      # downloaded 3D objects
    return 'out'
def ignored(lemo, slugs):
    args = ['git', '-C', lemo, 'ls-files', '--others', '--ignored', '--exclude-standard', '--'] + [f'styles/{s}' for s in slugs or ['']]
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.split('\n')
if __name__ == '__main__':
    lemo, slugs = sys.argv[1], sys.argv[2:]
    for p in filter(None, ignored(lemo, slugs)):
        print(f'{cls(p)}\t{os.path.getsize(os.path.join(lemo, p))}\t{p}')
