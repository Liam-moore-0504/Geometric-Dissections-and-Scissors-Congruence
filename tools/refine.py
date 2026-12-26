"""Refine rounded dissection coordinates to high precision, then certify them.

Unknowns: planar nodes of the cut polygon, planar nodes of the target, one isometry per piece.
Equations: the source is the unit-side regular n-gon; shared corners coincide; corners lying on an
edge are collinear with it; every piece is carried rigidly; the target is a rectangle/square/polygon.
Solved by minimum-norm Gauss-Newton (double Jacobian, 130-digit residuals).

certify(): directed piece edges, split at every node, must cancel in opposite pairs and leave exactly
the boundary of the container. The winding numbers of the pieces then add up to that of the container,
so simple, positively oriented pieces tile it.
"""
import math, numpy as np
from mpmath import mp, mpf, mpc
mp.dps = 130
TOL = mpf(10)**-100

def cross(a, b): return a.real*b.imag - a.imag*b.real

def cluster(pts, tol):
    N, ids = [], []
    for p in pts:
        for i, q in enumerate(N):
            if abs(p-q) < tol: ids.append(i); break
        else: N.append(p); ids.append(len(N)-1)
    return N, ids

def polyarea(p): return sum(cross(p[i-1], p[i]) for i in range(len(p)))/2

def incidences(N, edges, tol):
    out = set()
    for a, b in edges:
        for c in range(len(N)):
            if c in (a, b): continue
            d = N[b]-N[a]; t = ((N[c]-N[a])*d.conjugate()).real/abs(d)**2
            if 0 < t < 1 and abs(cross(d, N[c]-N[a]))/abs(d) < tol: out.add((min(a, b), max(a, b), c))
    return sorted(out)

def outline(N, pieces):
    """Boundary cycle of the union, as node ids (chain cancellation after splitting)."""
    E = {}
    for a, b in split_edges(N, pieces, 1e-2 if not isinstance(N[0], mpc) else TOL):
        if E.get((b, a), 0): E[(b, a)] -= 1
        else: E[(a, b)] = E.get((a, b), 0)+1
    left = [e for e, c in E.items() for _ in range(c)]
    nxt = dict(left)
    if len(nxt) != len(left) or not left: raise ValueError('boundary is not a simple cycle')
    s = left[0][0]; cyc = [s]
    while nxt[cyc[-1]] != s:
        cyc.append(nxt[cyc[-1]])
        if len(cyc) > len(left): raise ValueError('boundary does not close')
    if len(cyc) != len(left): raise ValueError('pieces leave a gap or overlap')
    return cyc

def split_edges(N, pieces, tol):
    out = []
    for P in pieces:
        for i in range(len(P)):
            a, b = P[i-1], P[i]; d = N[b]-N[a]; L = abs(d); on = []
            for c in range(len(N)):
                t = ((N[c]-N[a])*d.conjugate()).real/L/L
                if 0 < t < 1 and c not in (a, b) and abs(cross(d, N[c]-N[a]))/L < tol: on.append((t, c))
            seq = [a]+[c for _, c in sorted(on)]+[b]
            out += list(zip(seq, seq[1:]))
    return out

def corners(N, cyc, tol):
    r = []
    for i, c in enumerate(cyc):
        a, b = N[cyc[i-1]], N[cyc[(i+1) % len(cyc)]]
        if abs(cross(N[c]-a, b-N[c]))/(abs(N[c]-a)*abs(b-N[c])) > tol: r.append(c)
    return r

