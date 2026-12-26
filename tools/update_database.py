"""Fetch piece counts (not drawings) from Theobald's database and MathWorld into data/database.json."""
import datetime, html, json, pathlib, re, subprocess, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'http://www.gavin-theobald.uk/HTML/'
PAGES = {3: 'Triangle', 5: 'Pentagon', 6: 'Hexagon', 7: 'Heptagon', 8: 'Octagon', 9: 'Enneagon', 10: 'Decagon', 11: 'Hendecagon', 12: 'Dodecagon', 'rect': 'RectangleOpt'}
def get(u):
    time.sleep(1); return subprocess.run(['curl', '-fsSL', '--max-time', '45', u], check=True, capture_output=True).stdout.decode('utf8', 'ignore')
def rows(t, cls):
    for tb in re.findall(r'<table class="%s"[^>]*>.*?</table>' % cls, re.sub(r'<!--.*?-->', '', t, flags=re.S), re.S | re.I):
        R = []
        for r in re.split(r'<tr[^>]*>', tb, flags=re.I)[1:]:
            R.append([(' '.join(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<sup>(.*?)</sup>', r'^\1', x.split('>', 1)[1], flags=re.I | re.S))).split()),
                       (re.search(r'href="?([^" >]+)', x, re.I) or [0, ''])[1]) for x in re.split(r'<(?=t[dh]\b)', r, flags=re.I)[1:]])
        yield R
def count(s):           # "9^ 8": 9 pieces without turning over, 8 if pieces may be turned over
    v = [int(x) for x in re.findall(r'\d+', s)]
    return None if not v else dict(noflip=v[0], flip=v[1] if len(v) > 1 else v[0])
D = {}
def put(a, b, c, url):
    if c is None or a == b: return
    k = '%s-%s' % ((min(a, b), max(a, b)) if b != 'rect' else (a, b))
    if k in D and (D[k]['noflip'], D[k]['flip']) != (c['noflip'], c['flip']): raise SystemExit('database pages disagree on %s: %s %s' % (k, D[k], c))
    D.setdefault(k, dict(c, url=url))
for p, name in PAGES.items():
    head, vals = next(t for t in rows(get(BASE+name+'.html'), 'table') if t[0][0][0] == '3')[:2]
    for (h, _), (v, link) in zip(head, vals):
        if h.isdigit(): put(int(h), p, count(v), BASE+name+'.html'+(link if link.startswith('#') else ''))
index = get(BASE+'Index.html')
T = next(t for t in rows(index, 'table') if t[0][0][0] == '' and t[0][1][0] == '3')       # {p}-{q}, p = 3..8, q = 3..20
for r in T[1:]:
    for (h, _), (v, link) in zip(T[0][1:], r[1:]): put(int(r[0][0]), int(h), count(v), BASE+(link or 'Index.html'))
M = {}
mw = get('https://mathworld.wolfram.com/RegularPolygonDissection.html'); mw = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>', r'\1', mw)
grid = [[' '.join(html.unescape(re.sub(r'<[^>]+>', '', c)).split()) for c in re.findall(r'<t[dh].*?</t[dh]>', r, re.S)] for r in re.findall(r'<tr.*?</tr>', mw[mw.find('There is some debate'):], re.S)]
for r in grid[1:]:
    for h, v in zip(grid[0], r[1:]):
        a, b = re.fullmatch(r'\{(\d+)\}', r[0]), re.fullmatch(r'\{(\d+)\}', h)
        if a and b: x = [int(i) for i in v.split('/')]; M['%d-%d' % tuple(sorted((int(a[1]), int(b[1]))))] = dict(flip=x[0], noflip=x[-1])
assert len(D) > 80 and len(M) == 36, (len(D), len(M))
f = ROOT/'data/database.json'; old = json.loads(f.read_text()) if f.exists() else None
if old:
    for k in D:
        if {x: old['theobald'].get(k, {}).get(x) for x in ('flip', 'noflip')} != {x: D[k][x] for x in ('flip', 'noflip')}: print('CHANGED', k, old['theobald'].get(k), D[k])
if not old or (old['theobald'], old['mathworld']) != (D, M):
    f.write_text(json.dumps(dict(fetched=datetime.date.today().isoformat(), theobald=D, mathworld=M), indent=1)+'\n')
print(len(D), 'database counts,', len(M), 'MathWorld counts')
print('MathWorld differs from database:', {k: (M[k], {x: D[k][x] for x in ('flip', 'noflip')}) for k in M if any(M[k][x] != D[k][x] for x in ('flip', 'noflip'))})
