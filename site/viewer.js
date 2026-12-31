{
const NS = 'http://www.w3.org/2000/svg';
const COL = ['#a9c7ff','#ffc4b0','#a6e3c8','#d6c2ff','#ffe08f','#ffb9d8','#a4e4ee','#cde69c','#c9d1dc','#f2c79f'];
const still = matchMedia('(prefers-reduced-motion: reduce)'), narrow = matchMedia('(max-width: 640px)');
let n = 10, t = 'rect', rule = 'polygon', cell, d, geo, p = 1, raf = 0, sel = null;

const el = (t, a, parent) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); parent && parent.append(e); return e; };
const box = P => { const x = P.map(q => q[0]), y = P.map(q => q[1]); return [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)]; };
const pts = P => P.map(q => q[0].toFixed(5)+','+(-q[1]).toFixed(5)).join(' ');
const mean = P => [P.reduce((s, q) => s+q[0], 0)/P.length, P.reduce((s, q) => s+q[1], 0)/P.length];
const ease = t => t < .5 ? 4*t*t*t : 1-Math.pow(2-2*t, 3)/2, clamp = t => Math.max(0, Math.min(1, t));

/* Every piece is carried by one isometry. A turned-over piece spins in 3D about a line in its plane. */
function pose(q, t, P = q.src) {
  const c0 = q.c0, c1 = q.c1, u = ease(t), a = q.turn*Math.PI/180;
  const cx = c0[0]+(c1[0]-c0[0])*u, cy = c0[1]+(c1[1]-c0[1])*u;
  return P.map(v => {
    const x = v[0]-c0[0], y = v[1]-c0[1]; let X, Y;
    if (q.flip) { const h = a/2, C = Math.cos(h), S = Math.sin(h), l = x*C+y*S, m = (-x*S+y*C)*Math.cos(Math.PI*u); X = l*C-m*S; Y = l*S+m*C; }
    else { const C = Math.cos(a*u), S = Math.sin(a*u); X = x*C-y*S; Y = x*S+y*C; }
    return [X+cx, Y+cy];
  });
}

