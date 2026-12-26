"""Run: python3 -m unittest discover tests   (takes a few seconds)"""
import cmath, copy, json, math, pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/'tools'))
from fractions import Fraction
from mpmath import mp, mpf
from refine import refine, certify, outline, corners, TOL
from exact import Field, verify
from build import on_edges
import sources
DATA = json.loads((ROOT/'data/dissections.json').read_text()); SEEDS = json.loads((ROOT/'data/seeds.json').read_text())

class Certifier(unittest.TestCase):
    """The certifier must reject things that are not dissections."""
    @classmethod
    def setUpClass(c): c.G = refine(8, SEEDS['8-rect'], 'rect')
    def bad(self, change):
        G = copy.deepcopy(self.G); change(G)
        with self.assertRaises((AssertionError, ValueError, KeyError)): certify(G, 'rect')
    def test_accepts_original(self): certify(self.G, 'rect')
    def test_rejects_moved_target_corner(self): self.bad(lambda G: G['T'].__setitem__(0, G['T'][0]+mpf(10)**-20))
    def test_rejects_moved_source_corner(self): self.bad(lambda G: G['S'].__setitem__(0, G['S'][0]+mpf(10)**-20))
    def test_rejects_missing_piece(self): self.bad(lambda G: [G[k].pop() for k in ('ps', 'pt', 'flips', 'motions')])
    def test_rejects_duplicate_piece(self): self.bad(lambda G: [G[k].append(G[k][0]) for k in ('ps', 'pt', 'flips', 'motions')])
    def test_rejects_wrong_motion(self): self.bad(lambda G: G['motions'][1].__setitem__(0, G['motions'][1][0]+mpf(10)**-20))
    def test_rejects_rectangle_as_square(self):
        with self.assertRaises(AssertionError): certify(self.G, 'square')

