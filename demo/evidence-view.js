'use strict';
const byId = id => document.getElementById(id);
const text = (element, value) => { const node = document.createElement(element); node.textContent = value; return node; };
async function start() {
  const cfg = JSON.parse(byId('settings').textContent);
  const response = await fetch(cfg.data);
  if (!response.ok) throw new Error('Could not load the published records.');
  const data = await response.json();
  const choices = [];
  for (const field of cfg.filters) {
    const label = text('label', field.title);
    const select = document.createElement('select');
    for (const option of field.options) {
      const value = Array.isArray(option) ? option[0] : option;
      const title = Array.isArray(option) ? option[1] : option;
      const item = text('option', title); item.value = value; select.append(item);
    }
    select.value = field.default; choices.push([field.key,select]);
    select.addEventListener('change', draw); label.append(select); byId('controls').append(label);
  }
  function draw() {
    const rows = data.rows.filter(r => choices.every(([key,select]) => String(r[key]) === select.value));
    const chart = byId('chart'); chart.replaceChildren();
    if (!rows.length) { chart.textContent = 'No matching records.'; return; }
    const max = cfg.scale || Math.max(...rows.map(r=>Math.abs(r[cfg.metric]))) || 1;
    for (const row of rows) {
      const line = document.createElement('div'); line.className='entry';
      const name = text('strong', row[cfg.group]); const track=document.createElement('div'); track.className='track';
      const bar = document.createElement('span'); bar.style.width = Math.min(100, 100*Math.abs(row[cfg.metric])/max)+'%';track.append(bar);
      line.append(name,track,text('b',Number(row[cfg.metric]).toFixed(cfg.decimals)+cfg.unit));chart.append(line);
    }
    const head = document.createElement('tr');
    cfg.columns.forEach(c=>{const th=text('th',c[1]);th.scope='col';head.append(th);});
    byId('thead').replaceChildren(head);const body=byId('tbody');body.replaceChildren();
    rows.forEach(row=>{const tr=document.createElement('tr');cfg.columns.forEach(([key,,digits])=>{
      const value=row[key];const shown=Array.isArray(value)?value.join(', '):typeof digits==='number'?Number(value).toFixed(digits):value;
      tr.append(text('td',shown));});body.append(tr);});
  }
  draw();
}
start().catch(error=>{byId('chart').textContent=error.message;});
