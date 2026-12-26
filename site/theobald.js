{
const T = window.THEOBALD, SITE = 'http://www.gavin-theobald.uk/', out = 'target="_blank" rel="noopener"';
const KINDS = {pair: ['One shape into another', ''], copies: ['One shape into several equal copies', ''], mixed: ['A square into two different shapes', ''], three: ['One set of pieces, three shapes', 'The same pieces form each of the three shapes.'],
  locked: ['Locked dissections', 'The pieces interlock, so they hold each other in place. His site does not mark which pieces are turned over in these.'], hole: ['Hole dissections', 'Here the pieces change the shape of a hole in the plane.']};
const PLAIN = {R: 'optimised rectangle', 'R×': 'optimised rectangle', R2: 'domino', 'Rϕ': 'golden rectangle', 'R√2': 'silver rectangle', G: 'Greek cross', L: 'Latin cross'};
const STAR = {5: 'pentagram', 6: 'hexagram', 7: 'heptagram', 8: 'octagram', 9: 'enneagram', 10: 'decagram', 12: 'dodecagram'};
const atoms = s => PLAIN[s] ? [s] : s.split('+').map(x => x.replace(/^\d+×/, ''));
const nameOf = a => PLAIN[a] || (a.includes('/') ? STAR[a.split('/')[0]] || 'star polygon' : shape(+a));
const fmt = (s, k) => PLAIN[s] ? s : s.split('+').map(x => { const m = x.match(/^(\d+×)?(.+)$/), b = k === 'hole' ? '[]' : '{}'; return (m[1] || '')+(PLAIN[m[2]] ? m[2] : b[0]+m[2]+b[1]); }).join('+');
const mon = d => new Date(d+'T00:00').toLocaleDateString('en-GB', {month: 'short', year: 'numeric'}), day = d => new Date(d+'T00:00').toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric'});
const key = a => PLAIN[a] ? [2, 0, a] : a.includes('/') ? [1, +a.split('/')[0]+a.split('/')[1]/100, a] : [0, +a, a];
const rank = i => i.s.flatMap(atoms).map(a => key(a)); T.groups.pair.forEach(i => i.s.sort((a, b) => { const x = key(atoms(a)[0]), y = key(atoms(b)[0]); return x[0]-y[0] || x[1]-y[1]; })); T.groups.pair.sort((x, y) => { const a = rank(x), b = rank(y); for (let j = 0; j < 2; j++) for (let m = 0; m < 2; m++) if (a[j][m] !== b[j][m]) return a[j][m]-b[j][m]; return 0; });
const total = Object.values(T.groups).reduce((s, g) => s+g.length, 0), since = (+T.fetched.slice(0, 4)-1)+T.fetched.slice(4);
$('intro').innerHTML = `Gavin Theobald’s <a href="${SITE}HTML/Home.html" ${out}>Geometric Dissections Database</a> lists ${T.stated ? T.stated+' ' : ''}dissections, most of them his own discoveries${T.updated ? ` (updated ${esc(T.updated)})` : ''}. This page catalogues the ${total} listed in his summary tables.`;
$('kind').innerHTML = '<option value="">All kinds</option>'+Object.entries(KINDS).map(([k, v]) => `<option value="${k}">${v[0]} (${T.groups[k].length})</option>`).join('');
const all = [...new Set(Object.values(T.groups).flat().flatMap(i => i.s.flatMap(atoms)))].sort((a, b) => { const x = key(a), y = key(b); return x[0]-y[0] || x[1]-y[1] || (x[2] < y[2] ? -1 : 1); });
$('shape').innerHTML = '<option value="">Any shape</option>'+all.map(a => `<option value="${a}">${fmt(a)}${a.includes('/') || PLAIN[a] || +a < 9 ? ' '+nameOf(a) : ''}</option>`).join('');
const own = i => { if (i.s.length !== 2) return null; const n = i.s.map(x => x === 'R×' ? 'rect' : +x); const [a, b] = n[0] === 'rect' ? [n[1], n[0]] : n; const c = a && b && cellOf(a, b); return c && c.dissections.length ? `index.html#${a}/${b}/polygon` : null; };
function list() {
  const k0 = $('kind').value, a = $('shape').value; let n = 0;
  $('cats').innerHTML = Object.entries(KINDS).filter(([k]) => !k0 || k === k0).map(([k, [title, text]]) => {
    const L = T.groups[k].filter(i => !a || i.s.some(s => atoms(s).includes(a))); n += L.length; if (!L.length) return '';
    return `<section class="cat"><h2>${title} <span>${L.length}</span></h2>${text ? `<p>${text}</p>` : ''}<div class="cards">${L.map(i => { const o = k === 'pair' && own(i); return `<div class="card"><a href="${esc(i.url)}" ${out} title="${esc(i.s.flatMap(atoms).map(nameOf).join(', '))}"><span class="nm">${esc(i.s.map(s => fmt(s, k)).join(k === 'locked' ? ' = ' : ' – '))}</span><span class="ct">${i.k} pieces${i.flip ? `, or ${i.flip} if turned over` : ''}</span>${i.date && i.date[0] >= since ? `<small>${cap(i.date[1])} ${mon(i.date[0])}</small>` : ''}</a>${o ? `<a href="${o}">Animated here</a>` : ''}</div>`; }).join('')}</div></section>`;
  }).join('') || '<p>No entries match. Choose another shape or kind.</p>';
  $('count').textContent = `${n} ${n === 1 ? 'entry' : 'entries'}`;
}
$('kind').onchange = $('shape').onchange = list; list();
const row = r => `<li>${day(r[0])}: ${esc(r[1].toLowerCase())} ${esc(r[2])} <a href="${esc(r[4])}" ${out}>${esc(r[3])}</a></li>`;
$('recent').innerHTML = `<ul class="cites">${T.recent.slice(0, 10).map(row).join('')}</ul><details><summary>Earlier changes</summary><ul class="cites">${T.recent.slice(10).map(row).join('')}</ul></details>`;
const links = L => L.map(([p, t]) => `<li><a href="${SITE}HTML/${p}.html" ${out}>${t}</a></li>`).join('');
$('methods').innerHTML = links([['Introduction', 'Introduction'], ['P-Strips', 'P strips'], ['PP-Dissections', 'PP strip dissections'], ['PP2-Dissections', 'PP2 strip dissections'], ['T-Strips', 'T strips'], ['PT-Dissections', 'PT strip dissections'], ['PT2-Dissections', 'PT2 strip dissections'], ['TT1-Dissections', 'TT1 strip dissections'], ['TT2-Dissections', 'TT2 strip dissections'], ['TT22-Dissections', 'TT22 strip dissections'], ['StripsFromTessellations', 'Strips from tessellations'], ['VariableStrips', 'Variable strips'], ['OverlaidTessellations', 'Overlaid tessellations'], ['CompletedTessellations', 'Completed tessellations'], ['TessellationsFromStrips', 'Tessellations from strips'], ['VariableTessellations', 'Variable tessellations'], ['LockedIntro', 'Locked dissections'], ['HoleIntro', 'Hole dissections']]);
$('more').innerHTML = links([['TriangleSeries', 'Triangle to a series of polygons'], ['SquareSeries', 'Square to a series of polygons'], ['HexagonSeries', 'Hexagon to a series of polygons'], ['4Way', 'Four-way dissections'], ['GlobularCross', 'Curved crosses'], ['3D', '3D dissections'], ['Spherical', 'Spherical dissections'], ['Surface', 'Surface dissections'], ['Other', 'Other dissections'], ['Bibliography', 'Bibliography'], ['History', 'Full history of changes']]);
$('asof').textContent = `Theobald’s site fetched ${T.fetched}.`;
}