class Data(unittest.TestCase):
    def test_displayed_motion_reaches_target(self):
        for d in DATA['dissections'].values():
            for p in d['pieces']:
                a, b = [complex(*v) for v in p['src']], [complex(*v) for v in p['dst']]
                if p['flip']: a = [z.conjugate() for z in a]
                ca, cb = sum(a)/len(a), sum(b)/len(b); w = cmath.exp(1j*math.radians(p['turn']))
                self.assertLess(max(abs(w*(x-ca)+cb-y) for x, y in zip(a, b)), 1e-8, d['id'])
    def test_random_points_covered_once(self):
        """Independent of the certifier: ray casting on a grid."""
        def inside(P, x, y):
            r = False
            for i in range(len(P)):
                (a, b), (c, e) = P[i-1], P[i]
                if (b > y) != (e > y) and x < (c-a)*(y-b)/(e-b)+a: r = not r
            return r
        for d in DATA['dissections'].values():
            for side, key in (('source', 'src'), ('target', 'dst')):
                X = [v[0] for v in d[side]]; Y = [v[1] for v in d[side]]; m = 37
                for i in range(m):
                    for j in range(m):
                        x = min(X)+(i+.5137)/m*(max(X)-min(X)); y = min(Y)+(j+.4871)/m*(max(Y)-min(Y))
                        self.assertEqual(sum(inside(p[key], x, y) for p in d['pieces']), int(inside(d[side], x, y)), (d['id'], side, x, y))
    def test_animation_is_the_cited_record(self):
        for c in DATA['cells'].values():
            if c['dissections']: self.assertEqual(min(DATA['dissections'][i]['k'] for i in c['dissections']), c['up']['polygon'], (c['n'], c['t']))
    def test_every_dissection_has_a_paper_and_a_located_figure(self):
        for i, d in DATA['dissections'].items():
            self.assertTrue(d['cite'] and d['credit'], i)
            for key, at in d['cite']:
                self.assertIn(DATA['refs'][key]['status'], ('published', 'preprint', 'manuscript'), i); self.assertRegex(at, r'Fig|proof', i)
    def test_every_bound_and_problem_is_cited(self):
        for c in DATA['cells'].values():
            for u in c['upper']: self.assertTrue(u['ref'] or u['value'] == 1)
            for l in c['lower']:
                self.assertTrue(l['cites'] or l['status'] == 'elementary'); self.assertTrue({k for k, _ in l['cites']} <= set(sources.REFS))
        for o in DATA['open']:
            self.assertTrue(o['cites'] or o['seq']); self.assertTrue({k for k, _ in o['cites']+o.get('pcites', [])} <= set(sources.REFS))
            if o.get('link'): self.assertTrue(o['link'] in DATA['dissections'] or o['link'] in DATA['cells'], o['link'])
    def test_oeis_and_database_agree(self):
        for k, c in DATA['cells'].items():
            v = {r: min([u['value'] for u in c['upper'] if u['ref'] == r and 'note' not in u] or [0]) for r in ('OEIS', 'GDD')}
            if all(v.values()): self.assertEqual(v['OEIS'], v['GDD'], k)
    def test_lower_bounds(self):
        low = lambda k, r, s='low': DATA['cells'][k][s][r]
        self.assertEqual([low('%d-rect' % n, 'polygon') for n in range(5, 17)], [3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5])
        self.assertEqual([low('4-3', r) for r in ('curved', 'polygon', 'noflip')], [3, 3, 4]); self.assertEqual(low('3-rect', 'noflip'), 3)
        self.assertEqual((low('10-rect', 'polygon'), low('10-rect', 'polygon', 'lowSafe'), low('10-rect', 'curved')), (4, 3, 3))

    def test_every_pair_has_a_page(self):
        C = DATA['cells']; N = range(3, 21)
        self.assertEqual(len(C), 18*17//2+36)
        for n in N:
            for t in ('rect', 'mono'): self.assertTrue(all(C['%d-%s' % (n, t)]['up'].values()), (n, t))
        self.assertEqual([C['%d-rect' % n]['up']['polygon'] for n in (17, 19, 20)], [12, 13, 11]); self.assertEqual([C['%d-mono' % n]['up']['polygon'] for n in (18, 19, 20)], [4, 13, 5])
        self.assertFalse(any(c['direct'] for c in (C['17-rect'], C['19-mono'], C['17-3'])))
    def test_theobald_catalogue(self):
        t = json.loads((ROOT/'site/theobald-data.js').read_text().split('=', 1)[1].rstrip(';\n')); G = t['groups']; db = json.loads((ROOT/'data/database.json').read_text())['theobald']
        for g in G.values():
            self.assertTrue(g); self.assertEqual(len({tuple(sorted(i['s'])) for i in g}), len(g))
            for i in g: self.assertTrue(i['url'].startswith('http://www.gavin-theobald.uk/HTML/') and '#' in i['url'] and all(i['s']) and i.get('flip', 0) < i['k'])
        n = 0
        for i in G['pair']:
            if all(x.isdigit() and int(x) <= 20 for x in i['s']): k = '%d-%d' % tuple(sorted(map(int, i['s']))); n += 1; self.assertEqual((db[k]['noflip'], db[k]['flip']), (i['k'], i.get('flip', i['k'])), k)
        self.assertGreater(n, 60)

class Exact(unittest.TestCase):
    """The exact arithmetic must reject any wrong coordinate, however small the error."""
    @classmethod
    def setUpClass(c):
        c.n = 5; c.F = F = Field(5); G = refine(5, SEEDS['5-rect'], 'rect'); c.G = G; S, T = G['S'], G['T']
        xy = lambda z: (F.find(z.real), F.find(z.imag)); c.S, c.T = [xy(z) for z in S], [xy(z) for z in T]; c.W = []
        for p, q, f in zip(G['ps'], G['pt'], G['flips']):
            q = q[::-1] if f else q; a = [S[i].conjugate() if f else S[i] for i in p]; w = (T[q[1]]-T[q[0]])/(a[1]-a[0]); c.W.append(xy(w)+xy(T[q[0]]-w*a[0]))
        c.bs, c.bt = outline(S, G['ps']), outline(T, G['pt']); c.cs, c.ct = corners(S, c.bs, TOL), corners(T, c.bt, TOL)
    def run_verify(self, S, T): G = self.G; return verify(self.F, 5, S, T, G['ps'], G['pt'], G['flips'], self.W, None, 'rect', self.cs, self.ct, self.bs, self.bt, on_edges(G['S'], G['ps']), on_edges(G['T'], G['pt']))
    def test_accepts_original(self): self.assertGreater(self.run_verify(self.S, self.T), 40)
    def test_rejects_any_node_moved_by_1e_minus_300(self):
        e = tuple(tuple(Fraction(1, 10**300) if i == j == 0 else Fraction(0) for j in range(self.F.d)) for i in self.F.masks)
        for side in (0, 1):
            for i in range(len((self.S, self.T)[side])):
                N = [list(self.S), list(self.T)]; N[side][i] = (self.F.add(N[side][i][0], e), N[side][i][1])
                with self.assertRaises(AssertionError, msg=(side, i)): self.run_verify(*N)
    def test_field_products(self):
        for n in (5, 7, 8, 9, 11, 12):
            F = Field(n); a, b = F.find(mp.cos(mp.pi/n)), F.find(mp.sin(mp.pi/n)); self.assertTrue(F.zero(F.sub(F.add(F.mul(a, a), F.mul(b, b)), F.one())))
    def test_certificate_files(self):
        """Evaluate the printed formulas independently and compare with the 100-digit decimals."""
        import re
        for f in sorted((ROOT/'site/certificates').glob('*.json')):
            c = json.loads(f.read_text())
            if not c['exact']: continue
            env = dict(cos=mp.cos, pi=mp.pi, sqrt=mp.sqrt, mpf=mpf)
            def ev(s):
                s = s.replace('−', '-').replace('·', '*'); s = re.sub(r'√(\d+)', r'sqrt(\1)', s); s = re.sub(r'√\(', 'sqrt(', s); s = re.sub(r'(\d)(?=π)', r'\1*', s).replace('π', 'pi')
                s = re.sub(r'(\d+)\s*cot', r'\1*cot', s).replace('cot pi/8', 'cot(pi/8)'); s = re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'mpf(\1)', s); return eval(s, dict(env, cot=mp.cot))
            for d in c['definitions']: k, v = d.split(' = '); env[k] = ev(v)
            for a in ('polygon', 'target'):
                for k, v in c['exact'][a].items():
                    for x, y in zip(v, c[a][k]): self.assertLess(abs(ev(x)-mpf(y)), mpf(10)**-97, (f.name, k, x))
if __name__ == '__main__': unittest.main()