function setup() {
  const s = $('stage'); s.textContent = ''; sel = null;
  const b = box(d.source), t = box(d.target), pad = .1*Math.max(b[2]-b[0], b[3]-b[1]), w0 = b[2]-b[0], w1 = t[2]-t[0], h0 = b[3]-b[1], h1 = t[3]-t[1], gap = .22*Math.max(w0, h0);
  const off = narrow.matches ? [(b[0]+b[2]-t[0]-t[2])/2, b[1]-gap-t[3]] : [b[2]+gap-t[0], (b[1]+b[3]-t[1]-t[3])/2];
  const mv = P => P.map(q => [q[0]+off[0], q[1]+off[1]]), T = mv(d.target), all = box(d.source.concat(T));
  s.setAttribute('viewBox', [all[0]-pad, -all[3]-pad, all[2]-all[0]+2*pad, all[3]-all[1]+2*pad].join(' '));
  const lw = .006*Math.max(w0, h0, w1, h1);
  const ghost = (P, o) => el('polygon', {points: pts(P), class: o ? 'frame' : 'slot', 'stroke-width': lw*(o ? .9 : .7), 'stroke-linejoin': 'round'}, s);
  geo = {pieces: d.pieces.map((q, i) => ({...q, i, dst: mv(q.dst)}))};
  ghost(d.source, 1); ghost(T, 1);
  for (const q of geo.pieces) { ghost(q.src); ghost(q.dst); q.c0 = mean(q.src); q.c1 = mean(q.dst); }
  geo.whole = el('g', {}, s);
  // later pieces are drawn on top while they travel; far pieces go first
  const order = [...geo.pieces].sort((a, b) => b.c0[0]-a.c0[0]);
  order.forEach((q, k) => { q.rank = k; q.g = el('g', {}, geo.whole); q.el = el('polygon', {class: 'piece', fill: COL[q.i%COL.length], 'stroke-width': lw*1.1, 'stroke-linejoin': 'round'}, q.g); q.tips = tips(q, lw); });
  geo.cover = el('polygon', {points: pts(d.source), fill: COL[0]}, s);
  geo.links = el('g', {'pointer-events': 'none'}, s);
  geo.labels = el('g', {'font-size': lw*6.5, 'stroke-width': lw*2, 'text-anchor': 'middle', 'dominant-baseline': 'central'}, s);
  const dense = d.nodes.length > (narrow.matches ? 9 : 16);              // crowded figures name the sources on click only
  const dotBox = (q, o) => [q.x+o[0]-lw*3.5, -(q.y+o[1])-lw*3.5, q.x+o[0]+lw*3.5, -(q.y+o[1])+lw*3.5], taken = [...d.nodes.map(q => dotBox(q, [0, 0])), ...d.tnodes.map(q => dotBox(q, off))];
  const tag = (q, o, c, to) => {
    const x = q.x-c[0], y = q.y-c[1], L = Math.hypot(x, y), w = L > .05 ? [x/L, y/L] : [0, 1], X = q.x+o[0], Y = -(q.y+o[1]);
    const g = el('g', {class: 'pt', tabindex: 0, role: 'button', 'aria-label': to ? `${q.name}, made from ${to.map(z => z.from).join(', ')}` : `${q.name}: show where it goes`}, geo.labels);
    if (!to) g.style.setProperty('--h', hue(q.name));
    el('circle', {cx: X, cy: Y, r: lw*6, fill: 'transparent'}, g); el('circle', {class: 'ring', cx: X, cy: Y, r: lw*5.2, 'stroke-width': lw*.9}, g);
    const from = to ? [...new Set(to.map(z => z.from))] : [], two = to && !dense && from.length, f1 = lw*6.5, f2 = lw*5.6;
    const W = Math.max(q.name.length*f1*.62, two ? from.join(' ').length*f2*.6 : 0)/2, H = (two ? f1+f2*1.1 : f1)/2, a0 = Math.atan2(-w[1], w[0]);
    let best;                                                               // first clear spot around the point, preferring outwards
    for (const far of [1, 1.5]) for (const da of [0, .5, -.5, 1, -1, 1.6, -1.6, 2.3, -2.3, 3.1]) {
      const a = a0+da, ux = Math.cos(a), uy = Math.sin(a), k = lw*5*far+Math.min(W/Math.max(Math.abs(ux), .01), H/Math.max(Math.abs(uy), .01)), x = X+ux*k, y = Y+uy*k, b = [x-W, y-H, x+W, y+H];
      const hit = taken.reduce((s, c) => s+Math.max(0, Math.min(b[2], c[2])-Math.max(b[0], c[0]))*Math.max(0, Math.min(b[3], c[3])-Math.max(b[1], c[1])), 0)/lw/lw, cost = hit+Math.abs(da)*2+(far-1)*6;
      if (!best || cost < best.cost) best = {x, y, b, cost};
    }
    taken.push(best.b);
    const t = el('text', {x: best.x, y: best.y-(two ? f2*.52 : 0), class: to ? 'r' : 'v'}, g); t.textContent = q.name;
    if (two) { const u = el('text', {x: best.x, y: best.y+f1*.52, 'font-size': f2}, g); from.forEach((n, i) => { const z = el('tspan', {class: 'v'}, u); z.style.setProperty('--h', hue(n)); z.textContent = (i ? ' ' : '')+n; }); }
    const go = () => { const same = lnk && lnk.g === g; unlink(); if (!same) link(q, g, !!to, off, lw); draw(); };
    g.onclick = go; g.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
  };
  d.nodes.forEach(q => tag(q, [0, 0], mean(d.source))); d.tnodes.forEach(q => tag(q, off, mean(d.target), moves().filter(z => z.to === q.name)));
  geo.dots = el('g', {}, s);
  geo.focus = el('g', {'pointer-events': 'none'}, s); s.insertBefore(geo.focus, geo.dots);
  const dot = (m, o, key) => {
    const c = el('g', {class: 'dot', transform: `translate(${m.x+o[0]} ${-(m.y+o[1])})`, tabindex: 0, role: 'button', 'aria-pressed': false, 'aria-label': `${KIND[m.where][1]} ${m.name}: ${sumText(m)}`}, geo.dots), r = lw*3.1;
    el('circle', {r: lw*6, fill: 'transparent'}, c);                      // larger area to click
    el('path', {class: 'halo', d: MARK[m.where](r*1.75), fill: 'none', 'stroke-width': lw*.9}, c);
    el('path', {d: MARK[m.where](r), class: 'mark', fill: KIND[m.where][0], 'stroke-width': lw, 'stroke-linejoin': 'round'}, c);
    const go = () => sel && sel.c === c ? (unpick(), draw()) : pick(m, o, key, c, lw);
    c.onclick = go; c.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
  };
  d.meetSource.forEach(m => dot(m, [0, 0], 'src')); d.meetTarget.forEach(m => dot(m, off, 'dst'));
}
const sumText = m => m.angles.map(a => a[1]+'°').join(' + ')+' = '+m.full+'°';

