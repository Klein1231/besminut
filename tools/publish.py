# One-step publish for lesson packs (besminut-teacher skill).
# Validates packs, rebuilds courses/index.json, commits and pushes (pull --rebase first;
# index.json is regenerated after the rebase, so concurrent sessions can't break it).
#
# usage (from repo root):
#   python tools/publish.py [pack.json ...] [-m "message"] [--dry-run] [--no-push]
#   no packs given -> every changed/new pack in courses/ (git status)
#   --dry-run : validate + rebuild index only, no git
# Errors (bad JSON/format, forbidden HTML, missing image) stop the publish.
# Warnings (no «Демек», no check, sentence > 25 words, «тоқ») are printed; they don't stop it.
import json, os, re, sys, glob, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
argv = sys.argv[1:]
msg = None
if '-m' in argv:
    i = argv.index('-m'); msg = argv[i + 1]; del argv[i:i + 2]
flags = {a for a in argv if a.startswith('--')}
files = [os.path.relpath(a, ROOT).replace(os.sep, '/') for a in argv if not a.startswith('--')]
DRY, NOPUSH = '--dry-run' in flags, '--no-push' in flags

def git(*a, check=True):
    r = subprocess.run(['git', *a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check and r.returncode: raise SystemExit(f'git {" ".join(a)} failed:\n{r.stdout}{r.stderr}')
    return r

def is_pack(p):
    try: return json.load(open(p, encoding='utf-8')).get('format') == 'besminut-pack'
    except Exception: return False

if not files:
    st = git('status', '--porcelain', '-uall', 'courses').stdout.splitlines()
    files = [l[3:].strip().strip('"') for l in st if l[3:].strip().endswith('.json') and not l[3:].strip().endswith(('index.json', 'glossary.json'))]

OK_TAGS = set('h2 h3 p b i ul ol li table tr th td pre code sub sup br figure figcaption img svg rect line polygon circle path text g aside div span a image'.split())
SVG_CLASSES = set('bx bxa soft ln lna dash hd hda t-s t-b mu ac'.split())
ID_RE = re.compile(r'^[a-z0-9-]+$')
errs, warns = [], []
def E(f, m): errs.append(f'{f}: {m}')
def W(f, m): warns.append(f'{f}: {m}')

def plain(h):
    h = re.sub(r'<svg.*?</svg>', ' ', h, flags=re.S)
    h = re.sub(r'<aside class="check".*?</aside>', ' ', h, flags=re.S)
    h = re.sub(r'</?(li|ul|ol|td|th|tr|table|p|h2|h3|aside|div|br|figcaption)[^>]*>', '. ', h)
    return re.sub(r'<[^>]+>', ' ', h)

for f in files:
    if not os.path.exists(f): continue  # deleted pack: index rebuild drops it
    try: o = json.load(open(f, encoding='utf-8'))
    except Exception as e: E(f, f'JSON: {e}'); continue
    if o.get('format') != 'besminut-pack': W(f, 'not a pack (no format=besminut-pack), not indexed'); continue
    c = o.get('course') or {}
    for k in ('id', 'name', 'lang', 'space'):
        if not c.get(k): E(f, f'course.{k} missing')
    if c.get('id') and not ID_RE.match(c['id']): E(f, f'course.id «{c["id"]}» must be lowercase latin/digits/hyphens')
    if c.get('space') not in ('courses', 'skills'): E(f, 'course.space must be courses|skills')
    if not f.startswith(f"courses/{c.get('id')}/"): W(f, f"file is not under courses/{c.get('id')}/")
    size = os.path.getsize(f)
    if size > 300 * 1024: W(f, f'{size // 1024} KB > 300 KB (move photos to images/)')
    Ls = o.get('lectures')
    if not isinstance(Ls, list) or not Ls: E(f, 'lectures missing'); continue
    for L in Ls:
        lid = L.get('id', '?')
        if not ID_RE.match(str(lid)): E(f, f'lecture id «{lid}» must be lowercase latin/digits/hyphens')
        for k in ('order', 'title', 'parts'):
            if k not in L: E(f, f'{lid}: {k} missing')
        if L.get('cards') not in ([], None) and not str(c.get('id','')).startswith('test-'): W(f, f'{lid}: cards should be [] (Klein makes his own)')
        parts = L.get('parts') or []
        if not isinstance(parts, list) or not all(isinstance(p, str) for p in parts): E(f, f'{lid}: parts must be a list of HTML strings'); continue
        for n, p in enumerate(parts, 1):
            at = f'{lid} part {n}'
            # errors = what the app strips or what breaks the lesson; the rest of the style rules are warnings
            if re.search(r'<(script|iframe|object|embed|link|style)\b|\son[a-z]+\s*=|javascript:', p, re.I): E(f, f'{at}: script/iframe/style/on*=/javascript: not allowed')
            for t in set(re.findall(r'<([a-zA-Z][a-zA-Z0-9]*)', p)):
                if t.lower() not in OK_TAGS | {'polyline', 'ellipse', 'tspan'}: W(f, f'{at}: tag <{t}> not in the allowed list')
            for svg in re.findall(r'<svg.*?</svg>', p, re.S):
                if re.search(r'\s(fill|stroke|color)\s*=\s*"(?!none")|<marker', svg): W(f, f'{at}: svg has a fixed colour/marker (breaks dark theme; use classes)')
                for cl in re.findall(r'class="([^"]*)"', svg):
                    bad = set(cl.split()) - SVG_CLASSES
                    if bad: W(f, f'{at}: svg class {sorted(bad)} not themed')
            for src in re.findall(r'<img[^>]*src="([^"]+)"', p):
                if not (src.startswith('data:image/') or os.path.exists(src)): E(f, f'{at}: image {src} not found')
            if p.count('<h2') != 1: W(f, f'{at}: {p.count("<h2")} <h2> (expected 1)')
            lesson = not str(lid).endswith('-plan')  # study maps (+жол) have no checks / «Демек»
            if lesson and 'class="check"' not in p and 1 < n < len(parts): W(f, f'{at}: no aside.check')
            if lesson and 'Демек' not in p and 1 < n < len(parts): W(f, f'{at}: no «Демек»')
            txt = plain(p)
            for s in re.split(r'(?<=[.!?])\s+', txt):
                if len(s.split()) > 25: W(f, f'{at}: sentence {len(s.split())} words: «{" ".join(s.split()[:10])}…»')
            if re.search(r'тоқ(?!т)', txt, re.I): W(f, f'{at}: «тоқ» -> «ток»')
    print(f'checked {f}: {len(Ls[0].get("parts") or [])} parts, {size // 1024} KB')

for g in glob.glob('courses/*/glossary.json'):
    try:
        gl = json.load(open(g, encoding='utf-8')); seen = {}
        for x in gl:
            a = (x.get('abbr') or '').strip()
            if a and a in seen and seen[a] != x.get('kk'): W(g, f'abbr {a} has two meanings: «{seen[a]}» / «{x.get("kk")}»')
            seen.setdefault(a, x.get('kk'))
    except Exception as e: E(g, f'JSON: {e}')

def build_index():
    packs = [{'path': p, 'v': hashlib.sha1(open(p, 'rb').read()).hexdigest()[:12]}
             for p in sorted(x.replace(os.sep, '/') for x in glob.glob('courses/*/*.json'))
             if not p.endswith(('index.json', 'glossary.json')) and is_pack(p)]
    with open('courses/index.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'packs': packs}, fh, indent=1)  # same bytes as the existing index (no trailing newline)
    return len(packs)

for w in warns: print('WARN ', w)
for e in errs: print('ERROR', e)
if errs: raise SystemExit(f'{len(errs)} error(s): nothing published')

if DRY:
    print(f'index.json: {build_index()} packs (dry run, no git)'); raise SystemExit
if not files and not git('status', '--porcelain').stdout.strip():
    print('nothing to publish'); raise SystemExit

# pull first (autostash keeps our files), then index on top of the latest repo, commit, push; retry on race
git('pull', '--rebase', '--autostash', '-q')
n = build_index()
git('add', '-A', 'courses', 'images', 'tools')
if git('diff', '--cached', '--quiet', check=False).returncode == 0:
    print(f'index.json: {n} packs; nothing changed'); raise SystemExit
if not msg:
    titles = []
    for f in files:
        try: titles.append(json.load(open(f, encoding='utf-8'))['lectures'][0]['title'])
        except Exception: pass
    msg = 'Add/update lesson: ' + '; '.join(titles) if titles else 'Update lessons'
git('commit', '-q', '-m', msg)
print(f'committed {git("rev-parse", "--short", "HEAD").stdout.strip()}: {msg.splitlines()[0]}  (index.json: {n} packs)')
if NOPUSH: print('not pushed (--no-push)'); raise SystemExit
for attempt in range(3):
    if git('push', '-q', check=False).returncode == 0:
        print('pushed: the phone syncs on next open'); break
    r = git('pull', '--rebase', '-q', check=False)
    if r.returncode:  # only index.json can conflict: regenerate it and continue
        build_index(); git('add', 'courses/index.json')
        if git('-c', 'core.editor=true', 'rebase', '--continue', check=False).returncode:
            git('rebase', '--abort', check=False); raise SystemExit('rebase conflict beyond index.json: resolve by hand')
    else:
        build_index(); git('add', 'courses/index.json')
        if git('diff', '--cached', '--quiet', check=False).returncode: git('commit', '-q', '-m', 'Rebuild courses/index.json')
else:
    raise SystemExit('push failed 3 times')
