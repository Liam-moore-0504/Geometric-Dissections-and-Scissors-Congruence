{
const groups = [...new Set(A.open.map(o => o.group))];
const seq = s => `<a href="https://oeis.org/${s}">OEIS ${s}</a> <span class="tag">(online database)</span>`;
const href = l => { const d = A.dissections[l]; return 'index.html#'+(d ? d.n+'/'+d.t+'/polygon/'+l : l.replace('-', '/')+'/polygon'); };
$('list').innerHTML = groups.map(g => `<section><h2>${esc(g)}</h2>`+A.open.filter(o => o.group === g).map(o => `<div class="problem"><h3>${esc(o.title)}</h3><p>${esc(o.text)}</p><p><b>Source:</b> ${[...o.cites.map(c => ref(...c)), ...(o.seq ? [seq(o.seq)] : [])].join('<br>')}</p>${o.progress ? `<p><b>Progress:</b> ${esc(o.progress)}<br>${cites(o.pcites)}</p>` : ''}${o.link ? `<p><a href="${href(o.link)}">See the bounds${A.dissections[o.link] ? ' and dissection' : ''}</a></p>` : ''}</div>`).join('')+'</section>').join('');
$('asof').textContent = `OEIS fetched ${A.fetched.oeis}.`;
}
