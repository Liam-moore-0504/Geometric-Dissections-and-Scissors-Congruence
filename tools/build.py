"""Refine and certify every dissection, prove it exactly where possible, and join it to the cited bounds.
Writes data/dissections.json, site/data.js and site/certificates/*.json. Any failed check aborts the build."""
import json, math, os, pathlib, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from mpmath import mp, mpf, mpc
from refine import refine, certify, polyarea, cross, outline, corners, TOL
from exact import Field, verify
import sources as src
ROOT = pathlib.Path(__file__).resolve().parent.parent
seeds = json.loads((ROOT/'data/seeds.json').read_text())
r3 = math.sqrt(3); h = r3/4
# coordinates stated in the proof of Theorem 1.1 of the cited manuscript
seeds['3-rect-n'] = dict(source='coordinates stated in the text', pieces=[dict(src=a, dst=b, flip=0) for a, b in [
    ([(-.5, 0), (.5, 0), (.25, h), (-.25, h)],)*2, ([(0, 2*h), (-.25, h), (0, h)], [(-.5, 0), (-.25, h), (-.5, h)]), ([(0, 2*h), (0, h), (.25, h)], [(.5, 0), (.5, h), (.25, h)])]])
ENV = dict(sin=mp.sin, cos=mp.cos, tan=mp.tan, cot=mp.cot, sqrt=lambda x: mp.sqrt(mpf(x)), mpf=mpf)

def angle(N, P, i):
    a, b, c = N[P[i-1]], N[P[i]], N[P[(i+1) % len(P)]]
    return mp.arg((a-b)/(c-b)) % (2*mp.pi)*180/mp.pi

def on_edges(N, pieces):
    """(a, b, c): node c lies strictly between a and b on an edge of a piece."""
    out = []
    for P in pieces:
        for i in range(len(P)):
            a, b = P[i-1], P[i]; d = N[b]-N[a]
            for c in range(len(N)):
                t = ((N[c]-N[a])*d.conjugate()).real/abs(d)**2
                if 1e-6 < t < 1-1e-6 and abs(cross(d, N[c]-N[a])) < TOL: out.append((a, b, c))
    return out

def meeting(N, pieces, cyc, corn, split):
    """Interior points in >= 3 pieces and boundary points in >= 2 pieces."""
    out = []; bd = set(cyc); lies = {}
    for k, P in enumerate(pieces):
        for a, b, c in split:
            if any((P[i-1], P[i]) == (a, b) for i in range(len(P))): lies[k, c] = 1
    for x in range(len(N)):
        at = [(k, angle(N, P, P.index(x)) if x in P else mpf(180)) for k, P in enumerate(pieces) if x in P or (k, x) in lies]
        s = len(at); b = x in bd
        if s < (2 if b else 3): continue
        full = 360 if not b else (angle(N, corn, corn.index(x)) if x in corn else 180)
        assert abs(sum(a for _, a in at)-full) < 1e-90, 'angles do not add up'
        out.append(dict(node=x, where='interior' if not b else 'vertex' if x in corn else 'side', weight=s-1 if b else s-2, angles=at, full=full))
    return out

def record(angles):
    c = Counter()
    for a in angles:
        if abs(a-180) > 1e-20: c[mp.nstr(a if a < 180 else 360-a, 20)] += 1 if a < 180 else -1
    return c
num = lambda v: round(float(v), 10)
def deg(a):
    a = float(a); return ('%d' % round(a)) if abs(a-round(a)) < 1e-9 else '%.2f' % a

def segments(N, pieces, outl):
    """Maximal straight interior cut segments, as node lists."""
    from refine import split_edges
    rim = {frozenset(e) for e in zip(outl, outl[1:]+outl[:1])}
    E = {frozenset(e) for e in split_edges(N, pieces, TOL)}-rim; out = []
    while E:
        seq = list(E.pop()); 
        for _ in range(2):
            grow = True
            while grow:
                grow = False
                for e in E:
                    if seq[-1] in e:
                        w = next(iter(e-{seq[-1]})); u, v = N[seq[-1]]-N[seq[-2]], N[w]-N[seq[-1]]
                        if abs(cross(u, v)) < TOL and (u*v.conjugate()).real > 0: seq.append(w); E.remove(e); grow = True; break
            seq.reverse()
        out.append(seq)
    return out

