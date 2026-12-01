const esc = (s='') => String(s).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function load() {
  const res = await fetch('/api/status');
  const d = await res.json();
  const c = d.counts;
  document.getElementById('stats').innerHTML = [['Inbox',c.inbox],['Processed',c.processed],['Failed',c.failed],['Total results',c.total_results]].map(([k,v])=>`<div class="stat"><div class="k">${k}</div><div class="v">${v}</div></div>`).join('');
  document.getElementById('logs').textContent = (d.logs || []).join('\n') || 'No logs yet. Start worker.py and drop a file into inbox/.';
  document.getElementById('tbody').innerHTML = (d.items || []).map(r=>`<tr>
    <td>${esc((r.processed_at||'').replace('T',' ').slice(0,19))}</td>
    <td>${esc(r.source_file||'')}</td>
    <td>${esc(r.category||'')}</td>
    <td><span class="badge p-${esc(r.priority||'')}">${esc(r.priority||'')}</span></td>
    <td>${esc(r.summary||'')}</td>
    <td>${(r.tags||[]).map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</td>
  </tr>`).join('') || `<tr><td colspan="6" class="muted">No processed results yet.</td></tr>`;
}
load(); setInterval(load, 3000);