def refine(n, seed, kind, length=None):
    """length: exact distance from a target corner to a neighbouring node, where the source paper states one."""
    src = [[complex(*v) for v in p['src']] for p in seed['pieces']]
    dst = [[complex(*v) for v in p['dst']] for p in seed['pieces']]
    flips = [p['flip'] for p in seed['pieces']]
    for k, fl in enumerate(flips): assert polyarea(src[k]) > 0 and (polyarea(dst[k]) > 0) != bool(fl)
    allp = [v for p in src for v in p]
    # unit side: area of the n-gon
    sc = math.sqrt(sum(map(polyarea, src))/(n/4/math.tan(math.pi/n)))
    S, sid = cluster([v/sc for v in allp], .012); T, tid = cluster([v/sc for p in dst for v in p], .012)
    ps, pt, k = [], [], 0
    for p in src: ps.append(sid[k:k+len(p)]); pt.append(tid[k:k+len(p)]); k += len(p)
    ptp = [p[::-1] if f else p for p, f in zip(pt, flips)]      # positively oriented target copies
    # normalise the source: centre 0, horizontal bottom side
    cs = corners(S, outline(S, ps), .02); assert len(cs) == n, (len(cs), n)
    c0 = sum(S[i] for i in cs)/n; low = min(range(n), key=lambda i: (S[cs[i]]+S[cs[(i+1) % n]]).imag)
    u = S[cs[(low+1) % n]]-S[cs[low]]; u = (u/abs(u)).conjugate()
    S = [(z-c0)*u for z in S]; cs = cs[low:]+cs[:low]
    R = 1/(2*mp.sin(mp.pi/n))
    ideal = [R*mp.expjpi(mpf(-1)/2 - mpf(1)/n + mpf(2)*i/n) for i in range(n)]
    # normalise the target
    ct = corners(T, outline(T, ptp), .02)
    m = len(ct); c1 = sum(T[i] for i in ct)/m
    L = [abs(T[ct[(i+1) % m]]-T[ct[i]]) for i in range(m)]; e = L.index(max(L))
    u = T[ct[(e+1) % m]]-T[ct[e]]; u = (u/abs(u)).conjugate(); T = [(z-c1)*u for z in T]; ct = ct[e:]+ct[:e]
    if kind in ('rect', 'square'): assert m == 4, m
    # corners on piece edges, and on the sides of the two containers
    inS = incidences(S, [(p[i-1], p[i]) for p in ps+[cs] for i in range(len(p))], .012)
    inT = incidences(T, [(p[i-1], p[i]) for p in pt+[ct] for i in range(len(p))], .012)
    # free-form targets: pin sides seen to have length 1 and directions seen to be multiples of 180/n
    pins = []
    if kind not in ('rect', 'square'):
        for i in range(m):
            a, b = ct[i], ct[(i+1) % m]; d = T[b]-T[a]; g = math.atan2(d.imag, d.real)*n/math.pi
            pins.append((a, b, abs(abs(d)-1) < 1e-3, round(g) if abs(g-round(g)) < 1e-3 else None))
    fixed = []
    if length is not None:
        fixed = [(a, b) for a in ct for b in range(len(T)) if b not in ct and abs(abs(T[a]-T[b])-float(length)) < 1e-3][:1]
        assert fixed, 'stated length not found in the figure'
    # isometry start values: z -> w z + t  (or w conj z + t)
    x = [mpf(v) for z in S+T for v in (z.real, z.imag)]
    for p, q, f in zip(ps, pt, flips):
        A = [S[i].conjugate() if f else S[i] for i in p]; B = [T[i] for i in q]
        ca, cb = sum(A)/len(A), sum(B)/len(B)
        w = sum((b-cb)*(a-ca).conjugate() for a, b in zip(A, B)); w /= abs(w); t = cb-w*ca
        x += [mpf(v) for v in (math.atan2(w.imag, w.real), t.real, t.imag)]
    nS, nT = len(S), len(T)
    def F(x, lib):
        s = lambda i: (x[2*i], x[2*i+1]); t = lambda i: (x[2*(nS+i)], x[2*(nS+i)+1]); r = []
        for i, c in enumerate(cs): r += [x[2*c]-ideal[i].real, x[2*c+1]-ideal[i].imag]
        for g, I in ((s, inS), (t, inT)):
            for a, b, c in I:
                a, b, c = g(a), g(b), g(c); r.append((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
        for k, (p, q, f) in enumerate(zip(ps, pt, flips)):
            h, tx, ty = x[2*(nS+nT)+3*k:][:3]; C, D = lib.cos(h), lib.sin(h)
            for i, j in zip(p, q):
                X, Y = s(i); Y = -Y if f else Y; U, V = t(j)
                r += [C*X-D*Y+tx-U, D*X+C*Y+ty-V]
        q = [t(i) for i in ct]
        r += [sum(a[0] for a in q)/m, sum(a[1] for a in q)/m, q[1][1]-q[0][1]]
        if m == 4 and kind in ('rect', 'square'):
            r += [q[0][0]-q[3][0], q[1][0]-q[2][0], q[2][1]-q[3][1]]
            if kind == 'square': r.append((q[1][0]-q[0][0])-(q[2][1]-q[1][1]))
        for a, b in fixed: a, b = t(a), t(b); r.append((a[0]-b[0])**2+(a[1]-b[1])**2-length**2)
        for a, b, unit, g in pins:
            a, b = t(a), t(b); d = (b[0]-a[0], b[1]-a[1])
            if unit: r.append(d[0]**2+d[1]**2-1)
            if g is not None: r.append(d[0]*lib.sin(lib.pi*g/n)-d[1]*lib.cos(lib.pi*g/n))
        return r
    def J(x):
        x = [float(v) for v in x]; h = 1e-6; c = []
        for i in range(len(x)):
            y = x[:]; y[i] += h; z = x[:]; z[i] -= h
            c.append((np.array([float(v) for v in F(y, math)])-np.array([float(v) for v in F(z, math)]))/(2*h))
        return np.array(c).T
    norm = lambda r: max(abs(v) for v in r)
    r = F(x, mp); start = norm(r)
    for it in range(120):
        if it < 5: Ji = np.linalg.pinv(J(x), rcond=2e-3 if it < 2 else 1e-6)
        s = norm(r)
        if s < mpf(10)**-118: break
        dx = Ji @ np.array([float(v/s) for v in r]); x = [a-s*mpf(float(d)) for a, d in zip(x, dx)]; r = F(x, mp)
    sv = np.linalg.svd(J(x), compute_uv=False); free = len(x)-int((sv > 1e-7).sum())
    assert norm(r) < mpf(10)**-110, 'no convergence: %s' % mp.nstr(norm(r), 5)
    S = [mpc(x[2*i], x[2*i+1]) for i in range(nS)]; T = [mpc(x[2*(nS+i)], x[2*(nS+i)+1]) for i in range(nT)]
    M = [x[2*(nS+nT)+3*k:][:3] for k in range(len(ps))]
    return dict(n=n, S=S, T=T, ps=ps, pt=ptp, flips=flips, motions=M, start=start, resid=norm(r), free=free)

def simple(N, P):
    k = len(P)
    for i in range(k):
        for j in range(i+1, k):
            if j-i in (1, k-1): continue
            a, b, c, d = N[P[i]], N[P[(i+1) % k]], N[P[j]], N[P[(j+1) % k]]
            o = [cross(b-a, c-a), cross(b-a, d-a), cross(d-c, a-c), cross(d-c, b-c)]
            if o[0]*o[1] <= 0 and o[2]*o[3] <= 0: return False
    return True

def certify(D, kind):
    """Independent check of a refined dissection. Raises on failure."""
    n = D['n']; S, T = D['S'], D['T']
    for N, P in ((S, D['ps']), (T, D['pt'])):
        for p in P: assert polyarea([N[i] for i in p]) > 0 and simple(N, p), 'piece not simple'
    bs, bt = outline(S, D['ps']), outline(T, D['pt'])
    cs, ct = corners(S, bs, TOL), corners(T, bt, TOL)
    assert len(cs) == n and max(abs(abs(S[cs[i]]-S[cs[i-1]])-1) for i in range(n)) < TOL
    assert max(abs(abs(S[i])-1/(2*mp.sin(mp.pi/n))) for i in cs) < TOL
    aT = polyarea([T[i] for i in ct]); assert abs(aT-n/(4*mp.tan(mp.pi/n))) < TOL
    side = [abs(T[ct[i]]-T[ct[i-1]]) for i in range(len(ct))]
    if kind in ('rect', 'square'):
        assert len(ct) == 4 and all(abs(((T[ct[i]]-T[ct[i-1]])*(T[ct[(i+1) % 4]]-T[ct[i]]).conjugate()).real) < TOL for i in range(4))
        if kind == 'square': assert abs(side[0]-side[1]) < TOL
    for p, q, f, (h, tx, ty) in zip(D['ps'], D['pt'], D['flips'], D['motions']):
        q = q[::-1] if f else q
        for i, j in zip(p, q):
            z = S[i].conjugate() if f else S[i]
            assert abs(mp.expj(h)*z+mpc(tx, ty)-T[j]) < TOL
    return bs, bt, cs, ct