def build(id):
    meta = src.D[id]; rev = meta.get('reverse'); base = rev or id; bm = src.D[base]; bn = int(base.split('-')[0]); n = int(id.split('-')[0])
    kind = {4: 'square'}.get(bm['t'], bm['t']); seed = seeds[src.SEED.get(base, base)]
    length = eval(bm['length'], dict(ENV)) if bm.get('length') else None
    G = refine(bn, seed, kind, length); certify(G, kind)
    S, T, ps, pt, flips = G['S'], G['T'], G['ps'], G['pt'], G['flips']; f = mpf(1)
    if rev:
        assert not any(flips); S, T, ps, pt = T, S, pt, ps; cs = corners(S, outline(S, ps), TOL); f = 1/abs(S[cs[1]]-S[cs[0]])
        S, T, kind = [z*f for z in S], [z*f for z in T], 'tri'
    bs, bt = outline(S, ps), outline(T, pt); cs, ct = corners(S, bs, TOL), corners(T, bt, TOL); k = len(ps)
    i0 = min(range(n), key=lambda i: (round(float(S[cs[i]].imag), 6), float(S[cs[i]].real))); cs = cs[i0:]+cs[:i0]
    side = [abs(T[ct[(i+1) % len(ct)]]-T[ct[i]]) for i in range(len(ct))]; area = mpf(n)/(4*mp.tan(mp.pi/n))
    if meta['dims']:
        want = [mpf(eval(e, dict(ENV, t=mp.pi/n))) for e in meta['dims'][:2]]
        assert all(abs(a-b) < 1e-14 for a, b in zip(sorted(want), sorted(side[:2]))), (id, want, side)
    W = []
    for p, q, fl in zip(ps, pt, flips):
        q = q[::-1] if fl else q; a = [S[i].conjugate() if fl else S[i] for i in p]; w = (T[q[1]]-T[q[0]])/(a[1]-a[0]); t = T[q[0]]-w*a[0]
        assert all(abs(w*x+t-T[j]) < TOL for x, j in zip(a, q)); W.append((w, t))
    # exact recognition and exact proof
    exact = None; defs = []
    if G['free'] == 0:
        rad = []; A = bn/(4*mp.tan(mp.pi/bn))
        if bm['t'] == 4 and Field(bn).find(mp.sqrt(A)) is None: rad.append(('s', A)); defs.append({3: 's = √(√3/4)', 8: 's = √(2 cot π/8)'}[bn])
        if base == '3-4': rad.append(('u', mp.sqrt(3)/4-mpf(3)/16)); defs.append('u = √(√3/4 − 3/16)')
        F = Field(bn, rad); xy = lambda z: (F.find(z.real), F.find(z.imag))
        eS, eT = [xy(z) for z in S], [xy(z) for z in T]; eW = [xy(w)+xy(t) for w, t in W]
        assert not any(None in e for e in eS+eT+eW), (id, 'coordinate not recognised')
        ids = verify(F, n, eS, eT, ps, pt, flips, eW, None, kind, cs, ct, bs, bt, on_edges(S, ps), on_edges(T, pt))
        if kind == 'tri':
            dd = [F.add(F.mul(a, a), F.mul(b, b)) for a, b in ((F.sub(eT[ct[i]][0], eT[ct[i-1]][0]), F.sub(eT[ct[i]][1], eT[ct[i-1]][1])) for i in range(3))]
            assert len(ct) == 3 and F.zero(F.sub(dd[0], dd[1])) and F.zero(F.sub(dd[1], dd[2]))
        exact = dict(identities=ids, S=[[F.text(a) for a in e] for e in eS], T=[[F.text(a) for a in e] for e in eT], W=[[F.text(a) for a in e] for e in eW])
    # labels: P = polygon vertices, Q = other cut nodes, R = target nodes, corners first
    lab = {c: 'P%d' % (i+1) for i, c in enumerate(cs)}
    for i in sorted((i for i in range(len(S)) if i not in lab), key=lambda i: (-round(float(S[i].imag), 6), float(S[i].real))): lab[i] = 'Q%d' % (len(lab)-n+1)
    tl = {}
    for i in ct+sorted((i for i in range(len(T)) if i not in ct), key=lambda i: (-round(float(T[i].imag), 6), float(T[i].real))): tl[i] = 'R%d' % (len(tl)+1)
    sS, sT = on_edges(S, ps), on_edges(T, pt); ms, mt = meeting(S, ps, bs, cs, sS), meeting(T, pt, bt, ct, sT)
    def balance(N, corn, meet):
        c = Counter(); met = {m['node'] for m in meet}
        for m in meet: c.update(record([a for _, a in m['angles']]))
        for i, x in enumerate(corn):
            if x not in met: c.update(record([angle(N, corn, i)]))
        return sorted(((deg(a), v) for a, v in c.items() if v), key=lambda z: -float(z[0]))
    B = balance(S, cs, ms); assert B == balance(T, ct, mt), (id, 'angle balance differs')
    assert sum(m['weight'] for m in ms) == sum(m['weight'] for m in mt) == 2*(k-1), (id, 'weights')
    P = []
    for i in range(k):
        q = pt[i][::-1] if flips[i] else pt[i]; w, t = W[i]; o = dict(flip=flips[i], turn=num(mp.arg(w)*180/mp.pi), area=num(polyarea([S[j] for j in ps[i]])),
            src=[[num(S[j].real), num(S[j].imag)] for j in ps[i]], dst=[[num(T[j].real), num(T[j].imag)] for j in q],
            names=[lab[j] for j in ps[i]], tnames=[tl[j] for j in q], angles=[deg(angle(S, ps[i], j)) for j in range(len(ps[i]))], shift=[num(t.real), num(t.imag)])
        if exact: o['map'] = exact['W'][i]
        if not flips[i] and abs(w-1) > 1e-9: c = t/(1-w); o['centre'] = [num(c.real), num(c.imag)]
        P.append(o)
    cuts = []
    for sg in segments(S, ps, bs):
        a, b = S[sg[0]], S[sg[-1]]
        if (a.imag, -a.real) < (b.imag, -b.real): sg = sg[::-1]; a, b = b, a
        nv = (b-a)*1j/abs(b-a); c = nv.real*a.real+nv.imag*a.imag
        if c < 0 or (abs(c) < 1e-20 and nv.real < 0): nv, c = -nv, -c
        cuts.append(dict(nodes=[lab[i] for i in sg], a=num(nv.real), b=num(nv.imag), c=num(c), length=num(abs(b-a))))
    cuts.sort(key=lambda c: -c['length'])
    node = lambda N, L, e, order: [dict(name=L[i], x=num(N[i].real), y=num(N[i].imag), **(dict(ex=e[i][0], ey=e[i][1]) if e else {})) for i in order]
    so = sorted(lab, key=lambda i: (lab[i][0], int(lab[i][1:]))); to = sorted(tl, key=lambda i: int(tl[i][1:]))
    pts = lambda N, M, L: [dict(name=L[m['node']], x=num(N[m['node']].real), y=num(N[m['node']].imag), where=m['where'], weight=m['weight'], full=deg(m['full']), angles=[[j, deg(a)] for j, a in m['angles']]) for m in M]
    out = {a: meta.get(a) for a in ('t', 'title', 'credit', 'cite', 'note')}
    out.update(id=id, n=n, k=k, flips=sum(flips), dims=meta['dims'][2] if meta['dims'] else None, area=num(area), pieces=P, cuts=cuts, defs=defs, identities=exact['identities'] if exact else None,
        digits=int(-mp.log10(G['resid']+mpf(10)**-120)), nodes=node(S, lab, exact and exact['S'], so), tnodes=node(T, tl, exact and exact['T'], to),
        source=[[num(S[i].real), num(S[i].imag)] for i in cs], target=[[num(T[i].real), num(T[i].imag)] for i in ct], meetSource=pts(S, ms, lab), meetTarget=pts(T, mt, tl), balance=B)
    big = lambda N, L: {L[i]: [mp.nstr(N[i].real, 100), mp.nstr(N[i].imag, 100)] for i in L}
    cert = dict(id=id, cite=[list(c) for c in meta['cite']], figure_file=seed['source'], definitions=defs, polygon=big(S, lab), target=big(T, tl), exact=exact and dict(polygon={lab[i]: exact['S'][i] for i in lab}, target={tl[i]: exact['T'][i] for i in tl}),
        pieces=[dict(polygon=p['names'], target=p['tnames'], turned_over=bool(p['flip']), map=p.get('map')) for p in P])
    return out, cert

