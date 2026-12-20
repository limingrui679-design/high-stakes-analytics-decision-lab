// A closure set is chosen independently for each fixed portfolio.
function sharedView(report, radius, budget, weight, access) {
  if (![5,10,15].includes(radius) || !Number.isInteger(budget) ||
      budget < 0 || budget > (access === "local" ? 16 : 2) ||
      !["local","cross_border"].includes(access) || !["equal","pooled"].includes(weight)) {
    throw Error("Unsupported closure scenario");
  }
  function scores(rule) {
    return report.methods.map(name => {
      const panel = report.panels.find(p => p.radius === radius && p.weight === rule &&
        p.method === name && p.access === access);
      const open = panel.budget[0].coverage;
      const cell = panel.budget[budget];
      const covered = cell ? cell.coverage : panel.capped_curve[budget];
      const loss = cell ? cell.loss_pp : open - covered;
      const label = cell ? cell.areas.join(" + ") || "None" : covered.toFixed(2) + "%";
      if (!Number.isFinite(covered) || covered < 0 || covered > open || open > 100 ||
          Math.abs(open - loss - covered) > 0.0000011) throw Error("Inconsistent coverage");
      return {name,open,covered,loss,label};
    });
  }
  const rank = rows => [...rows].sort((a,b)=>b.covered-a.covered);
  const rows = scores(weight);
  const [leader, second] = rank(rows);
  const alternate = rank(scores(weight === "equal" ? "pooled" : "equal"))[0];
  const difference = leader.covered - second.covered;
  const first = leader.name + " leads at " + leader.covered.toFixed(2) + "%, " +
    difference.toFixed(difference < 0.01 ? 4 : 2) + " points ahead of " + second.name + ".";
  const scope = weight === "equal"
    ? "Each jurisdiction has the same weight. Pooling need instead puts "
    : "Each unit of need has the same weight. Averaging regional rates instead puts ";
  const other = scope + alternate.name + " first at " + alternate.covered.toFixed(2) + "%.";
  let evidence = ["The comparison leaves all 40 modeled sites open.",
    "Each plan is tested with no closures and each of 40 single-site closures.",
    "All 821 possibilities include no closures, 40 single sites and 780 pairs."][budget];
  if (budget > 2) {
    evidence = "Allocate up to " + budget + " closures across eight jurisdictions, with at most two in each.";
  }
  const boundary = access === "local"
    ? " Larger budgets cap losses at two sites per region."
    : " Cross-border access is evaluated only through two closures.";
  return {rows, first, other, help: evidence + (budget > 2 ? "" : boundary),
    column: budget > 2 ? "Remaining" : "Sites by region"};
}

function backupView(rows, radius, weight, access) {
  const chosen = rows.filter(p => p.radius === radius && p.access === access && p.weight === weight);
  const values = ["Intact", "Two losses", "Three radii"].map(method => {
    const matches = chosen.filter(p => p.method === method);
    if (matches.length !== 1) throw Error("Missing backup comparison");
    const {baseline, top_single_losses: single, joint, retrospective: best} = matches[0].results;
    const scores = [baseline, single, joint, best].map(s => s.coverage);
    if (!scores.every(x => Number.isFinite(x) && x >= baseline.coverage &&
      x <= best.coverage && x >= 0 && x <= 100)) throw Error("Invalid coverage");
    return {method, scores, gain: joint.coverage - single.coverage};
  });
  const context = [radius + " km", weight === "equal" ? "Equal regions" : "Pooled need",
    access === "local" ? "Home region only" : "Across borders"].join(" · ");
  const top = [...values].sort((a,b) => b.gain - a.gain)[0];
  const note = top.gain > 0 ? "Largest gain over individual protection · " + top.method +
    " gains " + top.gain.toFixed(2) + " percentage points." :
    "Both backup rules deliver the same coverage in all three plans.";
  return {values, context, note};
}