/* every point of the polygon has its own colour; piece corners carry that colour to the target */
let lnk = null;
const hue = name => { const i = d.nodes.findIndex(q => q.name === name); return Math.round((250+i*137.508)%360); };
const moves = () => d.pieces.flatMap((q, k) => q.names.map((n, i) => ({from: n, to: q.tnames[i], k})));
const nm = n => `<b class="v" style="--h:${hue(n)}">${n}</b>`;
function tips(q, lw) {
  const P = q.src, L = P.length;
  return P.map((c, i) => {
    const a = P[(i+1)%L], b = P[(i+L-1)%L], la = Math.hypot(a[0]-c[0], a[1]-c[1]), lb = Math.hypot(b[0]-c[0], b[1]-c[1]), r = Math.min(lw*4.2, .42*la, .42*lb);
    const t0 = Math.atan2(a[1]-c[1], a[0]-c[0]); let w = Math.atan2(b[1]-c[1], b[0]-c[0])-t0; while (w <= 0) w += 2*Math.PI;
    const n = Math.max(3, Math.ceil(w/.2)), e = el('polygon', {class: 'tip'}, q.g); e.style.setProperty('--h', hue(q.names[i]));
    return {el: e, P: [c, ...Array.from({length: n+1}, (_, j) => [c[0]+r*Math.cos(t0+w*j/n), c[1]+r*Math.sin(t0+w*j/n)])]};
  });
}
function unlink() { if (!lnk) return; geo.links.textContent = ''; lnk.g.classList.remove('on'); $('stage').classList.remove('linked'); lnk = null; }
function link(q, g, isTarget, off, lw) {
  stop(); lnk = {g, p}; g.classList.add('on'); $('stage').classList.add('linked');
  const L = moves().filter(z => (isTarget ? z.to : z.from) === q.name), seen = new Set(), at = (N, n, o) => { const z = N.find(e => e.name === n); return [z.x+o[0], -(z.y+o[1])]; };
  for (const z of L) {
    if (seen.has(z.from+z.to)) continue; seen.add(z.from+z.to);
    const A0 = at(d.nodes, z.from, [0, 0]), B = at(d.tnodes, z.to, off), dx = B[0]-A0[0], dy = B[1]-A0[1], c = [(A0[0]+B[0])/2+dy*.16, (A0[1]+B[1])/2-dx*.16];
    const e = el('g', {class: 'lk'}, geo.links); e.style.setProperty('--h', hue(z.from));
    el('path', {d: `M${A0}Q${c} ${B}`, fill: 'none', 'stroke-width': lw*1.4, 'stroke-linecap': 'round'}, e);
    const t = Math.atan2(B[1]-c[1], B[0]-c[0]), h = lw*5, w = f => [B[0]-h*Math.cos(t+f), B[1]-h*Math.sin(t+f)];
    el('circle', {cx: A0[0], cy: A0[1], r: lw*2.2}, e); el('polygon', {points: `${B} ${w(.42)} ${w(-.42)}`}, e);
  }
  lnk.list = L; const sw = k => `<span class="chip"><span class="sw" style="background:${COL[k%COL.length]}"></span> piece ${k+1}</span>`;
  $('readout').innerHTML = (isTarget ? L.length ? `<b>${q.name}</b> is made from `+L.map(z => `${nm(z.from)} (${sw(z.k)})`).join(', ') : `<b>${q.name}</b> lies on the edge of a piece` : `${nm(q.name)} goes to `+L.map(z => `<b>${z.to}</b> (${sw(z.k)})`).join(', '))+'. Click the point again to clear it.';
}

/* meeting points: colour and marker by position; a click shows the angles that meet there */
const KIND = {vertex: ['#7b2ff7', 'Corner point'], side: ['#0077d9', 'Side point'], interior: ['#e0115f', 'Interior point']};
const MARK = {
  vertex: r => `M0 ${-r*1.25}L${r*1.25} 0L0 ${r*1.25}L${-r*1.25} 0Z`, side: r => `M${-r} ${-r}H${r}V${r}H${-r}Z`,
  interior: r => `M${-r} 0A${r} ${r} 0 1 1 ${r} 0A${r} ${r} 0 1 1 ${-r} 0Z`,
};
function unpick() { if (!sel) return; sel.c.classList.remove('on'); sel.c.setAttribute('aria-pressed', false); geo.focus.textContent = ''; geo.pieces.forEach(q => q.g.removeAttribute('opacity')); sel = null; }
function pick(m, o, key, c, lw) {
  stop(); unpick(); p = key === 'src' ? 1 : max();                         // show the shape this point belongs to
  sel = {m, c, p}; c.classList.add('on'); c.setAttribute('aria-pressed', true);
  const X = [m.x, m.y], used = m.angles.map(a => a[0]), W = m.angles.map(([k, a]) => {
    const q = d.pieces[k], P = q[key], i = P.findIndex(v => Math.hypot(v[0]-X[0], v[1]-X[1]) < 1e-6); let u, v;
    if (i >= 0) { u = P[(i+1)%P.length]; v = P[(i+P.length-1)%P.length]; }  // corner of the piece
    else P.forEach((e, j) => { const b = P[(j+1)%P.length], L = Math.hypot(b[0]-e[0], b[1]-e[1]), h = ((b[0]-e[0])*(X[1]-e[1])-(b[1]-e[1])*(X[0]-e[0]))/L, t = ((X[0]-e[0])*(b[0]-e[0])+(X[1]-e[1])*(b[1]-e[1]))/L/L; if (Math.abs(h) < 1e-6 && t > 0 && t < 1) { u = b; v = e; } });
    if (q.flip && key === 'dst') [u, v] = [v, u];                           // turning over reverses the corner order
    const t0 = Math.atan2(u[1]-X[1], u[0]-X[0]); return {k, a, t0, t1: t0+(+a)*Math.PI/180, len: Math.min(Math.hypot(u[0]-X[0], u[1]-X[1]), Math.hypot(v[0]-X[0], v[1]-X[1]))};
  });
  const r = Math.max(lw*9, Math.min(lw*20, .6*Math.min(...W.map(w => w.len)))), at = (t, R) => [X[0]+o[0]+R*Math.cos(t), -(X[1]+o[1]+R*Math.sin(t))];
  sel.wedges = W;
  for (const w of W) {
    const A0 = at(w.t0, r), A1 = at(w.t1, r), mid = at((w.t0+w.t1)/2, r+lw*7);
    el('path', {d: `M${at(0, 0)}L${A0}A${r} ${r} 0 ${w.t1-w.t0 > Math.PI+1e-9 ? 1 : 0} 0 ${A1}Z`, class: 'wedge', fill: COL[w.k%COL.length], 'stroke-width': lw, 'stroke-linejoin': 'round'}, geo.focus);
    el('text', {x: mid[0], y: mid[1], 'font-size': lw*6.5, 'stroke-width': lw*1.8, 'text-anchor': 'middle', 'dominant-baseline': 'central'}, geo.focus).textContent = w.a+'°';
  }
  draw(); geo.pieces.forEach(q => q.g.setAttribute('opacity', used.includes(q.i) ? 1 : .25));
  const why = {interior: 'It is an interior point, so the angles sum to 360°', side: 'It lies on a side, so the angles sum to 180°', vertex: `It is a corner of the ${shape(key === 'src' ? d.n : d.t)}, so the angles sum to the interior angle there`}[m.where];
  $('readout').innerHTML = `<b>${KIND[m.where][1]} ${m.name}, in the ${shape(key === 'src' ? d.n : d.t)}:</b> `+m.angles.map(([k, a]) => `<span class="chip"><span class="sw" style="background:${COL[k%COL.length]}"></span> piece ${k+1}: ${a}°</span>`).join(' + ')+` = <b>${m.full}°</b><br>${why}. Click the point again to clear it.`;
}