def bounds(diss):
    oeis = json.loads((ROOT/'data/oeis.json').read_text()); db = json.loads((ROOT/'data/database.json').read_text()); cells = {}
    pairs = [(n, m) for n in range(3, 21) for m in range(3, n)]+[(n, 'rect') for n in range(3, 21)]+[(n, 'mono') for n in range(3, 21)]
    for n, t in pairs:
        up = []; key = '%s-%s' % (n, t); lohi = key if isinstance(t, str) else '%d-%d' % (t, n)
        for s in ([t] if isinstance(t, str) else {3, 4} & {n, t}):
            q = oeis['sequences'][src.SEQ[s]]; m = n if isinstance(s, str) else (n+t-s)
            if 0 <= m-q['offset'] < len(q['terms']): up.append(dict(value=q['terms'][m-q['offset']], rule='polygon', ref='OEIS', seq=src.SEQ[s], at='term n = %d, revision %s' % (m, q['revision']), url='https://oeis.org/'+src.SEQ[s]))
        g = db['theobald'].get(lohi)
        if g:
            up.append(dict(value=g['noflip'], rule='noflip', ref='GDD', at='entry {%s}' % lohi.replace('-', '}–{').replace('rect', 'R×'), url=g['url']))
            if g['flip'] < g['noflip']: up.append(dict(value=g['flip'], rule='polygon', ref='GDD', at='entry {%s}, with pieces turned over' % lohi.replace('-', '}–{').replace('rect', 'R×'), url=g['url']))
        w = db['mathworld'].get(lohi)
        if w:
            up.append(dict(value=w['noflip'], rule='noflip', ref='MW', at='table, {%d} and {%d}' % (t, n), url=src.REFS['MW'][1]))
            if w['flip'] < w['noflip']: up.append(dict(value=w['flip'], rule='polygon', ref='MW', at='table, {%d} and {%d}, flipped' % (t, n), url=src.REFS['MW'][1]))
        own = [d for d in diss.values() if {d['n'], d['t']} == {n, t}]
        for d in own: up.append(dict(value=d['k'], rule='polygon' if d['flips'] else 'noflip', ref=d['cite'][0][0], at=d['cite'][0][1], url=src.REFS[d['cite'][0][0]][1], id=d['id']))
        none = lambda r: not any(r != 'noflip' or u['rule'] == 'noflip' for u in up)
        if t in ('rect', 'mono') and n != 4 and (none('polygon') or none('noflip')):     # consequences, used only where nothing direct is recorded
            if t == 'mono' and n % 2 == 0 and none('polygon'):
                up.append(dict(value=n//4, rule='polygon', ref='ST', at='Section 1, before the remark on lower bounds', url=src.ST, note='General bound: a regular 2t-gon needs at most ⌊t/2⌋ pieces to form a monotile.'))
            sq = db['theobald']['%d-%d' % (min(n, 4), max(n, 4))]
            for r in ('noflip', 'polygon'):
                if none(r): up.append(dict(value=sq['noflip' if r == 'noflip' else 'flip'], rule=r, ref='GDD', at='entry {4}–{%d}' % n, url=sq['url'], note='This is the dissection into a square. A square is a rectangle%s.' % (', and it tiles the plane' if t == 'mono' else '')))
        L = src.lower(n, t)
        if L[0]['value'] == 1: up = up or [dict(value=1, rule='noflip', ref=None, at='no cut needed', url=None)]; [u.update(rule='noflip') for u in up if u['value'] == 1]
        c = dict(n=n, t=t, upper=up, lower=L, up={}, low={}, lowSafe={}, dissections=[d['id'] for d in own])
        for r in src.STRENGTH:
            i = src.STRENGTH.index(r); us = [u['value'] for u in up if r != 'noflip' or u['rule'] == 'noflip']; c['up'][r] = min(us) if us else None
            ok = [l for l in L if src.STRENGTH.index(l['rule']) <= i]; c['low'][r] = max(l['value'] for l in ok); c['lowSafe'][r] = max(l['value'] for l in ok if l['status'] != 'manuscript')
            assert c['up'][r] is None or c['low'][r] <= c['up'][r], ('bounds cross', key, r, c)
        if own: assert min(d['k'] for d in own) == c['up']['polygon'], ('animation is not the record', key)
        c['direct'] = any('note' not in u for u in up); cells[key] = c
    return cells, oeis, db

def theobald():
    """Regroup the catalogue. Theobald's index lists some pairs in several tables; each is kept once."""
    d = json.loads((ROOT/'data/theobald.json').read_text())
    kind = lambda t: 'locked' if 'Locked' in t else 'hole' if 'Hole' in t else 'three' if 'Three' in t else 'mixed' if 'Two Different' in t else 'copies' if any(w in t for w in ('Multiple', 'Identical', 'to One')) else 'pair'
    out = {k: {} for k in ('pair', 'copies', 'mixed', 'three', 'locked', 'hole')}
    for g in d['groups']:
        k = kind(g['title'])
        for i in g['items']:
            key = tuple(sorted(i['s'])); old = out[k].get(key)
            best = dict(i if not old or ('flip' in i and 'flip' not in old) else old)
            date = max((x['date'] for x in (i, old) if x and 'date' in x), default=None)
            if date: best['date'] = date
            out[k][key] = best
    for p, c in json.loads((ROOT/'data/database.json').read_text())['theobald'].items():     # pairs listed only on his shape pages
        s = [x.replace('rect', 'R×') for x in p.split('-')]; key = tuple(sorted(s))
        if key not in out['pair'] and c['noflip'] > 1: out['pair'][key] = dict(s=s, k=c['noflip'], url=c['url'], **(dict(flip=c['flip']) if c['flip'] < c['noflip'] else {}))
    return dict(fetched=d['fetched'], stated=d['stated'], updated=d['updated'], groups={k: list(v.values()) for k, v in out.items()}, recent=d['recent'])

if __name__ == '__main__':
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as ex: res = dict(zip(src.D, ex.map(build, src.D)))
    diss = {i: r[0] for i, r in res.items()}
    for d in diss.values():
        print('%-10s %2d pieces  %s' % (d['id'], d['k'], 'exact proof, %d identities' % d['identities'] if d['identities'] else 'numerical, %d digits' % d['digits']))
    cells, oeis, db = bounds(diss)
    for o in src.OPEN: assert o['cites'] or o.get('seq'), 'uncited problem'
    data_out = dict(fetched=dict(oeis=oeis['fetched'], database=db['fetched']), rules=src.RULES, strength=src.STRENGTH, refs={k: dict(text=a, url=b, status=c) for k, (a, b, c) in src.REFS.items()}, cells=cells, dissections=diss, open=src.OPEN)
    (ROOT/'data/dissections.json').write_text(json.dumps(data_out, indent=1, ensure_ascii=False)+'\n'); (ROOT/'site/data.js').write_text('window.DISSECTIONS='+json.dumps(data_out, ensure_ascii=False, separators=(',', ':'))+';\n')
    C = ROOT/'site/certificates'; C.mkdir(exist_ok=True)
    for i, r in res.items(): (C/(i+'.json')).write_text(json.dumps(r[1], indent=1, ensure_ascii=False)+'\n')
    (ROOT/'site/theobald-data.js').write_text('window.THEOBALD='+json.dumps(theobald(), ensure_ascii=False, separators=(',', ':'))+';\n')
    print(len(diss), 'dissections;', len(cells), 'cells;', sum(bool(c['dissections']) for c in cells.values()), 'animated;', sum(c['up']['polygon'] == c['low']['polygon'] for c in cells.values()), 'exact (straight cuts)')
