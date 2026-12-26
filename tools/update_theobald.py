"""Catalogue of G. Theobald's Geometric Dissections Database -> data/theobald.json.
Stores facts only (which shapes, how many pieces, dates) and a link to each entry. Drawings and text are not copied."""
import datetime, html, json, pathlib, re, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent; BASE = 'http://www.gavin-theobald.uk/HTML/'
def get(p):
    time.sleep(1); return subprocess.run(['curl', '-fsSL', '--max-time', '45', BASE+p], check=True, capture_output=True).stdout.decode('utf8', 'ignore')
clean = lambda x: ' '.join(html.unescape(re.sub(r'<[^>]+>', '', x)).split())
def grid(tb):
    """Cells by (row, column), honouring colspan and rowspan."""
    G = {}
    for r, row in enumerate(re.split(r'<tr[^>]*>', tb, flags=re.I)[1:]):
        c = 0
        for x in re.split(r'<(?=t[dh]\b)', row, flags=re.I)[1:]:
            tag, body = x.split('>', 1)
            while (r, c) in G: c += 1
            span = lambda k: int((re.search(k+r'\s*=\s*"?(\d+)', tag, re.I) or [0, 1])[1])
            sup = re.search(r'<sup>\s*(\d+)\s*</sup>', body, re.I); main = clean(re.sub(r'<sup>.*?</sup>', '', body, flags=re.S | re.I)); a = re.search(r'href\s*=\s*"?([^" >\t]+)', body, re.I)
            cell = dict(text=main, flip=int(sup[1]) if sup else None, link=a and a[1], r=r, c=c)
            for i in range(span('rowspan')):
                for j in range(span('colspan')): G[r+i, c+j] = cell
            c += span('colspan')
    return G
def entries(title, G, n):
    """(shapes, cell) for every linked count. The table layouts differ, so the labels are rebuilt from position."""
    R, C = max(r for r, _ in G)+1, max(c for _, c in G)+1; T = lambda r, c: G.get((r, c), {}).get('text', '')
    val = lambda r, c: (r, c) in G and G[r, c]['link'] and re.fullmatch(r'\d+', G[r, c]['text'])
    diag = not T(0, 1) or (0, 1) not in G or C <= 1
    out = []
    for r in range(R):
        for c in range(C):
            if not val(r, c) or (G[r, c]['r'], G[r, c]['c']) != (r, c): continue
            if 'Square to Polygons' in title: s = ['4', str((int(T(r, 0)[:-2]) if '+' in T(r, 0) else 0)+int(T(1, c)))]
            elif 'n×{q}' in title: s = [T(r, 0), T(1, c)+'×'+T(r, 1)]
            elif 'Three' in title: s = [['3', '4'][n], T(c, c), T(r, r)]
            elif 'Two Polygons to One' in title or 'Two Polygrams to One' in title: s = [T(0, c), '2×'+T(0, c)]
            elif 'Two Identical' in title: s = [T(r, 0), '2×'+T(0, c)]
            elif 'Two Different' in title: s = ['4', T(c, c)+'+'+T(r, r)]
            elif T(0, 0) == '' and (0, 1) in G: s = [T(r, 0), T(0, c)]
            else: s = [T(c, c), T(r, r)]
            out.append((s, G[r, c]))
    return out
def main():
    index = re.sub(r'<!--.*?-->', '', get('Index.html'), flags=re.S); hist = re.sub(r'<!--.*?-->', '', get('History.html'), flags=re.S)
    dates, recent = {}, []; when = None
    for li in re.split(r'<li>', hist, flags=re.I)[1:]:
        m = re.match(r'\s*(\d+)\w\w (\w+) (\d{4})', li)
        if m: when = '%s-%02d-%02d' % (m[3], 1+['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'].index(m[2][:3].lower()), int(m[1]))   # the source misspells some months
        for a in re.finditer(r'(Added|Improved|Corrected|Replaced|Modified)\s([^.<]*)<a href="?([^" >]+)"?>(.*?)</a>', li, re.I | re.S):
            if 'olour' in a[2] or not when: continue
            url = BASE+a[3]; dates.setdefault(url, [when, a[1].lower()]); recent.append([when, a[1], clean(a[2]), clean(a[4]), url])
    groups = []
    for part in re.split(r'<h3[^>]*>', index, flags=re.I)[1:]:
        h, body = re.split(r'</h3>', part, maxsplit=1, flags=re.I); h = clean(h); L = []
        for n, tb in enumerate(re.findall(r'<table.*?</table>', body, re.S | re.I)):
            for s, c in entries(h, grid(tb), n):
                url = BASE+c['link']; L.append(dict(s=s, k=int(c['text']), url=url, **(dict(flip=c['flip']) if c['flip'] else {}), **(dict(date=dates[url]) if url in dates else {})))
        if L: groups.append(dict(title=h, items=L))
    home = clean(get('Home.html')); n = re.search(r'listing of (\d+)', home); u = re.search(r'Last update:\s*(\d+)\w\w (\w+) (\d{4})', home)
    return dict(stated=int(n[1]) if n else None, updated=' '.join(u.groups()) if u else None, groups=groups, recent=recent), index
if __name__ == '__main__':
    new, index = main(); f = ROOT/'data/theobald.json'; n = sum(len(g['items']) for g in new['groups'])
    assert len(new['groups']) >= 14 and n > 500 and all(all(i['s']) for g in new['groups'] for i in g['items']), 'could not parse the index'
    old = json.loads(f.read_text()) if f.exists() else {}
    if {k: old.get(k) for k in new} != new: f.write_text(json.dumps(dict(fetched=datetime.date.today().isoformat(), **new), ensure_ascii=False, indent=0)+'\n')
    print(n, 'entries,', len(new['recent']), 'dated changes')
