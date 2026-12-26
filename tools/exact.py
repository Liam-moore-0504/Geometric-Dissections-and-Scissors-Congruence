"""Exact arithmetic for dissections.

Coordinates are recognised (PSLQ) as elements of K(sqrt r1, ...), K the real subfield of Q(zeta_N), N = lcm(4, 2n),
and the tiling is then verified again using only that exact arithmetic. Recognition may guess; verification may not:
every equation must reduce to the zero vector over the rationals. Inequalities between distinct algebraic numbers
(orientation, betweenness, simplicity) are decided from 130-digit values with a margin of 1e-6.
"""
import math
from fractions import Fraction as Q
from mpmath import mp, mpf

def cyclotomic(n):
    def div(a, b):
        a = a[:]; q = [0]*(len(a)-len(b)+1)
        for i in range(len(q)-1, -1, -1):
            q[i] = a[i+len(b)-1]//b[-1]
            for j, c in enumerate(b): a[i+j] -= q[i]*c
        return q
    p = [-1]+[0]*(n-1)+[1]
    for d in range(1, n):
        if n % d == 0: p = div(p, cyclotomic(d))
    return p

class Field:
    def __init__(F, n, radicands=()):
        F.n, F.N = n, math.lcm(4, 2*n); F.phi = cyclotomic(F.N); F.d = (len(F.phi)-1)//2
        F.cos = [mpf(1)]+[2*mp.cos(2*mp.pi*j/F.N) for j in range(1, F.d)]
        F.pw = []                                   # zeta^k reduced modulo the cyclotomic polynomial
        v = [Q(1)]+[Q(0)]*(2*F.d-1)
        for _ in range(F.N):
            F.pw.append(v); c = v[-1]; v = [Q(0)]+v[:-1]; v = [a-c*b for a, b in zip(v, F.phi)]
        # products of basis elements: c_i c_j = c_{i+j} + c_{i-j}
        F.red = [F._reduce(j) for j in range(2*F.d)]
        F.names, F.rad, F.root = [], [], []
        for name, r in radicands:
            e = F.find(r); assert e is not None, 'radicand not in field'
            F.names.append(name); F.rad.append(e); F.root.append(mp.sqrt(r))
        F.masks = range(1 << len(F.rad))
        F.mval = [mp.fprod(F.root[i] for i in range(len(F.rad)) if m >> i & 1) for m in F.masks]
    def _z(F, j):                                   # c_j as a vector in powers of zeta
        return F.pw[0] if j == 0 else [a+b for a, b in zip(F.pw[j % F.N], F.pw[-j % F.N])]
    def _reduce(F, j):                              # c_j in the basis c_0..c_{d-1}: solve by elimination
        A = [F._z(i) for i in range(F.d)]; b = F._z(j); rows = [[A[i][k] for i in range(F.d)]+[b[k]] for k in range(2*F.d)]
        r = 0
        for c in range(F.d):
            p = next(i for i in range(r, len(rows)) if rows[i][c]); rows[r], rows[p] = rows[p], rows[r]
            rows[r] = [x/rows[r][c] for x in rows[r]]
            for i in range(len(rows)):
                if i != r and rows[i][c]: f = rows[i][c]; rows[i] = [x-f*y for x, y in zip(rows[i], rows[r])]
            r += 1
        assert all(not x for row in rows[r:] for x in row)
        return [rows[i][-1] for i in range(F.d)]
    def kmul(F, a, b):
        out = [Q(0)]*F.d
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    if y:
                        for k, w in ([(j, 1)] if i == 0 else [(i, 1)] if j == 0 else [(i+j, 1), (abs(i-j), 2 if i == j else 1)]):
                            for t, c in enumerate(F.red[k]): out[t] += x*y*w*c
        return out
    # elements: tuple of K-vectors, one per subset of the adjoined roots
    def find(F, x):
        B = [m*c for m in getattr(F, 'mval', [mpf(1)]) for c in F.cos]
        if abs(x) < mpf(10)**-95: return tuple(tuple([Q(0)]*F.d) for _ in range(len(B)//F.d))
        old = mp.dps; mp.dps = 90
        try: r = mp.pslq([mpf(x)]+B, maxcoeff=2000, maxsteps=20000, tol=mpf(10)**-84)
        finally: mp.dps = old
        if not r or not r[0]: return None
        v = [Q(-c, r[0]) for c in r[1:]]
        e = tuple(tuple(v[i:i+F.d]) for i in range(0, len(v), F.d))
        return e if abs(sum(mpf(c.numerator)/c.denominator*b for c, b in zip(v, B))-x) < mpf(10)**-100 else None
    def add(F, a, b, s=1): return tuple(tuple(x+s*y for x, y in zip(p, q)) for p, q in zip(a, b))
    def sub(F, a, b): return F.add(a, b, -1)
    def mul(F, a, b):
        out = [[Q(0)]*F.d for _ in F.masks]
        for i, x in enumerate(a):
            if any(x):
                for j, y in enumerate(b):
                    if any(y):
                        v = F.kmul(x, y)
                        for k in range(len(F.rad)):
                            if (i & j) >> k & 1: v = F.kmul(v, F.rad[k][0])
                        out[i ^ j] = [p+q for p, q in zip(out[i ^ j], v)]
        return tuple(map(tuple, out))
    def zero(F, a): return not any(c for v in a for c in v)
    def one(F): return tuple(tuple(Q(int(m == 0 and i == 0)) for i in range(F.d)) for m in F.masks)
    def text(F, a):
        out = []
        for m, v in enumerate(a):
            r = '·'.join(F.names[i] for i in range(len(F.rad)) if m >> i & 1)
            for j, c in enumerate(v):
                if not c: continue
                if j: c *= 2; g = Q(2*j, F.N); p, q = g.numerator, g.denominator
                b = ('cos(%sπ/%d)' % ('' if p == 1 else p, q) if j else '')
                if b in ('cos(π/6)', 'cos(π/4)'): c /= 2; b = '√3' if q == 6 else '√2'
                b = '·'.join(x for x in (r, b) if x); k = abs(c); ks = str(k)
                out.append(('−' if c < 0 else '+', ks if not b else b if k == 1 else ks+'·'+b))
        if not out: return '0'
        return ' '.join((s+' ' if i else ('−' if s == '−' else ''))+t if i else ('−' if s == '−' else '')+t for i, (s, t) in enumerate(out))

def verify(F, n, S, T, ps, pt, flips, W, val, kind, cs, ct, bs, bt, splitS, splitT):
    """S, T: exact node coordinates; W: exact (cos, sin, tx, ty) per piece; val: 130-digit nodes.
    pt lists target pieces counterclockwise, reversed for turned-over pieces. Raises unless everything is exact."""
    mul, add, sub, zero = F.mul, F.add, F.sub, F.zero
    dif = lambda p, q: (sub(p[0], q[0]), sub(p[1], q[1]))
    dot = lambda u, v: add(mul(u[0], v[0]), mul(u[1], v[1])); crs = lambda u, v: sub(mul(u[0], v[1]), mul(u[1], v[0]))
    one = F.one(); count = 0
    def need(e):
        nonlocal count; count += 1
        assert zero(e), 'exact identity fails'
    # regular n-gon with unit sides: equal sides, all corners at equal distance from 0
    r2 = dot(S[cs[0]], S[cs[0]])
    for i in range(n): need(sub(dot(S[cs[i]], S[cs[i]]), r2)); e = dif(S[cs[i]], S[cs[i-1]]); need(sub(dot(e, e), one))
    # corners that split an edge lie on it exactly; then the directed edges cancel to the outline
    for N, pieces, split, cyc, corn in ((S, ps, splitS, bs, cs), (T, pt, splitT, bt, ct)):
        for a, b, c in split: need(crs(dif(N[b], N[a]), dif(N[c], N[a])))
        for i in range(len(cyc)):                    # outline nodes between corners are straight
            if cyc[i] not in corn: need(crs(dif(N[cyc[i]], N[cyc[i-1]]), dif(N[cyc[(i+1) % len(cyc)]], N[cyc[i]])))
    for p, q, f, (c, s, tx, ty) in zip(ps, pt, flips, W):
        need(sub(add(mul(c, c), mul(s, s)), one)); q = q[::-1] if f else q
        for i, j in zip(p, q):
            x, y = S[i]; y = sub(sub(y, y), y) if f else y
            need(sub(add(sub(mul(c, x), mul(s, y)), tx), T[j][0])); need(sub(add(add(mul(s, x), mul(c, y)), ty), T[j][1]))
    if kind in ('rect', 'square'):
        E = [dif(T[ct[(i+1) % 4]], T[ct[i]]) for i in range(4)]
        for i in range(4): need(dot(E[i], E[(i+1) % 4]))
        if kind == 'square': need(sub(dot(E[0], E[0]), dot(E[1], E[1])))
    return count
