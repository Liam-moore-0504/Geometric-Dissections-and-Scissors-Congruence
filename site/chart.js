{
const ns = Array.from({length: 18}, (_, i) => i+3), cols = ['rect', 'mono', ...ns];
$('rule').innerHTML = ruleOptions('polygon');
function grid() {
  const r = $('rule').value, ms = $('ms').checked;
  $('grid').innerHTML = '<thead><tr><th scope="col">From \\ to</th>'+cols.map(t => `<th scope="col">${typeof t === 'number' ? '{'+t+'}' : cap(shape(t))}</th>`).join('')+'</tr></thead><tbody>'+ns.map(n => `<tr><th scope="row">{${n}} ${n < 9 ? shape(n) : ''}</th>`+cols.map(t => {
    if (t === n) return '<td class="same"></td>';
    const c = cellOf(n, t); if (!c) return '<td></td>';
    const an = c.dissections.some(i => r !== 'noflip' || !A.dissections[i].flips), b = boundText(c, r, ms), done = lowOf(c, r, ms) === c.up[r];
    return `<td><button data-n="${n}" data-t="${t}" class="${c.up[r] == null ? 'gap ' : ''}${an ? 'anim ' : ''}${done ? 'exact' : ''}" aria-label="${shape(n)} to ${shape(t)}: ${b}${done ? ', minimum settled' : ''}${an ? ', animated' : ''}">${done ? '<span>'+b+'</span>' : b}</button></td>`;
  }).join('')+'</tr>').join('')+'</tbody>';
}
$('grid').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  const n = +b.dataset.n, t = +b.dataset.t || b.dataset.t, r = $('rule').value, ms = $('ms').checked, c = cellOf(n, t);
  const D = c.dissections.filter(i => r !== 'noflip' || !A.dissections[i].flips);
  $('dbody').innerHTML = `<h2 id="dt">${cap(shape(n))} to ${shape(t)}: ${boundText(c, r, ms)}</h2><p>${esc(A.rules.find(x => x.id === r).name)}.</p>`+boundsHtml(c, r, ms);
  $('dopen').textContent = D.length ? 'Open the animation' : 'Open in the viewer'; $('dopen').href = `index.html#${n}/${t}/${r}`; const th = theoUrl(c, r); $('dtheo').style.display = th ? '' : 'none'; if (th) $('dtheo').href = th; $('detail').showModal(); $('detail').scrollTop = 0;
};
$('dclose').onclick = () => $('detail').close(); $('detail').onclick = e => { if (e.target === $('detail')) $('detail').close(); };
$('rule').onchange = $('ms').onchange = grid; grid();
$('asof').textContent = `OEIS fetched ${A.fetched.oeis}, database and MathWorld fetched ${A.fetched.database}.`;
}
