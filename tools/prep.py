# One-step preparation for writing a lesson (besminut-teacher skill).
# Prints, in one go, everything the writer needs, so it doesn't spend separate steps on it:
#   courses list, the chosen course's glossary, earlier lessons (titles, part titles, key points),
#   the plan / syllabus entry and lecture text for lesson N, the generator template,
#   and the full text of the uploaded material (pdf/docx/pptx/txt/md).
#
# usage (from repo root):
#   python tools/prep.py                          # just list courses
#   python tools/prep.py <course> [N|next] [material files...] [--no-pull]
#   <course> = course id or part of its name («scada», «SCADA», «микропроцессор»)
import json, os, re, subprocess, sys, glob, zipfile, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, 'courses')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
flags = {a for a in sys.argv[1:] if a.startswith('--')}
out = []
def say(*a): out.append(' '.join(str(x) for x in a))
def sec(t): say(f'\n===== {t} =====')
def read(p): return open(p, encoding='utf-8').read()
def plain(h):
    h = re.sub(r'<svg.*?</svg>', ' ', h, flags=re.S)
    h = re.sub(r'</?(p|li|h2|h3|tr|div|aside|br)[^>]*>', '\n', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))

if '--no-pull' not in flags:
    r = subprocess.run(['git', '-C', ROOT, 'pull', '--rebase', '--autostash', '-q'], capture_output=True, text=True)
    say('git pull:', 'ok' if r.returncode == 0 else 'FAILED ' + (r.stderr or r.stdout).strip()[:300])

# ---------- courses ----------
def packs_of(cid): return sorted(f for f in glob.glob(f'{C}/{cid}/[0-9][0-9]-*.json'))
courses = {}
for d in sorted(os.listdir(C)):
    ps = packs_of(d) if os.path.isdir(f'{C}/{d}') else []
    if not ps: continue
    try: name = json.load(open(ps[-1], encoding='utf-8'))['course']['name']
    except Exception: name = '?'
    courses[d] = (name, ps)
sec('COURSES (id | name | lessons)')
for d, (n, ps) in courses.items():
    say(f'{d} | {n} | {len(ps)}: ' + ', '.join(os.path.basename(p)[:2] for p in ps))

cid = None
if args:
    q = args[0].lower()
    hits = [d for d, (n, _) in courses.items() if q == d or q in d or q in n.lower()]
    if len(hits) == 1: cid = hits[0]
    elif os.path.isdir(f'{C}/{args[0]}'): cid = args[0]
    else: say(f'\nCOURSE «{args[0]}»: ' + (f'ambiguous: {hits}' if hits else 'no match -> new course (create courses/<id>/)'))
rest = args[1:]
N = None
if rest and (rest[0].isdigit() or rest[0] == 'next'):
    N = rest.pop(0)
materials = rest

