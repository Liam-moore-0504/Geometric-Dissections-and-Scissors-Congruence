# Geometric Dissections & Scissors Congruence

Compiled by [Liam Moore](https://liam-moore-0504.github.io/miniature-doodle/).

How few pieces turn one regular polygon into another, or into a rectangle or a monotile?
This site puts the best known counts beside the known lower bounds, cites every one, and animates dissections
whose cuts are given in a research paper, with exact coordinates and isometries.

Website: https://liam-moore-0504.github.io/Geometric-Dissections-and-Scissors-Congruence/

To use it offline, open `site/index.html` in a browser. There is nothing to install and no server is needed.

- `index.html`: choose a polygon, a target and a type of dissection
- `chart.html`: all pairs up to 20 sides; click an entry for its citations
- `theobald.html`: catalogue of G. Theobald's Geometric Dissections Database, linking to each drawing on his site
- `open.html`: open problems, each with its source

## Where the cuts come from

**No cut is invented.** Each animated dissection names the paper and figure it was read from.

- Most were read from the vector figures in the arXiv source of N. J. A. Sloane and G. A. Theobald,
  [On dissecting polygons into rectangles](https://arxiv.org/abs/2309.14866). Four come from coordinates in its TeX.
- `3-rect-n` uses coordinates stated in a manuscript by L. Moore.
- Counts from OEIS, Theobald's database and MathWorld are shown as citations only. They are never drawn.
- The Theobald page stores piece counts, dates and links only. His drawings and text are not copied.

Computed here, not taken from the sources: labels, exact coordinates, equations, the order of moves and the path of each piece.
Where a figure leaves a choice open, such as two congruent pieces, the dissection's page says so.

## Pairs with no recorded dissection

Every pair up to 20 sides has a page. If the sources list no dissection, the page says so and shows only lower bounds.
That is a gap in the records, not evidence that nobody has tried. For rectangles and monotiles, a count may follow
from a square dissection or a general bound; the page then says which.

## What is checked

`tools/build.py` stops if any of these fail:

- The regular n-gon, the target shape, every isometry and every point-on-line condition hold in exact arithmetic
  over a real cyclotomic field, with at most two adjoined square roots. The one exception is `11-4`, whose source
  leaves a parameter unstated; it is checked to about 119 digits.
- In both shapes, the directed piece edges cancel in pairs and leave exactly the outline, so the pieces tile it.
- Each piece is a simple polygon. Order and orientation are decided from 130-digit values.
- Meeting-point weights total 2(k - 1), and the angle balance agrees in both shapes.
- No lower bound exceeds an upper bound, and each animated cell shows a record count.

This is computer algebra, not a proof assistant. That the monotiles tile the plane is cited, not checked.
The proofs behind the cited lower bounds are not checked here either.

## Conventions

Lower bounds are kept separate for any cuts, for straight cuts, and for straight cuts with no turning over.
Each is labelled elementary, published (including conference papers), preprint or unrefereed manuscript.
The chart can leave manuscripts out.

## Rebuilding

    python3 -m pip install mpmath==1.3.0 numpy
    python3 tools/update_oeis.py          # OEIS terms
    python3 tools/update_database.py      # counts from Theobald's database and MathWorld
    python3 tools/update_theobald.py      # catalogue of Theobald's database
    python3 tools/build.py                # refine, verify, write site/
    python3 -m unittest discover tests

## Participate

Each page of the viewer has a Participate section that says what would improve that entry, and opens a
[GitHub issue](https://github.com/Liam-moore-0504/Geometric-Dissections-and-Scissors-Congruence/issues) with the pair filled in.
New cuts and bounds need a paper or preprint to cite.

## Adding a result

- **Bound, reference or open problem:** edit `tools/sources.py`. The build rejects uncited problems.
- **Dissection:** it must come from a paper. Add the pieces to `data/seeds.json` as matching corner lists, `src` in the
  polygon and `dst` in the target, then its citation, with the figure number, in `tools/sources.py`.

## Credits and licences

OEIS data: The On-Line Encyclopedia of Integer Sequences, https://oeis.org/, CC BY-SA 4.0.
Piece counts: G. Theobald, [Geometric Dissections Database](http://www.gavin-theobald.uk/HTML/Home.html), and
E. W. Weisstein, [MathWorld](https://mathworld.wolfram.com/RegularPolygonDissection.html).
Individual credits are shown with each dissection.

- **Code** (`tools/`, `tests/`, `.github/`, and the HTML, CSS and JavaScript in `site/`): [MIT](LICENSE), © 2026 Liam Moore.
- **Original text, computed coordinates, equations and animations:** [CC BY 4.0](LICENSE-CC-BY-4.0.txt), © 2026 Liam Moore.
- **Not covered:** OEIS data, which stays under CC BY-SA 4.0; counts, names and links from Theobald's database and MathWorld;
  the dissections and figures of the cited authors; and the cited papers, including Liam Moore's own.