/* p: 0 = uncut, 1 = pieces shown, 1+j = first j pieces have moved */
const max = () => d.k+1;
function draw() {
  if (!d) return;
  if (lnk && (p !== lnk.p || !$('labels').checked || $('dots').checked)) unlink();
  if (sel && (p !== sel.p || !$('dots').checked)) unpick();
  geo.cover.setAttribute('opacity', clamp(1-p));
  geo.cover.setAttribute('pointer-events', 'none');
  let moving = null;
  for (const q of geo.pieces) {
    const t = clamp(p-1-q.rank); q.el.setAttribute('points', pts(pose(q, t))); for (const z of q.tips) z.el.setAttribute('points', pts(pose(q, t, z.P)));
    if (t > 0 && t < 1) moving = q;
    q.el.style.stroke = t > 0 && t < 1 ? COL[q.i%COL.length] : '';           // no background-coloured edge while it moves
  }
  if (moving && geo.whole.lastChild !== moving.g) geo.whole.append(moving.g);
  const names = $('labels').checked && !$('dots').checked; geo.labels.style.display = names ? '' : 'none'; $('stage').classList.toggle('names', names); $('names').style.display = names ? '' : 'none';
  $('legend').style.display = $('dots').checked ? '' : 'none';
  geo.dots.style.display = $('dots').checked ? '' : 'none';
  $('scrub').value = 1000*p/max(); $('back').disabled = p <= 0; $('next').disabled = p >= max();
  if (lnk) return;
  if (!$('dots').checked || moving) $('readout').textContent = moving ? moveText(moving) : p <= 0 ? `A regular ${shape(d.n)} with sides of length 1.` : p >= max() ? `Done: ${d.k} pieces form the ${shape(d.t)}.` : p < 1 ? 'Cutting.' : p === 1 ? $('labels').checked ? 'The cuts. Click any point to see where it goes, or press Play.' : 'The cuts. Press Play to move the pieces.' : `${Math.round(p)-1} of ${d.k} pieces moved.`;
  else if (!sel) $('readout').textContent = 'Click a coloured point to see the angles that meet there.';
}
const num = v => (Math.abs(v) < 5e-4 ? 0 : v).toFixed(3).replace('-', '−'), ang = v => { const r = Math.round(v*100)/100; return String(Math.abs(r)).replace('-', '−'); };
const moveText = q => 'Piece '+(q.i+1)+': '+(q.flip ? 'turn it over and slide.' : Math.abs(q.turn) < .005 ? 'slide, no rotation.' : `rotate ${ang(q.turn)}° ${Math.abs(Math.abs(q.turn)-180) < .005 ? '' : q.turn > 0 ? 'anticlockwise ' : 'clockwise '}and slide.`);
const stop = () => { cancelAnimationFrame(raf); raf = 0; $('play').textContent = 'Play'; };
function run(to) {
  stop();
  if (still.matches) { p = to; return draw(); }
  let last = performance.now(); $('play').textContent = 'Pause';
  const speed = Math.max(.9, max()/9);     // pieces per second; long dissections still end in about 9 s
  const tick = now => {
    const s = (now-last)/1000*speed; last = now;
    p = p < to ? Math.min(to, p+s) : Math.max(to, p-s); draw();
    if (p === to) stop(); else raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick);
}
$('play').onclick = () => { if (raf) return stop(); if (p >= max()) p = 1; run(still.matches ? Math.min(max(), Math.floor(p)+1) : max()); };
$('next').onclick = () => run(Math.min(max(), Math.floor(p+1e-6)+1));
$('back').onclick = () => run(Math.max(0, Math.ceil(p-1e-6)-1));
$('scrub').oninput = e => { stop(); p = e.target.value/1000*max(); draw(); };
$('dots').onchange = $('labels').onchange = () => { if (d) draw(); };
narrow.onchange = () => { if (d) { setup(); draw(); } };


