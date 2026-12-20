const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {sharedView} = require("../demo/shared.js");
const report = require("./shared.json");

test("all 120 configurations stay on their measured scales", () => {
  assert.deepEqual(report,require("../demo/shared.json"));
  let count = 0;
  for (const radius of [5,10,15]) for (const weight of ["equal","pooled"]) {
    for (const access of ["local","cross_border"]) {
      for (let k=0;k<=(access === "local" ? 16 : 2);k++) {
        const result=sharedView(report,radius,k,weight,access);
        assert.equal(result.rows.length,3);
        for (const row of result.rows) {
          const panel=report.panels.find(p=>p.method===row.name&&p.radius===radius&&
            p.weight===weight&&p.access===access);
          assert.equal(row.covered, access === "local" ? panel.capped_curve[k] : panel.budget[k].coverage);
          assert.ok(row.open>=row.covered && row.covered>=0);
        }
        const sorted=result.rows.map(r=>r.covered).sort((a,b)=>b-a);
        assert.ok(sorted[0]>sorted[1]);
        assert.ok(result.first.includes(sorted[0].toFixed(2)+"%"));
        count++;
      }
    }
  }
  assert.equal(count,120);
});

test("two shared closures and two closures per region have different winners",()=>{
  const local=sharedView(report,10,2,"equal","local");
  assert.match(local.first,/^Three radii leads/);
  assert.match(local.other,/Intact first/);
  assert.match(sharedView(report,10,16,"equal","local").first,/^Two losses leads/);
  const page=fs.readFileSync(path.join(__dirname,"../demo/transfer.html"),"utf8");
  for(const s of [local.first,local.other,local.help,...local.rows.map(r=>r.covered.toFixed(2)+"%")]) {
    assert.ok(page.includes(s),s);
  }
});

test("unsupported scenarios cannot silently display a local calculation",()=>{
  for(const input of [[10,3,"equal","cross_border"],[7,2,"equal","local"],
    [10,-1,"pooled","local"],[10,2,"unseen","local"],[10,0,"equal","elsewhere"]]) {
    assert.throws(()=>sharedView(report,...input));
  }
});

test("standby decisions keep the original baseline across all 36 plans",()=>{
  const {backupView}=require("../demo/shared.js");
  const raw=require("./backup.json");
  assert.deepEqual(raw,require("../demo/backup.json"));
  let wins=0,ties=0,gaps=0;
  for(const radius of [5,10,15]) for(const weight of ["equal","pooled"]) {
    for(const access of ["local","cross_border"]) {
      const data=backupView(raw,radius,weight,access);
      const prior=sharedView(report,radius,2,weight,access);
      for(const {method,scores,gain} of data.values) {
        assert.equal(scores[0],prior.rows.find(r=>r.name===method).covered);
        if(gain>0) wins++;
        if(gain===0) ties++;
        if(scores[3]>scores[2]) gaps++;
      }
    }
  }
  assert.deepEqual([wins,ties,gaps],[18,18,12]);
  assert.throws(()=>backupView(raw.slice(1),5,"equal","local"));
  assert.throws(()=>backupView([...raw,...raw],10,"pooled","cross_border"));
});
