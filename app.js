const $ = (id) => document.getElementById(id);
const sample = `Hi, I need a scraper for product prices from a public website. We need CSV output and a simple dashboard. Budget is around $500 and we need it this week. Can you also share a quick demo?`;

const rules = [
  { cat: 'Web Scraping', keys: ['scrape','scraper','scraping','crawl','extract','csv','json'] },
  { cat: 'AI/Workflow Automation', keys: ['automation','automate','workflow','llm','ai','summarize','chatbot'] },
  { cat: 'Dashboard / Analytics', keys: ['dashboard','analytics','chart','report','kpi','visualization'] },
  { cat: 'Web App Development', keys: ['web app','website','landing page','frontend','backend','api','crud','booking'] },
  { cat: 'Bug Fix / Support', keys: ['bug','fix','error','broken','issue','not working','debug'] },
];

function pickCategory(text) {
  const t = text.toLowerCase();
  let best = { cat: 'General Inquiry', score: 0 };
  for (const r of rules) {
    const score = r.keys.reduce((a,k)=>a + (t.includes(k)?1:0), 0);
    if (score > best.score) best = { cat: r.cat, score };
  }
  return best.cat;
}

function pickPriority(text) {
  const t = text.toLowerCase();
  let score = 0;
  if (/(urgent|asap|today|tomorrow|this week|immediately|deadline)/.test(t)) score += 2;
  if (/(budget|\$|usd|inr|₹|price)/.test(t)) score += 1;
  if (/(broken|down|not working|error|critical)/.test(t)) score += 2;
  if (/(just exploring|someday|later|no rush)/.test(t)) score -= 1;
  if (score >= 3) return 'High';
  if (score >= 1) return 'Medium';
  return 'Low';
}

function tagsFor(text, category) {
  const t = text.toLowerCase();
  const tags = new Set([category]);
  const map = ['csv','json','dashboard','api','scraper','automation','website','bug','urgent','demo','budget','deadline'];
  map.forEach(k => { if (t.includes(k)) tags.add(k.toUpperCase() === k ? k : k.replace(/\b\w/g, c=>c.toUpperCase())); });
  if (/(this week|today|asap|urgent)/.test(t)) tags.add('Urgent');
  return [...tags].slice(0, 6);
}

function summarize(text) {
  const clean = text.replace(/\s+/g,' ').trim();
  if (!clean) return '-';
  const parts = clean.split(/(?<=[.!?])\s+/).filter(Boolean);
  const first = parts[0] || clean;
  const trimmed = first.length > 180 ? first.slice(0,177) + '...' : first;
  return trimmed;
}

function nextActions(category, priority, text) {
  const t = text.toLowerCase();
  const actions = ['Review scope and confirm required deliverables.'];
  if (/(budget|\$|₹|usd|inr)/.test(t)) actions.push('Confirm budget range and fixed-price/milestone structure.');
  else actions.push('Ask for budget range and timeline.');
  if (/(this week|today|asap|urgent|deadline)/.test(t)) actions.push('Propose realistic timeline and earliest delivery slot.');
  if (category.includes('Scraping')) actions.push('Confirm target source is public/allowed and define output format (CSV/JSON).');
  if (category.includes('Dashboard')) actions.push('Confirm key metrics, filters, and dashboard views.');
  if (category.includes('Automation')) actions.push('Map trigger/input/output steps before implementation.');
  if (category.includes('Bug')) actions.push('Request reproduction steps, logs, and environment details.');
  if (priority === 'High') actions.push('Respond quickly with a clear plan and next question.');
  return actions.slice(0,5);
}

function render(res) {
  $('status').textContent = 'Analyzed locally';
  $('priority').textContent = res.priority;
  $('priority').className = 'v badge p-' + res.priority;
  $('category').textContent = res.category;
  $('summary').textContent = res.summary;
  $('tags').innerHTML = res.tags.map(t=>`<span class="tag">${t}</span>`).join('');
  $('actions').innerHTML = res.actions.map(a=>`<li>${a}</li>`).join('');
}

function analyze() {
  const text = $('input').value.trim();
  if (!text) { $('status').textContent = 'Please enter a message'; return; }
  const category = pickCategory(text);
  const priority = pickPriority(text);
  render({
    category, priority,
    summary: summarize(text),
    tags: tagsFor(text, category),
    actions: nextActions(category, priority, text),
  });
}

$('analyze').addEventListener('click', analyze);
$('sample').addEventListener('click', () => { $('input').value = sample; analyze(); });
$('clear').addEventListener('click', () => { $('input').value=''; $('status').textContent='Waiting for input'; $('priority').textContent='-'; $('priority').className='v badge'; $('category').textContent='-'; $('summary').textContent='-'; $('tags').innerHTML=''; $('actions').innerHTML=''; });
$('input').value = sample; analyze();
