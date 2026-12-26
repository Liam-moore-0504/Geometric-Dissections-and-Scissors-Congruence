"""Fetch the current OEIS entries into data/oeis.json. Exits 0; prints any changed terms."""
import html, json, re, time, subprocess, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
IDS = ['A362939', 'A110312', 'A110000', 'A362938']
f = ROOT/'data/oeis.json'
old = json.loads(f.read_text()) if f.exists() else {'sequences': {}}
new = {}
for a in IDS:
    # curl uses the system certificate store, which some Python installs lack
    t = subprocess.run(['curl', '-fsSL', '--max-time', '60', 'https://oeis.org/%s/internal' % a], check=True, capture_output=True, text=True).stdout
    t = html.unescape(re.sub(r'<[^>]*>', '', t))
    t = re.sub(r'^\s*%(\w) ', lambda m: '%%%s %s ' % (m[1], a), t, flags=re.M)
    line = lambda k: re.findall(r'^%%%s %s (.*)$' % (k, a), t, re.M)
    terms = [int(x) for s in 'STU' for l in line(s) for x in l.split(',') if x.strip()]
    if not terms: raise SystemExit('could not parse '+a)
    rev = re.search(r'^%I \S+ (#\d+) (.*)$', t, re.M)
    new[a] = dict(name=line('N')[0], offset=int(line('O')[0].split(',')[0]), terms=terms, revision=rev[1], modified=rev[2])
    o = old['sequences'].get(a)
    if o and o['terms'] != terms: print('CHANGED', a, o['terms'], '->', terms)
    elif o and o['revision'] != rev[1]: print('edited (terms unchanged)', a, o['revision'], '->', rev[1])
    time.sleep(10)     # the crawl delay asked for in oeis.org/robots.txt
if new != old['sequences']:
    f.write_text(json.dumps(dict(fetched=datetime.date.today().isoformat(), sequences=new), indent=1)+'\n')
print('ok', {a: s['terms'] for a, s in new.items()})
