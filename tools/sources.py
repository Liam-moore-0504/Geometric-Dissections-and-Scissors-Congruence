"""Curated data: references, lower bounds, dissection provenance, open problems. Every entry needs a citation."""
# status: elementary | published | preprint | manuscript | database
ST = 'https://arxiv.org/abs/2309.14866'
REFS = {
 'ST': ('N. J. A. Sloane and G. A. Theobald, On dissecting polygons into rectangles, 2023, arXiv:2309.14866', ST, 'preprint'),
 'DKU': ('E. D. Demaine, T. Kamata and R. Uehara, Dudeney’s dissection is optimal, ITCS 2026, arXiv:2412.03865', 'https://arxiv.org/abs/2412.03865', 'published'),
 'KKU': ('E. Kranakis, D. Krizanc and J. Urrutia, Efficient regular polygon dissections, Geom. Dedicata 80 (2000), 247–262', 'https://www.matem.unam.mx/~urrutia/online_papers/dissections.pdf', 'published'),
 'KLP': ('G. Kiss, Z. Lángi and B. Pejó, Regular polygons with at least five sides cannot be cut into two pieces that form a rectangle, 2026, arXiv:2612.28841', 'https://arxiv.org/abs/2612.28841', 'preprint'),
 'Kish': ('Kish, No two-piece dissection of a regular hexagon into a rectangle, and the same for every regular n-gon with n ≥ 5, 2026, hexagon:2611.01467', 'https://hexagonmath.org/2611.01467v1', 'preprint'),
 'Kish2': ('Kish, No three-piece dissection of a regular hexagon into a square with simple polygonal pieces and at most eight reflex corners, 2026, hexagon:2612.00207', 'https://hexagonmath.org/2612.00207v1', 'preprint'),
 'ARS': ('R. Akpanya, A. Rivkin and F. Stock, On inside-out dissections of polygons and polyhedra, 2024, arXiv:2411.06584', 'https://arxiv.org/abs/2411.06584', 'preprint'),
 'M': ('L. Moore, Two-piece dissection of regular polygons, December 2026, posted on the author’s website', 'https://drive.google.com/file/d/1BvxbUpEo0GdmPZy6TmKCkNA29bq0015A/view', 'manuscript'),
 'MT': ('L. Moore, An equilateral triangle needs three pieces to become a rectangle without turning pieces over, December 2026, posted on the author’s website', 'https://drive.google.com/file/d/1GH30i0hjN42NyHokC-t6siL7e1eH53eb/view', 'manuscript'),
 'P1': ('L. Moore, Angle balance and lower bounds for polygon dissections, December 2026, posted on the author’s website', 'https://drive.google.com/file/d/1uDVJ-_5OWibCe2Djqtwl19w9w0tySBWr/view', 'manuscript'),
 'P2': ('L. Moore, Three-piece dissections of regular polygons into rectangles, December 2026, posted on the author’s website', 'https://drive.google.com/file/d/1QA2MnHbghHQGxeo5dTNy6m_FYy3lGaD1/view', 'manuscript'),
 'P3': ('L. Moore, Three-piece dissections between regular polygons, December 2026, posted on the author’s website', 'https://drive.google.com/file/d/1Ru3ZS7cYgh3RmB5kpLiNw-n-xJwE_eWr/view', 'manuscript'),
 'IO': ('L. Moore, Regular polygons with an even number of sides have no two-piece inside-out dissection, December 2026, posted on the author’s website', 'https://drive.google.com/file/d/1d5aMCuOWzogInz3eBFRk1AOmIkZd0qBP/view', 'manuscript'),
 'SQ': ('L. Moore, Regular n-gons can be squared with n/4 + o(n) pieces, 2026, hexagon:2612.10630', 'https://hexagonmath.org/2612.10630v2', 'preprint'),
 'Pejo': ('B. Pejó, A linear lower bound for dissections of regular polygons into rectangles with curved cuts, 2026, hexagon:2612.03825', 'https://hexagonmath.org/2612.03825v1', 'preprint'),
 'Kiyo': ('K. Kiyoshiro, On three-piece dissections of triangles into rectangles, 2026, hexagon:2612.00335', 'https://hexagonmath.org/2612.00335v1', 'preprint'),
 'Kani': ('kanicoro0, A four-piece lower bound for dissections between noncongruent regular polygons, version 1.1.0, 2026, with a Lean 4 formalization', 'https://github.com/kanicoro0/regular-polygon-dissection', 'manuscript'),
 'GDD': ('G. Theobald, The Geometric Dissections Database', 'http://www.gavin-theobald.uk/HTML/Home.html', 'database'),
 'MW': ('E. W. Weisstein, Regular polygon dissection, MathWorld', 'https://mathworld.wolfram.com/RegularPolygonDissection.html', 'database'),
}
SEQ = {'rect': 'A362939', 4: 'A110312', 3: 'A110000', 'mono': 'A362938'}
RULES = [
 dict(id='polygon', name='Straight cuts, turning over allowed'),
 dict(id='noflip', name='Straight cuts, no turning over'),
 dict(id='curved', name='Any cuts, turning over allowed'),
]
STRENGTH = ['curved', 'polygon', 'noflip']      # a bound proved under one rule also holds under the later ones
ceil = lambda a, b: -(-a//b)
UNDECIDED3 = {(4, 3), (5, 3), (5, 4), (6, 3), (6, 4), (6, 5), (7, 3), (7, 4), (8, 3), (8, 4), (8, 6), (9, 3)}

def lower(n, t):
    """Lower bounds for regular n-gon -> t, where t is another number of sides, 'rect' or 'mono'."""
    L = []
    def add(v, rule, status, cites, text): L.append(dict(value=v, rule=rule, status=status, cites=cites, text=text))
    if t == n or (n == 4 and t == 'rect') or (t == 'mono' and n in (3, 4, 6)):
        add(1, 'curved', 'elementary', [], 'The polygon already has the required shape.'); return L
    add(2, 'curved', 'elementary', [], 'Among regular polygons only the triangle, square and hexagon tile the plane, so at least one cut is needed.' if t == 'mono' else 'The two shapes are not congruent, so at least one cut is needed.')
    if t == 'mono': return L
    if t == 'rect' and n == 3:
        add(3, 'noflip', 'manuscript', [('MT', 'Theorem 1.1')], 'In every two-piece dissection of an equilateral triangle into a rectangle, exactly one piece is turned over.')
    if t != 'rect' and {n, t} == {3, 4}:
        add(3, 'curved', 'preprint', [('ST', 'Remark on lower bounds, Section 1')], 'At equal area the triangle’s side (1.519) does not fit in the square, whose diagonal is 1.414. So each vertex of the triangle lies in a different piece.')
        add(4, 'noflip', 'published', [('DKU', 'Theorem 1')], 'There is no dissection with three or fewer polygonal pieces between a square and an equilateral triangle when flipping pieces is forbidden.')
    N = n if t == 'rect' else max(n, t)
    if t == 'rect' or 4 in (n, t):
        if N >= 5:
            add(3, 'curved', 'preprint', [('KLP', 'main theorem')], 'For n ≥ 5 a regular n-gon cannot be cut into two pieces that form a rectangle. Cuts may be curved, and pieces may have holes and may be turned over.')
            add(3, 'polygon', 'preprint', [('Kish', 'abstract'), ('M', 'Corollary 2.10')], 'The same statement for polygonal pieces.')
            add(ceil(N+2, 4), 'polygon', 'manuscript', [('P1', 'Theorem C')], 'A k-piece dissection of a convex n-gon into a convex m-gon needs |n − m| ≤ 4k − 6. With m = 4 this gives k ≥ (n + 2)/4 = %g.' % ((N+2)/4))
            if t != 'rect': add(ceil(N, 4), 'polygon', 'published', [('KKU', 'Theorem 8')], 'Any polygonal dissection of a convex n-gon into a square of the same area needs at least ⌈n/4⌉ pieces.')
            if N in (9, 10): add(4, 'polygon', 'manuscript', [('P2', 'Theorem %s' % ('B' if N == 9 else 'A'))], 'A regular 9-gon has no three-piece dissection into a rectangle of any proportions.' if N == 9 else 'A regular decagon has no three-piece dissection into a rectangle of any proportions.'+(' Theobald’s dissection has four pieces, so the least number is exactly 4 for simple polygonal pieces.' if t == 'rect' else ''))
    if t != 'rect' and N >= 5:
        add(3, 'polygon', 'manuscript', [('M', 'Corollary 2.10')], 'Two pieces never suffice between different regular polygons when the larger has at least five sides.')
        a, b = ceil(abs(n-t)+6, 4), ceil(N+9, 6)
        if a > 2: add(a, 'polygon', 'manuscript', [('P1', 'Corollary 4.7')], 'k ≥ (|n − m| + 6)/4 = %g.' % ((abs(n-t)+6)/4))
        if b > 2: add(b, 'polygon', 'manuscript', [('P2', 'Corollary 4.3')], 'With N the larger number of sides, k ≥ (N + 9)/6 = %.4g.' % ((N+9)/6))
        if (max(n, t), min(n, t)) not in UNDECIDED3: add(4, 'polygon', 'manuscript', [('P3', 'Theorem A')], 'Three pieces are possible for at most twelve pairs of regular polygons, and this is not one of them.')
    return [l for l in L if l['value'] > 1]

# id: target, title, credit as stated by the source, citation (ref, exact figure/section), notes about provenance.
# dims are expressions in t = pi/n, checked exactly against the geometry by the build.
SAME = 'The figure draws several congruent pieces alike, so it does not say which copy goes where. The animation picks one assignment.'
SYM = 'Some pieces are interchangeable or symmetric, so other moves give the same picture. The animation picks one.'
D = {
 '3-rect': dict(t='rect', title='Fig. 2', credit='No attribution given in the source', cite=[('ST', 'Fig. 2')], dims=('sqrt(3)/2', '1/2', '(√3/2) × (1/2)')),
 '3-rect-n': dict(t='rect', title='Without turning over', credit='The manuscript credits K. Kiyoshiro (hexagon:2612.00335); coordinates as stated by L. Moore', cite=[('MT', 'proof of Theorem 1.1')], dims=('1', 'sqrt(3)/4', '1 × (√3/4)')),
 '5-rect': dict(t='rect', title='Pentagon #1 (Fig. 11)', credit='Sloane and Theobald', cite=[('ST', 'Fig. 11 and Section 3.1')], dims=('1+cos(t)', 'sin(2*t)', '(1 + cos π/5) × sin 2π/5')),
 '5-rect-b': dict(t='rect', title='Pentagon #2 (Fig. 12)', credit='Sloane and Theobald', cite=[('ST', 'Fig. 12 and Section 3.2')], dims=('1+cos(t)', 'sin(2*t)', '(1 + cos π/5) × sin 2π/5'), note=SYM),
 '5-rect-g1': dict(t='rect', title='Pentagon #3 (Fig. 13)', credit='Adam Gsellman', cite=[('ST', 'Fig. 13 and Section 3.3')], dims=('cot(t/2)/2', 'sqrt(5)/2', '(½ cot π/10) × (√5/2)'), note=SYM),
 '5-rect-g2': dict(t='rect', title='Pentagon #4 (Fig. 16)', credit='Adam Gsellman', cite=[('ST', 'Fig. 16 and Section 3.4')], dims=('cot(t/2)/2', 'sqrt(5)/2', '(½ cot π/10) × (√5/2)'), note=SYM),
 '5-rect-g3': dict(t='rect', title='Pentagon #4, other version (Fig. 17)', credit='Adam Gsellman', cite=[('ST', 'Fig. 17 and Section 3.4')], dims=('cot(t/2)/2', 'sqrt(5)/2', '(½ cot π/10) × (√5/2)'), note=SYM),
 '6-rect': dict(t='rect', title='Fig. 3', credit='No attribution given in the source', cite=[('ST', 'Fig. 3')], dims=('sqrt(3)', '3/2', '√3 × (3/2)')),
 '7-rect': dict(t='rect', title='Fig. 19', credit='Sloane and Theobald', cite=[('ST', 'Figs. 19 and 20, Section 4')], dims=('7/(8*sin(t))', '2*cos(t)', '(7/(8 sin π/7)) × 2 cos π/7')),
 '8-rect': dict(t='rect', title='Fig. 21', credit='Called “classic” in the source, which cites Theobald’s database', cite=[('ST', 'Fig. 21, Section 5')], dims=('1/sin(t)', '2*cos(t)', '(1/sin π/8) × 2 cos π/8'), note=SYM),
 '9-rect': dict(t='rect', title='Fig. 25', credit='Sloane and Theobald', cite=[('ST', 'Figs. 25 and 27, Section 6')], dims=('9/(8*sin(t))', '2*cos(t)', '(9/(8 sin π/9)) × 2 cos π/9')),
 '10-rect': dict(t='rect', title='Fig. 28', credit='Theobald, modifying Lindgren’s 1964 strip', cite=[('ST', 'Figs. 28, 31 and 32, Section 7')], dims=('2*sqrt(5)*cos(2*t)', 'sqrt(5)*cos(t)', '2√5 cos π/5 × √5 cos π/10'), length='(3-sqrt(5))/4',
    note='The strip can slide a little without breaking the dissection. The source fixes it with x = (3 − √5)/4, and that value is used here.'),
 '11-rect': dict(t='rect', title='Fig. 42', credit='Sloane and Theobald', cite=[('ST', 'Fig. 42, Section 8')], dims=('11/(8*sin(t))', '2*cos(t)', '(11/(8 sin π/11)) × 2 cos π/11')),
 '12-rect': dict(t='rect', title='Figs. 43 and 44', credit='Sloane and Theobald', cite=[('ST', 'Figs. 43 and 44, Section 9')], dims=('3+sqrt(3)', '(3+sqrt(3))/2', '(3 + √3) × (3 + √3)/2')),
 '12-rect-b': dict(t='rect', title='Fig. 45', credit='Sloane and Theobald', cite=[('ST', 'Fig. 45, Section 9')], dims=('3+sqrt(3)', '(3+sqrt(3))/2', '(3 + √3) × (3 + √3)/2'), length='mpf(1)/2',
    note='One vertical cut can slide without breaking the dissection. The source draws it on the axis of symmetry, to within the rounding of the figure, so x = 0 is used here. '+SYM),
 '14-rect': dict(t='rect', title='Fig. 47', credit='Sloane and Theobald', cite=[('ST', 'Figs. 46 and 47, Section 10')], dims=('14/(8*sin(t))', '2*cos(t)', '(7/(4 sin π/14)) × 2 cos π/14')),
 '16-rect': dict(t='rect', title='Fig. 49', credit='Sloane and Theobald', cite=[('ST', 'Figs. 48 and 49, Section 10')], dims=('1/sin(t)', '4*cos(t)', '(1/sin π/16) × 4 cos π/16'), note=SYM),
 '3-4': dict(t=4, title='Fig. 1', credit='H. E. Dudeney; possibly C. W. McElroy (OEIS A110312)', cite=[('ST', 'Fig. 1'), ('DKU', 'Fig. 1')], dims=('sqrt(sqrt(3))/2', 'sqrt(sqrt(3))/2', 'side s = √(√3/4)')),
 '8-4': dict(t=4, title='Fig. 4', credit='14th century, according to the source', cite=[('ST', 'Fig. 4')], dims=('sqrt(2/tan(t))', 'sqrt(2/tan(t))', 'side s = √(2 cot π/8)'), note=SAME),
 '11-4': dict(t=4, title='Fig. 33', credit='G. Theobald', cite=[('ST', 'Figs. 33–35, Section 8.1')], dims=('sqrt(11/(4*tan(t)))', 'sqrt(11/(4*tan(t)))', 'side s = √((11/4) cot π/11)'),
    note='This dissection has one adjustable parameter, and the source does not state its value. It is read from the figure to about four digits, so coordinates here are decimals and not exact expressions. The tiling holds for the value used.'),
 '12-4': dict(t=4, title='Fig. 5', credit='H. Lindgren, 1964', cite=[('ST', 'Fig. 5')], dims=('sqrt(3/tan(t))', 'sqrt(3/tan(t))', 'side s = √(3 cot π/12)'), note=SAME),
 '5-mono': dict(t='mono', title='Fig. 6', credit='Source refers to Grünbaum and Shephard, Tilings and Patterns, Fig. 2.6.1', cite=[('ST', 'Fig. 6')], dims=None),
 '7-mono': dict(t='mono', title='Fig. 7', credit='H. Lindgren', cite=[('ST', 'Fig. 7')], dims=None),
 '9-mono': dict(t='mono', title='Fig. 8', credit='G. Theobald (OEIS A362938)', cite=[('ST', 'Fig. 8')], dims=None),
 '10-mono': dict(t='mono', title='Fig. 9', credit='Source refers to Grünbaum and Shephard, Tilings and Patterns, Fig. 2.6.1', cite=[('ST', 'Fig. 9')], dims=None),
 '4-3': dict(t=3, reverse='3-4', title='Fig. 1, read backwards', credit='H. E. Dudeney; possibly C. W. McElroy (OEIS A110312)', cite=[('ST', 'Fig. 1'), ('DKU', 'Fig. 1')], dims=None),
}
SEED = {'3-4': '3-square', '8-4': '8-square', '11-4': '11-square', '12-4': '12-square'}

OPEN = [
 dict(group='Few pieces', title='Can a pentagon become a rectangle in three pieces?', text='Four pieces suffice in at least four ways, and two are impossible. Sloane and Theobald wonder whether the minimum might be 3.', cites=[('ST', 'Section 3'), ('KLP', 'Remark 17(1)')], progress='Angle balance cannot rule out three pieces for n = 5, 7 or 8, so a proof that four are needed must use more than angles.', pcites=[('P2', 'Theorem C')], link='5-rect'),
 dict(group='Few pieces', title='What is the least number of pieces from a regular n-gon to a rectangle?', text='Published and preprint results give the value for n = 3, 4 and 6 only. For other n they leave a gap below the best known dissection.', cites=[('ST', 'Table 1'), ('KLP', 'Remark 17(1)')], seq='A362939', progress='For simple polygonal pieces, manuscripts settle n = 10, where the least number is exactly 4, and show that n = 9 needs at least 4 and every n ≥ 5 at least (n + 2)/4. The first open cases are n = 5, 7, 8 and 9. Angle balance alone cannot decide whether 4 pieces suffice for n = 12. For curved cuts, under mild conditions on the pieces, a preprint gives at least (n + 8)/6.', pcites=[('P2', 'Theorems A and B, Proposition 6.3'), ('P1', 'Theorem C'), ('Pejo', 'abstract')], link='10-rect'),
 dict(group='Few pieces', title='Can a hexagon become a square in four pieces?', text='The best known dissection has five pieces.', cites=[], seq='A110312', progress='Three simple polygons with at most eight reflex corners in total do not suffice.', pcites=[('Kish2', 'abstract')], link='6-4'),
 dict(group='Few pieces', title='Can a pentagon become a square in five pieces?', text='The best known dissection has six pieces, found by R. Brodie in 1891. OEIS asks whether five is impossible.', cites=[], seq='A110312', link='5-4'),
 dict(group='Triangle and square', title='Do three pieces suffice if pieces may be turned over?', text='Four pieces are optimal when turning over is forbidden. Demaine, Kamata and Uehara ask what happens when it is allowed.', cites=[('DKU', 'Section 6')], progress='A manuscript with a Lean formalization, awaiting peer review, states that three pieces never suffice.', pcites=[('Kani', 'main theorem')], link='3-4'),
 dict(group='Triangle and square', title='Do three pieces suffice if cuts may be curved?', text='The proof that four are needed covers polygonal pieces only.', cites=[('DKU', 'Section 6')], link='3-4'),
 dict(group='Triangle and square', title='Is Dudeney’s four-piece dissection the only one?', text='Are there other four-piece dissections between an equilateral triangle and a square?', cites=[('DKU', 'Section 6')], link='3-4'),
 dict(group='Triangle and square', title='Which rectangles come from a triangle in three pieces?', text='Are there only finitely many rectangles that can be dissected into three pieces from a triangle? If so, how can they be enumerated?', cites=[('DKU', 'Section 6')], progress='A preprint answers the first question in the negative: every right triangle gives infinitely many rectangles. For the equilateral triangle it bounds the proportions and gives two rectangles without turning over. Two pieces make a rectangle from an equilateral triangle only if exactly one is turned over.', pcites=[('Kiyo', 'abstract'), ('MT', 'Theorem 1.1')], link='3-rect-n'),
 dict(group='Between regular polygons', title='Can any two different regular polygons share a three-piece dissection?', text='Asked for regular n-gons and m-gons with n ≠ m.', cites=[('DKU', 'Section 6')], progress='Angle balance rules out every pair except (4,3), (5,3), (5,4), (6,3), (6,4), (6,5), (7,3), (7,4), (8,3), (8,4), (8,6) and (9,3), and cannot by itself settle the last eleven. For (4,3), three pieces are impossible without turning over. A separate manuscript with a Lean formalization, awaiting peer review, states that no pair has a three-piece dissection.', pcites=[('P3', 'Theorems A and B'), ('DKU', 'Theorem 1'), ('Kani', 'main theorem')]),
 dict(group='Many sides', title='Do the best counts grow like n/4?', text='Theobald conjectures 1/4 ≤ q(n)/n ≤ r(n)/n ≤ s(n)/n for n > 10, with all three ratios tending to 1/4. Here q, r and s are the least numbers for a monotile, a rectangle and a square.', cites=[('ST', 'footnote to the remark on lower bounds, Section 1')], progress='For polygonal pieces, both halves are now claimed for squares and rectangles: s(n)/n and r(n)/n tend to 1/4. The lower bound is published for squares and in a manuscript for rectangles. The upper bound n/4 + o(n) is in a preprint whose proof was generated with Claude (Anthropic); it says nothing useful about small n. The lower bound for monotiles, q(n)/n ≥ 1/4, remains open.', pcites=[('SQ', 'Theorem 1.1 and Corollary 1.2'), ('KKU', 'Theorem 8'), ('P1', 'Theorem C')]),
 dict(group='Many sides', title='Does a regular 2t-gon need ⌊t/2⌋ pieces to form a monotile?', text='Sloane and Theobald show that ⌊t/2⌋ pieces suffice for t ≥ 2, and say equality may hold for every t.', cites=[('ST', 'remark on monotiles, Section 1')], progress='Only convex monotiles are covered so far: for n ≥ 7, forming one from a regular n-gon needs at least (n + 2)/6 pieces, and for n ≥ 9 two pieces never suffice.', pcites=[('P1', 'Proposition 5.3')], seq='A362938', link='10-mono'),
 dict(group='Many sides', title='How do glass cuts compare with polygonal cuts?', text='A glass cut divides one piece along a full straight line. What is the asymptotic behaviour of the least number of glass-cut pieces, is it larger than for polygonal cuts, and is it asymptotically symmetric in the two polygons?', cites=[('KKU', 'Section 5')]),
 dict(group='Kinds of cut', title='Are straight cuts always enough?', text='No theorem is known that guarantees polygonal cuts achieve the minimum for squares or rectangles.', cites=[('ST', 'Section 13')]),
 dict(group='Inside-out dissections', title='Can a triangle be dissected inside out with three pieces?', text='The pieces must reassemble to a congruent triangle whose boundary consists of cuts.', cites=[('ARS', 'Section 4')]),
 dict(group='Inside-out dissections', title='Can the square be dissected inside out with three pieces?', text='Two pieces are impossible and four suffice, so the least number is 3 or 4.', cites=[('IO', 'Corollary 1.4 and Question 5.4')]),
 dict(group='Inside-out dissections', title='Can any convex polygon be dissected inside out with two pieces?', text='The question is open even for the equilateral triangle and the 3/2 × 1 rectangle.', cites=[('IO', 'Question 5.3')], progress='No regular polygon with an even number of sides can, even if pieces may be turned over. So the regular hexagon, which has a three-piece dissection, needs exactly 3.', pcites=[('IO', 'Theorem 1.3 and Corollary 1.4'), ('ARS', 'Fig. 4')]),
 dict(group='Inside-out dissections', title='Does a constant number of pieces suffice for every convex polygon?', text='Regular polygons need at most six pieces. For general n-gons, 2n + 1 suffice.', cites=[('ARS', 'Section 4')]),
]