function showBackups(data, radius, budget, weight, access) {
  const panel = document.getElementById("backup");
  const hint = document.getElementById("backup-hint");
  panel.hidden = true;
  hint.hidden = false;
  if (budget !== 2 || !data) {
    hint.textContent = budget !== 2 ? "Select up to 2 closures to compare backup locations." :
      "Backup comparisons are unavailable. The network table above still works.";
    return;
  }
  try {
    const result = backupView(data,radius,weight,access);
    document.getElementById("backup-context").textContent = result.context;
    const names = ["No backup","By single loss","By joint loss","Hindsight"];
    document.getElementById("backup-data").replaceChildren(...result.values.map(row => {
      const tr = document.createElement("tr");
      const label = document.createElement("th");
      label.scope = "row";
      label.textContent = row.method;
      tr.append(label);
      row.scores.forEach((score,i) => {
        const td = tr.insertCell();
        td.dataset.name = names[i];
        td.textContent = score.toFixed(2) + "%";
      });
      return tr;
    }));
    document.getElementById("backup-note").textContent = result.note;
    hint.hidden = true;
    panel.hidden = false;
  } catch {
    hint.textContent = "No verified backup comparison for this selection.";
  }
}

async function loadNetwork() {
  const read = id => document.getElementById(id);
  const [radius, closures, weight, access] = ["radius","closures","weight","access"].map(read);
  const fields = [radius,closures,weight,access];
  try {
    if (location.protocol === "file:") throw Error("Static preview");
    const response = await fetch("shared.json");
    if (!response.ok) throw Error(response.status);
    const report = await response.json();
    let backupData;
    for (let n = 3; n <= 16; n++) {
      closures.add(new Option(n === 16 ? "16 · Two in each" : "Up to " + n, String(n)));
    }
    function draw() {
      const local = access.value === "local";
      if (!local && Number(closures.value) > 2) closures.value = "2";
      for (const opt of closures.options) opt.disabled = !local && Number(opt.value) > 2;
      const view = sharedView(report, Number(radius.value), Number(closures.value),
        weight.value, access.value);
      const bars = read("shared-bars").children;
      const table = read("shared-rows").rows;
      view.rows.forEach(({name,covered,loss,open,label},i) => {
        bars[i].firstElementChild.textContent = name;
        bars[i].querySelector("i").style.width = covered + "%";
        bars[i].lastElementChild.textContent = covered.toFixed(2) + "%";
        table[i].cells[0].textContent = name;
        table[i].cells[1].textContent = open.toFixed(2) + "%";
        table[i].cells[2].textContent = loss.toFixed(2);
        table[i].cells[3].textContent = label;
        table[i].cells[3].dataset.name = view.column;
      });
      read("witness-title").textContent = view.column;
      read("budget-help").textContent = view.help;
      read("shared-best").textContent = view.first;
      read("shared-scope").textContent = view.other;
      showBackups(backupData, Number(radius.value), Number(closures.value),weight.value,access.value);
    }
    function restore() {
      const url = new URL(location.href);
      fields.forEach((field,i)=>{
        const userChoice = url.searchParams.get(field.id);
        const valid = [...field.options].some(option=>option.value === userChoice);
        field.value = valid ? userChoice : ["10","2","equal","local"][i];
      });
      draw();
    }
    restore();
    for (const field of fields) {
      field.disabled = false;
      field.addEventListener("change",()=>{
        draw();
        const url = new URL(location.href);
        for (const item of fields) url.searchParams.set(item.id,item.value);
        url.hash = "shared";
        history.replaceState(null,"",url);
      });
    }
    window.addEventListener("popstate",restore);
    const jump = location.hash === "#backup";
    try {
      const extra = await fetch("backup.json");
      if (extra.ok) backupData = await extra.json();
    } catch { backupData = null; }
    draw();
    if (jump && location.hash === "#backup" && !read("backup").hidden) {
      read("backup").scrollIntoView();
    }
  } catch {
    read("budget-help").textContent = "Showing the 10 km comparison. Open the live explorer to change assumptions or download the network results below.";
  }
}
if (typeof document !== "undefined") loadNetwork();
if (typeof module !== "undefined") module.exports={sharedView,backupView};