/* selection: polygon, target, type of dissection */
const ns = Array.from({length: 18}, (_, i) => i+3), usable = (c, r) => c.dissections.filter(i => r !== 'noflip' || !A.dissections[i].flips);
function selects() {
  $('n').innerHTML = ns.map(i => `<option value="${i}"${i === n ? ' selected' : ''}>${i < 9 ? shape(i)+' ('+i+' sides)' : i+'-gon'}</option>`).join('');
  $('t').innerHTML = [...ns.filter(i => i !== n), 'rect', 'mono'].filter(x => cellOf(n, x)).map(x => { const k = cellOf(n, x).dissections.length; return `<option value="${x}"${x === t ? ' selected' : ''}>${typeof x === 'number' && x < 9 ? shape(x)+' ('+x+' sides)' : shape(x)}${k ? ' ▶' : cellOf(n, x).up.polygon == null ? ' (no record)' : ''}</option>`; }).join('');
  $('rule').innerHTML = A.rules.map(r => { const k = usable(cell, r.id).length; return `<option value="${r.id}"${r.id === rule ? ' selected' : ''}>${esc(r.name)} (${k ? k+' animated' : 'not animated'})</option>`; }).join('');
}
const deg = v => String(Math.round(v*1e4)/1e4).replace('-', '−'), dec = v => (Math.abs(v) < 5e-11 ? 0 : v).toFixed(8).replace('-', '−');
const V = s => `<i class="v">${s}</i>`, val = (e, x) => e ? `${esc(e)}<br><span class="tag">≈ ${dec(x)}</span>` : dec(x);
const ptsTable = L => `<div class="scroll"><table><thead><tr><th>Point</th><th>${V('x')}</th><th>${V('y')}</th></tr></thead><tbody>${L.map(q => `<tr><td>${q.name[0] === 'R' ? q.name : nm(q.name)}</td><td>${val(q.ex, q.x)}</td><td>${val(q.ey, q.y)}</td></tr>`).join('')}</tbody></table></div>`;
const lineEq = c => { const s = (v, first) => (v < 0 ? (first ? '−' : ' − ') : (first ? '' : ' + '))+Math.abs(v).toFixed(8); return Math.abs(c.a) < 1e-9 ? `${V('y')} = ${dec(c.c/c.b)}` : Math.abs(c.b) < 1e-9 ? `${V('x')} = ${dec(c.c/c.a)}` : `${s(c.a, 1)} ${V('x')}${s(c.b)} ${V('y')} = ${dec(c.c)}`; };
function mapText(q, i) {
  const rot = Math.abs(q.turn) < 1e-7 ? '' : `e<sup>iθ</sup> `, z = q.flip ? 'z̄' : 'z', T = V('T')+`<sub>${i+1}</sub>`;
  const m = q.map, sh = q.map ? [m[2], m[3]] : q.shift.map(dec), zero = q.shift.every(v => Math.abs(v) < 1e-9);
  return `${T}(${V('z')}) = ${rot}${V(z)}${zero ? '' : ' + τ'}${rot ? `<br>θ = ${deg(q.turn)}°${m ? `, e<sup>iθ</sup> = (${esc(m[0])}) + i(${esc(m[1])})` : ''}` : ''}${zero ? '' : `<br>τ = (${sh.map(esc).join(', ')})`}${q.centre ? `<br><span class="tag">rotation about (${q.centre.map(v => dec(v)).join(', ')})</span>` : ''}`;
}
const tex = s => esc2(s).replace(/−/g, '-').replace(/cos\((\d*)π\/(\d+)\)/g, (_, a, b) => `\\cos\\tfrac{${a}\\pi}{${b}}`).replace(/√(\d+)/g, '\\sqrt{$1}').replace(/(^|[\s(-])(\d+)\/(\d+)/g, '$1\\tfrac{$2}{$3}').replace(/·/g, '\\,');
const esc2 = s => String(s), DEFTEX = {'s = √(√3/4)': 's=\\sqrt{\\sqrt3/4}', 's = √(2 cot π/8)': 's=\\sqrt{2\\cot(\\pi/8)}', 'u = √(√3/4 − 3/16)': 'u=\\sqrt{\\sqrt3/4-3/16}'};
function latex() {
  const P = s => s.replace(/(\d+)$/, '_{$1}'), co = q => q.ex ? `\\bigl(${tex(q.ex)},\\ ${tex(q.ey)}\\bigr)` : `(${q.x},\\ ${q.y})`, L = [];
  L.push(`% ${shape(d.n)} to ${shape(d.t)}, ${d.k} pieces`, ...d.cite.map(([k, at]) => `% Source: ${A.refs[k].text}, ${at}`));
  if (d.defs.length) L.push(`Put $${d.defs.map(x => DEFTEX[x]).join('$ and $')}$.`);
  L.push('\\begin{align*}', d.nodes.map(q => `${P(q.name)}&=${co(q)}`).join('\\\\\n'), '\\end{align*}', 'Cuts: '+d.cuts.map(c => `$[${P(c.nodes[0])},${P(c.nodes.at(-1))}]$`).join(', ')+'.');
  L.push('\\begin{align*}', d.pieces.map((q, i) => `A_{${i+1}}&=${q.names.map(P).join('')},& T_{${i+1}}(z)&=${q.map ? `\\bigl(${tex(q.map[0])}+i\\bigl(${tex(q.map[1])}\\bigr)\\bigr)` : `e^{${q.turn}^\\circ i}`}${q.flip ? '\\bar z' : 'z'}+${q.map ? `\\bigl(${tex(q.map[2])}\\bigr)+i\\bigl(${tex(q.map[3])}\\bigr)` : `(${q.shift[0]})+i(${q.shift[1]})`}`).join('\\\\\n'), '\\end{align*}');
  return L.join('\n').replace(/π/g, '\\pi');
}
function math() {
  let h = '';
  if (d) {
    const Q = d.nodes.filter(q => q.name[0] === 'Q'), Pn = d.nodes.filter(q => q.name[0] === 'P'), mark = i => `<span class="sw" style="background:${COL[i%COL.length]}"></span> ${V('A')}<sub>${i+1}</sub>`;
    h += `<h2>Mathematics of the dissection</h2>${d.note ? `<p class="box">${esc(d.note)}</p>` : ''}
    <p class="note">Coordinates, labels and equations below are computed from the cited figure or text. They are not quoted from the source, and the labels may differ from the source’s.</p>
    <p><button id="tex">Copy as LaTeX</button> <a href="certificates/${d.id}.json" download>Download 100-digit certificate</a></p>
    <h3>1. The polygon</h3>
    <p>Identify the plane with ${V('ℂ')}. The regular ${shape(d.n)} has sides of length 1 and centre 0, with vertices ${V('P')}<sub>1</sub>, …, ${V('P')}<sub>${d.n}</sub> anticlockwise and side ${V('P')}<sub>1</sub>${V('P')}<sub>2</sub> at the bottom.</p>
    <p class="formula">${V('P')}<sub>k</sub> = ${V('R')} exp(iπ(−1/2 + (2k − 3)/${d.n})), &nbsp; ${V('R')} = 1/(2 sin π/${d.n}), &nbsp; area = (${d.n}/4) cot π/${d.n} = ${dec(d.area)}</p>
    ${d.defs.length ? `<p class="formula">Below, ${d.defs.map(esc).join(' and ')}.</p>` : ''}
    <details><summary>Coordinates of the vertices</summary>${ptsTable(Pn)}</details>
    ${Q.length ? `<h3>2. Points where cuts end, bend or meet</h3>${ptsTable(Q)}` : '<h3>2. Points where cuts end, bend or meet</h3><p>All cuts run between vertices.</p>'}
    <h3>3. The cuts</h3><p>Each row is a maximal straight segment inside the polygon.</p>
    <div class="scroll"><table><thead><tr><th>Segment</th><th>Through</th><th>Line</th><th>Length</th></tr></thead><tbody>${d.cuts.map(c => `<tr><td>[${c.nodes[0]}, ${c.nodes.at(-1)}]</td><td>${c.nodes.slice(1, -1).join(', ')}</td><td>${lineEq(c)}</td><td>${dec(c.length)}</td></tr>`).join('')}</tbody></table></div>
    <h3>4. The pieces and their isometries</h3><p>Piece ${V('A')}<sub>i</sub> is the polygon with the listed vertices. ${d.flips ? `A bar marks complex conjugation: that piece is turned over.` : 'No piece is turned over.'}</p>
    <div class="scroll"><table><thead><tr><th>Piece</th><th>Vertices</th><th>Isometry</th><th>Each vertex goes to</th></tr></thead><tbody>${d.pieces.map((q, i) => `<tr><td>${mark(i)}</td><td class="w">${q.names.map(nm).join(' ')}<br><span class="tag">angles ${q.angles.map(a => a+'°').join(', ')}</span></td><td>${mapText(q, i)}</td><td class="w">${q.names.map((x, j) => `<span class="chip">${nm(x)} → ${q.tnames[j]}</span>`).join(', ')}</td></tr>`).join('')}</tbody></table></div>
    <h3>5. The ${shape(d.t)}</h3>${d.dims ? `<p class="formula">${esc(d.dims)}, &nbsp; area ${dec(d.area)}</p>` : ''}
    <details><summary>Coordinates of all points in the ${shape(d.t)}</summary>${ptsTable(d.tnodes)}</details>
    <h3>6. Why this is a dissection</h3>
    <p><b>Claim.</b> The pieces tile the ${shape(d.n)}, and their images ${V('T')}<sub>i</sub>(${V('A')}<sub>i</sub>) tile the ${shape(d.t)}.</p>
    <p><b>Proof.</b> Each ${V('T')}<sub>i</sub> has |e<sup>iθ</sup>| = 1 and sends the listed vertices to the listed images. In both shapes, split the anticlockwise edges of the pieces at every labelled point. Each interior edge then occurs once in each direction, and the uncancelled edges form the outline. So the winding numbers of the pieces add up to that of the outline. Each piece is a simple polygon, so almost every point of the shape lies in exactly one piece. ${V('∎')}</p>
    <p>${d.identities ? `All ${d.identities} equations used (points on lines, equal lengths, right angles where required, images of vertices) were verified by computer algebra in exact arithmetic, over ${d.defs.length ? 'an extension of ' : ''}the real cyclotomic field containing cos π/${d.n}${d.defs.length ? ' by the square roots defined above' : ''}. Orders and orientations were decided from 130-digit values.` : `This one is a numerical verification, not an exact proof: the equations hold to about ${d.digits} digits.`}${d.t === 'mono' ? ' That the final shape tiles the plane is taken from the source and is not verified here.' : ''}</p>
    <h3>7. Angle balance</h3><p>A point in s pieces has weight s − 2 inside a shape and s − 1 on its boundary. The weights add up to 2(k − 1) = ${2*(d.k-1)} in both shapes, by Euler’s formula.</p>
    <div class="scroll"><table><thead><tr><th>In the ${shape(d.n)}</th><th>In the ${shape(d.t)}</th></tr></thead><tbody><tr>${[d.meetSource, d.meetTarget].map(M => '<td>'+M.map(m => m.name+': '+esc(sumText(m))).join('<br>')+'</td>').join('')}</tr></tbody></table></div>
    <p>Count each convex corner of a piece as +1 at its angle, and each reflex corner ψ as −1 at 360° − ψ. Both shapes must give the same signed list:</p>
    <p class="formula">${d.balance.map(b => `${b[0]}° × ${String(b[1]).replace('-', '−')}`).join(', &nbsp;')}</p><p class="cites" style="padding:0">Source: ${ref('P1', 'Lemma 2.3 and Theorem 3.3')}</p>`;
  }
  h += `<h2 style="margin-top:40px">Bounds and citations</h2><p>Bounds shown: ${boundText(cell, rule, true)}, for ${esc(A.rules.find(r => r.id === rule).name.toLowerCase())}.${onlyMs(cell, rule, true) ? ' † The lower bound rests on an unrefereed manuscript.' : ''}</p>`+boundsHtml(cell, rule, true);
  $('math').innerHTML = h;
  if (d) $('tex').onclick = async e => { const b = e.target; try { await navigator.clipboard.writeText(latex()); b.textContent = 'Copied'; } catch { const x = document.createElement('textarea'); x.value = latex(); x.rows = 12; x.style.width = '100%'; b.parentNode.after(x); x.select(); b.textContent = 'Select and copy below'; } };
}
/* what would improve the page being shown, worked out from its own bounds */
const ISSUES = 'https://github.com/Liam-moore-0504/Geometric-Dissections-and-Scissors-Congruence/issues/new';
const pieces = k => k+(k === 1 ? ' piece' : ' pieces');
function participate() {
  const u = cell.up[rule], l = cell.low[rule], from = shape(d ? d.n : n), to = shape(d ? d.t : t), pair = `${cap(from)} to ${to}`, kind = A.rules.find(r => r.id === rule).name;
  const link = (text, topic, ask) => a_(ISSUES+'?title='+encodeURIComponent(`${pair}: ${topic}`)+'&body='+encodeURIComponent(`Page: ${location.origin+location.pathname}#${[n, t, rule, ...(d ? [d.id] : [])].join('/')}\nType of dissection: ${kind}\nBounds shown: ${boundText(cell, rule, true)}\n\n${ask}\n`), text);
  const cuts = 'Link to the paper or preprint, and figure number:\nNumber of pieces, and how many are turned over:\nCorners of each piece in both shapes, if you have them:\nWho found it:', proof = 'Link to the paper or preprint, and theorem number:\nWhat it proves, and for which kinds of pieces:';
  const L = [], add = (h, text, a) => L.push(`<dt>${h}</dt><dd>${text} ${a}</dd>`);
  if (u == null) add('Find a dissection', 'None is recorded for this pair, so any number of pieces would be a first entry.', link('Send a dissection', 'first dissection', cuts));
  else if (u > l) add('Use fewer pieces', `The record is ${u}. A dissection with ${u-1 > l ? u-1+' or fewer' : pieces(l)} would beat it.`, link('Send a dissection', 'fewer pieces', cuts));
  else if (u > 1) add('Find another way', `${pieces(u)} is the best possible${onlyMs(cell, rule, true) ? ' if the manuscript cited below is right' : ''}. A different dissection with ${u} can be shown beside ${d ? 'this one' : 'the record'}.`, link('Send a dissection', 'another dissection', cuts));
  if (u == null || u > l) add('Raise the lower bound', `It is ${l}. A proof that ${pieces(l)} cannot work would raise it${u === l+1 ? ' and settle this pair' : ''}.`, link('Send a proof', 'better lower bound', proof));
  if (onlyMs(cell, rule, true)) { const keys = [...new Map(cell.lower.filter(b => b.status === 'manuscript' && b.value === l && ruleOk(b.rule, rule)).flatMap(b => b.cites).map(c => [c.join(), c])).values()]; add('Check a proof', `The lower bound marked † has not been refereed. Read it and say what you find, right or wrong: ${keys.map(c => ref(...c)).join('; ')}.`, link('Report on the proof', 'check of the lower bound', 'Paper and theorem checked:\nWhat I found:')); }
  add('Correct this page', 'Wrong count, missing credit, broken link or older source.', link('Report a mistake', 'correction', 'What is wrong:\nSource for the correction:'));
  const near = Object.values(A.cells).filter(c => c !== cell && c.up[rule] != null && c.up[rule]-c.low[rule] === 1);
  $('participate').innerHTML = `<h2 id="part-h">Participate</h2><p>Ways to improve the entry for ${esc(from)} to ${esc(to)} (${esc(kind[0].toLowerCase()+kind.slice(1))}):</p><dl>${L.join('')}</dl>
  <p class="note">Each link opens a public GitHub issue with this pair filled in; a GitHub account is needed. New cuts and bounds are added only with a paper or preprint to cite, and the finder is credited.</p>
  ${near.length ? `<h3>Pairs one piece away from being settled</h3><ul class="near">${near.map(c => `<li><a href="#${c.n}/${c.t}/${rule}">${cap(shape(c.n))} to ${shape(c.t)}</a> (${boundText(c, rule, true)})</li>`).join('')}</ul>` : ''}`;
}
function show(id) {
  stop(); cell = cellOf(n, t);
  if (!cell) { t = 'rect'; cell = cellOf(n, t); }
  const U = usable(cell, rule), pref = U.filter(i => A.dissections[i].n === n), list = pref.length ? pref : U;
  d = A.dissections[U.includes(id) ? id : list[0]] || null; p = 1;       // cuts shown, nothing playing
  selects(); const u = cell.up[rule], l = cell.low[rule];
  $('title').textContent = `${cap(shape(d ? d.n : n))} to ${shape(d ? d.t : t)}`;
  $('sub').textContent = (d ? `${d.k} pieces, ${d.flips ? d.flips+' turned over' : 'none turned over'}. ` : '')+(u == null ? `At least ${l} pieces.` : l === u ? (u === 1 ? 'No cut is needed.' : `The minimum is ${u}.`) : `The minimum is between ${l} and ${u}.`)+(onlyMs(cell, rule, true) ? ' †' : '')+(d && d.n !== n ? ` Drawn from ${shape(d.n)} to ${shape(d.t)}, as in the source. Every dissection also works in reverse.` : '');
  $('variants').innerHTML = list.length > 1 ? list.map(i => `<button data-id="${i}" aria-pressed="${d.id === i}">${esc(A.dissections[i].title)}</button>`).join('') : '';
  const best = cell.upper.filter(x => x.url && x.value === u && (rule !== 'noflip' || x.rule === 'noflip'));
  const refs = best.map(x => a_(x.url, x.ref === 'OEIS' ? 'OEIS '+x.seq : esc(A.refs[x.ref].text))+', '+esc(x.at)).join('; ');
  $('cite').innerHTML = d ? `<b>These cuts are from:</b> ${cites(d.cite)}<br>Credit: ${esc(d.credit)}.` : u == null ? gapText(cell, rule) : u === 1 ? '<b>No animation:</b> the polygon already has the required shape.'
    : best.length && best.every(x => x.note) ? `<b>No dissection made for this exact pair is recorded in the sources used here.</b> ${t === 'rect' ? 'The table of rectangle dissections in '+ref('ST', 'Table 1')+' stops at 16 sides. ' : ''}The ${u}-piece count follows from another result. ${esc(best[0].note)} Source: ${refs}.`
    : `<b>This pair has been studied, but is not animated here.</b> Only cuts taken from a research paper are drawn, and none have been taken for this pair. The ${u}-piece record is cited to ${refs}.`;
  if (d) $('names').innerHTML = `<b>P</b>: corners of the ${shape(d.n)}. <b>Q</b>: points made by the cuts. <b>R</b>: points of the ${shape(d.t)}. Each point keeps its colour as its pieces move.`; else $('names').style.display = 'none';
  $('legend').innerHTML = Object.entries(KIND).map(([k, [col, name]]) => `<li><svg viewBox="-8 -8 16 16" width="20" height="20" aria-hidden="true"><path d="${MARK[k](5)}" fill="${col}" stroke-width="0"/></svg> ${name}</li>`).join(''); if (!d) $('legend').style.display = 'none';
  const th = theoUrl(cell, rule); if (th) $('cite').innerHTML += d ? `<br>${a_(th, 'Theobald’s database entry for this pair')}` : `<br><a class="button" href="${esc(th)}" target="_blank" rel="noopener">See the cuts on Theobald’s site</a>`;
  for (const i of ['stage', 'controls', 'readout']) $(i).style.display = d ? '' : 'none';
  if (d) { setup(); draw(); }
  math(); participate(); const hash = '#'+[n, t, rule, ...(d ? [d.id] : [])].join('/'); if (location.hash !== hash) history.replaceState(null, '', hash);
}
$('n').onchange = e => { n = +e.target.value; if (t === n || !cellOf(n, t)) t = 'rect'; show(); };
$('t').onchange = e => { t = +e.target.value || e.target.value; show(); };
$('rule').onchange = e => { rule = e.target.value; show(d && d.id); };
$('variants').onclick = e => { const b = e.target.closest('button'); if (b) show(b.dataset.id); };
function fromHash() {
  if (location.hash === '#participate') { show(d && d.id); return $('participate').scrollIntoView(); }   // menu link: keep the current pair
  const [a, b, r, id] = location.hash.slice(1).split('/'), x = +a, y = +b || b;
  if (x >= 3 && y && x !== y && cellOf(x, y)) { n = x; t = y; if (A.rules.some(q => q.id === r)) rule = r; }
  show(id);
}
addEventListener('hashchange', fromHash); fromHash();
$('asof').textContent = `OEIS fetched ${A.fetched.oeis}, database and MathWorld fetched ${A.fetched.database}.`;
window.__viewer = {seek: v => { stop(); p = v; draw(); }, max, set: (a, b, r, id) => { n = a; t = b; rule = r; show(id); }, latex, get d() { return d; }, get geo() { return geo; }, get sel() { return sel; }, get lnk() { return lnk; }, moves, get playing() { return raf; }};
}
