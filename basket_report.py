"""Build an offline rule explorer from the verified grocery data."""
import argparse
import json
from pathlib import Path
from basket_data import SOURCE, read_baskets
from association_analysis import mine, evaluate
from basket_uncertainty import lift_interval, unique_pairs


def build_payload(baskets):
    years = {str(y): [items for (_, day), items in baskets.items() if day.year == y]
             for y in (2014, 2015)}
    groups = {**years, "combined": list(baskets.values())}
    rules = {year: mine(items, .003 if year == "combined" else .005)
             for year, items in groups.items()}
    holdout = evaluate(rules["2014"], years["2015"])
    later = {key: items for key, items in baskets.items() if key[1].year == 2015}
    intervals = {tuple(r["products"]): r for r in lift_interval(later, rules["2014"])}
    comparisons = []
    for a, b in unique_pairs(rules["2014"]):
        row = next(r for r in holdout if {r["antecedent"], r["consequent"]} == {a, b})
        comparisons.append({"products": [a,b], "discovery": row["lift"],
                            "holdout": row["holdout_lift"],
                            "joint_2014": row["joint_count"], "joint_2015": row["holdout_joint_count"],
                            **intervals[(a,b)]})
    return {"periods": {year: {"baskets": len(items), "mean_size": sum(map(len,items))/len(items),
                              "rules": rules[year]} for year, items in groups.items()},
            "comparisons": comparisons}


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Grocery purchase associations</title>
<style>
:root{--ink:#292a2a;--muted:#656563;--rule:#d6d4cf;--paper:#fff;--wash:#f4f2ee;--red:#a33e30;--blue:#2d5870}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 system-ui,sans-serif}main{max-width:1240px;margin:auto;padding:0 32px 32px}header{padding:26px 0 14px;border-bottom:2px solid var(--ink);display:flex;justify-content:space-between;align-items:baseline;gap:15px}header strong{font:700 19px/1.2 system-ui;letter-spacing:-.04em}header span{font:12px ui-monospace,monospace;color:var(--muted)}h1{font:600 clamp(30px,4vw,52px)/1.05 system-ui;letter-spacing:-.06em;margin:0 0 16px}h2{font-size:20px;letter-spacing:-.035em;line-height:1.2;margin:0 0 8px}p{margin:0 0 12px}.study{display:grid;grid-template-columns:minmax(210px,.8fr) minmax(0,2.2fr);gap:30px;padding:26px 0;border-bottom:1px solid var(--rule)}.study aside{padding:8px 22px 0 0;border-right:1px solid var(--rule)}.label{font:600 12px ui-monospace,monospace;color:var(--red);margin-bottom:16px}.count{font-size:56px;letter-spacing:-.075em;line-height:1.05;font-weight:700;margin:20px 0 5px;color:var(--red)}.muted,small{color:var(--muted)}.figure{min-width:0}.figure svg{display:block;width:100%;height:auto}.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:12px;color:var(--muted);margin:12px 0}.key{display:inline-block;vertical-align:middle;margin-right:5px;width:11px;height:11px;border:2px solid var(--blue);border-radius:50%}.key.filled{background:var(--red);border-color:var(--red);border-radius:1px}.key.interval{width:18px;height:1px;border:0;background:var(--red);border-radius:0}.ledger{padding:26px 0 20px}.ledger-title{display:flex;justify-content:space-between;align-items:end;gap:12px;margin-bottom:16px}.periods{display:flex;border:1px solid var(--rule)}button,input,select{font:inherit;color:inherit}button{cursor:pointer}.periods button{background:white;border:0;border-right:1px solid var(--rule);padding:10px 16px;font:600 13px system-ui}.periods button:last-child{border-right:0}.periods button[aria-pressed=true]{background:var(--ink);color:white}.periods button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible,.table-wrap:focus-visible{outline:2px solid var(--blue);outline-offset:3px}.filters{display:grid;grid-template-columns:2fr 1fr 1fr;gap:12px;background:var(--wash);padding:14px}.filters label{font-size:12px;display:block;color:var(--muted)}input,select{display:block;width:100%;min-width:0;border:1px solid #a9a6a0;padding:8px;background:white;margin-top:5px;font-size:14px;border-radius:0}.table-wrap{max-height:475px;overflow:auto;border-bottom:1px solid var(--rule);margin-top:8px}table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px 8px;border-bottom:1px solid #e1dfda}thead th{position:sticky;top:0;background:#fff;box-shadow:0 1px var(--rule);color:var(--muted);font-weight:600;white-space:nowrap}th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){text-align:left}tbody tr:nth-child(even){background:#f8f7f5}.above{color:var(--blue);font-weight:650}.below{color:var(--red)}#selection{font-size:13px;margin:12px 0;color:var(--muted)}.method{border-top:1px solid var(--rule);padding-top:16px;display:grid;grid-template-columns:1fr 2fr;gap:24px}.method summary{font-weight:650;cursor:pointer}.method p{margin-top:10px;font-size:13px;color:var(--muted)}footer{border-top:1px solid var(--rule);padding-top:14px;margin-top:20px;font-size:12px;color:var(--muted)}
@media(max-width:760px){main{padding:0 16px 20px}header{padding:16px 0 12px}header strong{font-size:16px}header span{font-size:10px}.study{grid-template-columns:1fr;gap:12px;padding:20px 0}.study aside{border-right:0;border-bottom:1px solid var(--rule);padding:0 0 12px}.count{font-size:42px;margin:10px 0 4px}.figure svg{min-height:300px}.ledger-title{display:block}.periods{margin:12px 0}.periods button{flex:1}.filters{grid-template-columns:1fr 1fr}.filters label:first-child{grid-column:1/-1}.table-wrap{max-height:400px}table{min-width:620px}.method{grid-template-columns:1fr;gap:8px}}
</style></head><body><main><header><strong>Grocery purchase associations</strong><span>2014 / 2015</span></header>
<section class="study"><aside><p class="label">YEAR-TO-YEAR CHECK</p><h1>Do product pairs hold up?</h1><p>Pairs selected from 2014 are measured again in 2015, without selecting new pairs in the later period.</p><div class="count" id="headline"></div><p id="headline-text"></p><small>Lift of 1 means the observed co-occurrence is equal to the frequency expected from the two products' individual purchase rates.</small></aside><article class="figure"><h2>Lift in the discovery and holdout years</h2><p class="muted">One row per unordered product pair. The interval describes sampling uncertainty in 2015.</p><svg id="comparison" role="img" aria-label="Discovery and holdout lift by product pair"></svg><div class="legend"><span><i class="key"></i>2014</span><span><i class="key filled"></i>2015</span><span><i class="key interval"></i>95% member-bootstrap interval</span></div><small>Intervals are marginal, not simultaneous. They do not establish a causal promotion effect or a change between years.</small></article></section>
<section class="ledger"><div class="ledger-title"><div><h2>Product-pair rule ledger</h2><p class="muted">Direction matters for confidence; lift is symmetric.</p></div><div class="periods" aria-label="Period"><button data-period="2014" aria-pressed="false">2014</button><button data-period="2015" aria-pressed="true">2015</button><button data-period="combined" aria-pressed="false">Both years</button></div></div>
<div class="filters"><label>Find a product<input id="search" type="search" placeholder="e.g. milk"></label><label>Minimum lift<select id="min-lift"><option value="0">All lifts</option><option value="1">1 or above</option><option value="1.25">1.25 or above</option></select></label><label>Sort by<select id="sort"><option value="lift">Lift</option><option value="confidence">Confidence</option><option value="joint_count">Joint count</option></select></label></div><p id="selection" aria-live="polite"></p>
<div class="table-wrap" tabindex="0" role="region" aria-label="Filtered directional association rules"><table><thead><tr><th>First product</th><th>Second product</th><th>Joint count</th><th>Support</th><th>Confidence</th><th>Lift</th></tr></thead><tbody id="rules"></tbody></table></div></section>
<section class="method"><h2>How to read the results</h2><details><summary>Definitions, thresholds and limitations</summary><p>One basket represents distinct products bought by one member on one date, not a receipt. Support is the joint count divided by all baskets. Confidence is the share of baskets containing the first product that also contain the second. Lift divides confidence by the overall share containing the second product.</p><p>Minimum support is 0.5% for each year and 0.3% for both years. Minimum confidence is 1%. The bootstrap resamples 2015 members with replacement, preserving each member's set of daily baskets. Intervals are conditional on the pairs selected from 2014.</p><p>No prices, quantities, promotion records or transaction times are available. Associations do not establish whether a promotion would increase sales.</p></details></section><footer>Aggregate results from the repository grocery file. No customer identifiers or individual baskets are embedded.</footer></main>
<script id="payload" type="application/json">__DATA__</script><script>
"use strict";
const d=JSON.parse(document.getElementById("payload").textContent), el=id=>document.getElementById(id), fmt=n=>n.toLocaleString("en-GB"), pct=n=>(100*n).toFixed(2)+"%";
const comps=d.comparisons, above=comps.filter(r=>r.holdout!==null&&r.holdout>1).length;
el("headline").textContent=above+" / "+comps.length;el("headline-text").textContent="Discovery-year pairs with lift above 1 in 2015.";
const ns="http://www.w3.org/2000/svg";function svg(tag,attrs,text){const x=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))x.setAttribute(k,String(v));if(text!==undefined)x.textContent=text;return x;}
function draw(){const root=el("comparison");root.replaceChildren();const w=Math.max(320,root.clientWidth), narrow=w<520, left=narrow?114:220,right=16,top=20,row=narrow?45:34,h=top+comps.length*row+32;const max=Math.max(1.25,...comps.flatMap(r=>[r.discovery,r.holdout??0,r.upper??0]));const end=Math.ceil(max*2)/2,X=v=>left+v*(w-left-right)/end;root.setAttribute("viewBox","0 0 "+w+" "+h);for(let t=0;t<=end+.001;t+=.5){root.append(svg("line",{x1:X(t),x2:X(t),y1:top,y2:h-27,stroke:t===1?"#777":"#ddd","stroke-dasharray":t===1?"4 3":""}),svg("text",{x:X(t),y:h-8,"text-anchor":"middle","font-size":11,fill:"#656563"},t.toFixed(1)));}comps.forEach((r,i)=>{const y=top+row*(i+.5);const label=svg("text",{x:0,y:y-(narrow?6:0),"font-size":narrow?10:12,fill:"#292a2a"});label.append(svg("tspan",{x:0,dy:0},r.products[0]),svg("tspan",{x:0,dy:narrow?12:13,fill:"#656563"},"+ "+r.products[1]));root.append(label);if(r.holdout!==null){if(r.lower!==null&&r.upper!==null)root.append(svg("line",{x1:X(r.lower),x2:X(r.upper),y1:y,y2:y,stroke:"#a33e30","stroke-width":2}));const p=svg("rect",{x:X(r.holdout)-4,y:y-4,width:8,height:8,fill:"#a33e30"});p.append(svg("title",{}, "2015 lift "+r.holdout.toFixed(3)));root.append(p);}const c=svg("circle",{cx:X(r.discovery),cy:y-6,r:4.3,stroke:"#2d5870","stroke-width":2,fill:"white"});c.append(svg("title",{},"2014 lift "+r.discovery.toFixed(3)));root.append(c);});}
let period="2015";function render(){const g=d.periods[period],query=el("search").value.toLowerCase().trim(),min=Number(el("min-lift").value),sort=el("sort").value;const rows=g.rules.filter(r=>(!query||r.antecedent.toLowerCase().includes(query)||r.consequent.toLowerCase().includes(query))&&r.lift>=min).sort((a,b)=>b[sort]-a[sort]||a.antecedent.localeCompare(b.antecedent)||a.consequent.localeCompare(b.consequent));el("selection").textContent=fmt(rows.length)+" of "+fmt(g.rules.length)+" rules · "+fmt(g.baskets)+" baskets · mean "+g.mean_size.toFixed(2)+" distinct products";const body=el("rules");body.replaceChildren();for(const r of rows){const tr=document.createElement("tr");[r.antecedent,r.consequent,fmt(r.joint_count),pct(r.support),pct(r.confidence),r.lift.toFixed(3)].forEach((v,i)=>{const td=document.createElement("td");td.textContent=v;if(i===5)td.className=r.lift>1?"above":r.lift<1?"below":"";tr.append(td);});body.append(tr);}if(!rows.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=6;td.textContent="No rules match these filters.";tr.append(td);body.append(tr);}}
for(const b of document.querySelectorAll("[data-period]"))b.addEventListener("click",()=>{period=b.dataset.period;for(const x of document.querySelectorAll("[data-period]"))x.setAttribute("aria-pressed",String(x===b));render();});for(const id of ["search","min-lift","sort"])el(id).addEventListener("input",render);window.addEventListener("resize",draw);draw();render();
</script></body></html>"""


def render(payload):
    # Escape '<' so arbitrary product descriptions cannot terminate the data script.
    data = json.dumps(payload, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    return TEMPLATE.replace("__DATA__", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    baskets, _ = read_baskets(SOURCE, require_original=True)
    data = build_payload(baskets)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "report.html").write_text(render(data), encoding="utf-8")
    (args.output / "report_metrics.json").write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")
    print("Report written:", args.output / "report.html")