if cid:
    name, ps = courses.get(cid, ('?', []))
    have = sorted(int(os.path.basename(p)[:2]) for p in ps)
    if N in (None, 'next'):
        N = next(i for i in range(1, 100) if i not in have)
    N = int(N)
    sec(f'COURSE {cid} «{name}» -> lesson {N:02d}' + (' (UPDATE: exists)' if N in have else ' (new)'))
    say(f'pack file: courses/{cid}/{N:02d}-<slug>.json   lecture id: {cid}-{N:02d}-<slug>   generator: tools/make-{cid}-{N:02d}.py')

    # glossary
    g = f'{C}/{cid}/glossary.json'
    if os.path.exists(g):
        gl = json.load(open(g, encoding='utf-8'))
        sec(f'GLOSSARY ({len(gl)}) kk | ru | en | abbr — use exactly these terms')
        for x in gl: say(' | '.join(x.get(k, '') for k in ('kk', 'ru', 'en', 'abbr')))

    # earlier lessons: title, part titles, key points of the last part
    sec('EARLIER LESSONS (title / part titles / key points)')
    for p in ps:
        try: L = json.load(open(p, encoding='utf-8'))['lectures'][0]
        except Exception as e: say(os.path.basename(p), 'BAD JSON', e); continue
        say(f"\n{L.get('title')}  [{L.get('id')}]")
        for i, part in enumerate(L['parts'], 1):
            m = re.search(r'<h2>(.*?)</h2>', part, re.S)
            say(f'  {i}. ' + (re.sub('<[^>]+>', '', m.group(1)) if m else '?'))
        last = L['parts'][-1]
        lis = re.findall(r'<li>(.*?)</li>', last, re.S)
        if lis: say('  key points: ' + ' / '.join(re.sub('<[^>]+>', '', x).strip() for x in lis[:7]))

    # plan / syllabus / lecture text for lesson N
    for fn in ('plan.md', 'syllabus.md', 'source-lectures.md'):
        f = f'{C}/{cid}/{fn}'
        if not os.path.exists(f): continue
        lines = read(f).splitlines()
        heads = [(i, l) for i, l in enumerate(lines) if l.startswith('#')]
        sec(f'{fn}: {len(lines)} lines; sections: ' + '; '.join(f'L{i+1} {l.strip("# ")[:50]}' for i, l in heads[:12]))
        # table row of lesson N
        for l in lines:
            if re.match(rf'\|\s*{N}\s*\|', l): say('row:', l.strip())
        # lesson section in plan.md: "## N." / "### N-сабақ" / "N. ..."
        if fn == 'plan.md':
            for i, l in enumerate(lines):
                if re.match(rf'^#+\s*{N}[\.\-\s)]', l) or re.match(rf'^#+.*\b{N}-сабақ', l):
                    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith('#') and lines[k].count('#') <= l.count('#')), len(lines))
                    say('\n'.join(lines[i:j]))
                    break
        # lecture text: from "N-ДӘРІС" to the next "M-ДӘРІС"
        st = next((i for i, l in enumerate(lines) if re.match(rf'^\s*{N}-ДӘРІС', l)), None)
        if st is not None:
            en = next((i for i in range(st + 1, len(lines)) if re.match(r'^\s*\d+-ДӘРІС', lines[i])), len(lines))
            say(f'--- lecture {N} text (L{st+1}-L{en}) ---')
            say('\n'.join(l.rstrip() for l in lines[st:en] if l.strip()))
    notes = sorted(glob.glob(f'{C}/{cid}/notes-*.md'))
    if notes: say('\nresearch notes (read only if relevant): ' + ', '.join(os.path.relpath(n, ROOT) for n in notes))

    # generator template: header helpers of the newest generator of this course (or any)
    gens = sorted(glob.glob(f'{ROOT}/tools/make-{cid}-*.py')) or sorted(glob.glob(f'{ROOT}/tools/make-*.py'), key=os.path.getmtime)
    if gens:
        t = read(gens[-1]); cut = t.find('# ===')
        sec(f'GENERATOR TEMPLATE (head of {os.path.relpath(gens[-1], ROOT)}; end the new one with: json.dump pack + glossary merge, then run tools/publish.py)')
        say(t[:cut if 0 < cut < 4000 else 2500].rstrip())

# ---------- materials ----------
def extract(p):
    ext = p.lower().rsplit('.', 1)[-1]
    if ext == 'pdf':
        r = subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True, encoding='utf-8', errors='replace') if shutil_which('pdftotext') else None
        if r and r.returncode == 0 and r.stdout.strip(): return r.stdout
        try:
            import pypdf
            return '\n'.join(f'--- page {i+1} ---\n' + (pg.extract_text() or '') for i, pg in enumerate(pypdf.PdfReader(p).pages))
        except ImportError:
            import fitz
            return '\n'.join(f'--- page {i+1} ---\n' + pg.get_text() for i, pg in enumerate(fitz.open(p)))
    if ext in ('docx', 'pptx'):
        z = zipfile.ZipFile(p)
        names = ['word/document.xml'] if ext == 'docx' else sorted((n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)), key=lambda n: int(re.findall(r'\d+', n)[-1]))
        res = []
        for n in names:
            x = z.read(n).decode('utf-8')
            x = re.sub(r'</w:p>|</a:p>', '\n', x)
            if ext == 'pptx': res.append('--- slide ' + re.findall(r'\d+', n)[-1] + ' ---')
            res.append(html.unescape(re.sub(r'<[^>]+>', '', x)))
        return '\n'.join(res)
    return open(p, encoding='utf-8', errors='replace').read()
def shutil_which(c):
    import shutil; return shutil.which(c)

for m in materials:
    if not os.path.exists(m): sec(f'MATERIAL {m}: NOT FOUND'); continue
    try: t = extract(m)
    except Exception as e: sec(f'MATERIAL {m}: extract failed: {e}'); continue
    t = re.sub(r'[ \t]+\n', '\n', t); t = re.sub(r'\n{3,}', '\n\n', t)
    words = len(t.split())
    sec(f'MATERIAL {os.path.basename(m)}: {words} words' + ('  (almost no text: scanned? look at page images)' if words < 50 else ''))
    say(t.strip())

sys.stdout.reconfigure(encoding='utf-8')
print('\n'.join(out))
