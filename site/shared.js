const A = window.DISSECTIONS, $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => '&#'+c.charCodeAt(0)+';');
const NAMES = {3:'triangle',4:'square',5:'pentagon',6:'hexagon',7:'heptagon',8:'octagon'};
const shape = t => t === 'rect' ? 'rectangle' : t === 'mono' ? 'monotile' : NAMES[t] || t+'-gon', cap = s => s[0].toUpperCase()+s.slice(1);
const STATUS = {elementary:'elementary',published:'published',preprint:'preprint',manuscript:'unrefereed manuscript',database:'online database'};
const cellOf = (a, b) => typeof b === 'string' ? A.cells[a+'-'+b] : A.cells[Math.max(a, b)+'-'+Math.min(a, b)];
const lowOf = (c, r, ms) => (ms ? c.low : c.lowSafe)[r], onlyMs = (c, r, ms) => ms && c.low[r] > c.lowSafe[r];
const boundText = (c, r, ms) => { const l = lowOf(c, r, ms), u = c.up[r]; return (u == null ? '≥ '+l : l === u ? ''+u : l+'–'+u)+(onlyMs(c, r, ms) ? '†' : ''); };
const a_ = (u, t) => u ? `<a href="${esc(u)}">${t}</a>` : t;
const ref = (k, at) => { const r = A.refs[k]; return a_(r.url, esc(r.text))+(at ? ', '+esc(at) : '')+` <span class="tag">(${STATUS[r.status]})</span>`; };
const cites = L => L.map(([k, at]) => ref(k, at)).join('<br>');
const ruleOk = (rule, sel) => A.strength.indexOf(rule) <= A.strength.indexOf(sel);
/* full citation list for one cell: used by the chart and by the viewer */
function boundsHtml(c, r, ms) {
  const U = c.upper.filter(u => r !== 'noflip' || u.rule === 'noflip').sort((a, b) => a.value-b.value);
  const L = c.lower.filter(b => ruleOk(b.rule, r) && (ms || b.status !== 'manuscript')).sort((a, b) => b.value-a.value).filter((b, i, all) => b.value > 2 || b.value === all[0].value);
  const src = u => u.ref === 'OEIS' ? a_(u.url, 'OEIS '+u.seq)+', '+esc(u.at)+' <span class="tag">(online database)</span>' : u.ref ? (u.id ? a_(A.refs[u.ref].url, esc(A.refs[u.ref].text))+', '+esc(u.at)+` <span class="tag">(${STATUS[A.refs[u.ref].status]})</span>` : a_(u.url, esc(A.refs[u.ref].text))+', '+esc(u.at)+` <span class="tag">(${STATUS[A.refs[u.ref].status]})</span>`) : 'No cut is needed.';
  return `<h3>Upper bounds: dissections known</h3>${U.length ? '<ul class="cites">'+U.map(u => `<li><b>${u.value}</b> ${u.value === 1 ? 'piece' : 'pieces'}${u.rule === 'noflip' ? '' : ', turning over allowed'}. ${u.note ? esc(u.note)+' ' : ''}${src(u)}</li>`).join('')+'</ul>' : `<p>${gapText(c, r)}</p>`}
  <h3>Lower bounds: fewer is impossible</h3><ul class="cites">${L.map(b => `<li><b>${b.value}</b> at least. ${esc(b.text)} <span class="tag">(${STATUS[b.status]}${b.rule === 'curved' ? '' : b.rule === 'polygon' ? ', straight cuts' : ', straight cuts, no turning over'})</span>${b.cites.length ? '<br>'+cites(b.cites) : ''}</li>`).join('')}</ul>`;
}
const theoUrl = (c, r) => { const g = c.upper.filter(u => u.ref === 'GDD' && (r !== 'noflip' || u.rule === 'noflip')).sort((a, b) => a.value-b.value)[0]; return g && g.url; };
/* why a page has no recorded dissection: a gap in the records, never presented as proof that nobody has tried */
const gapText = (c, r) => (c.up.polygon == null ? `<b>No dissection is recorded for this pair.</b> None of the sources used here (OEIS, Theobald’s database, MathWorld and the cited papers) lists one.` : `<b>No dissection without turning pieces over is recorded for this pair</b> in the sources used here.`)+` This is a gap in the records. It does not show that nobody has tried.</p><p>A dissection does exist, because any two polygons of equal area can be cut into each other (the Bolyai–Gerwien theorem; see ${ref('ST', 'Section 1')}). The general problem has also been studied: ${ref('KKU', 'Theorem 2')} bounds the number of pieces when both numbers of sides are large, but gives no count for this particular pair.`;
const ruleOptions = r => A.rules.map(x => `<option value="${x.id}"${x.id === r ? ' selected' : ''}>${esc(x.name)}</option>`).join('');
