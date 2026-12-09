"""
Build a standalone, interactive HTML dashboard (dashboard/index.html).

The page embeds compact, column-oriented order data and uses Plotly.js to
re-compute every KPI and chart in the browser when the Year / Region /
Channel filters change. No server needed: open the file or host it on
GitHub Pages.

Run: python src/build_dashboard.py
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "tokokita.db"
OUT = ROOT / "dashboard" / "index.html"


def encode(series: pd.Series):
    cats = sorted(series.dropna().unique().tolist())
    lookup = {c: i for i, c in enumerate(cats)}
    return cats, series.map(lookup).astype(int).tolist()


def main() -> None:
    con = sqlite3.connect(DB)
    orders = pd.read_sql_query("""
        SELECT o.order_id, o.customer_id, o.order_date, o.status, o.payment_method,
               o.delivery_days, o.review_score, c.region, c.acquisition_channel AS channel,
               SUM(oi.net_revenue) AS rev, SUM(oi.gross_profit) AS gp
        FROM orders o
        JOIN customers c USING (customer_id)
        JOIN order_items oi USING (order_id)
        GROUP BY o.order_id
        ORDER BY o.order_date
    """, con, parse_dates=["order_date"])
    lines = pd.read_sql_query("""
        SELECT oi.order_id, p.category, SUM(oi.net_revenue) AS rev, SUM(oi.gross_profit) AS gp
        FROM order_items oi JOIN products p USING (product_id)
        GROUP BY oi.order_id, p.category
    """, con)

    orders["month"] = orders.order_date.dt.strftime("%Y-%m")
    months = sorted(orders.month.unique())
    m_idx = {m: i for i, m in enumerate(months)}
    o_idx = {o: i for i, o in enumerate(orders.order_id)}
    _, cust = encode(orders.customer_id)
    regions, reg = encode(orders.region)
    channels, chn = encode(orders.channel)
    statuses, sts = encode(orders.status)
    payments, pay = encode(orders.payment_method)
    categories, cat = encode(lines.category)

    data = {
        "months": months, "regions": regions, "channels": channels, "statuses": statuses,
        "payments": payments, "categories": categories,
        "o": {
            "m": orders.month.map(m_idx).tolist(),
            "c": cust, "r": reg, "ch": chn, "s": sts, "p": pay,
            "rev": orders.rev.round(-2).astype(int).tolist(),
            "gp": orders.gp.round(-2).astype(int).tolist(),
            "dd": orders.delivery_days.fillna(-1).astype(int).tolist(),
            "rs": orders.review_score.fillna(0).astype(int).tolist(),
        },
        "l": {
            "o": lines.order_id.map(o_idx).tolist(), "cat": cat,
            "rev": lines.rev.round(-2).astype(int).tolist(),
            "gp": lines.gp.round(-2).astype(int).tolist(),
        },
    }
    payload = json.dumps(data, separators=(",", ":"))
    html = TEMPLATE.replace("/*__DATA__*/", payload)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Dashboard written to {OUT}  ({OUT.stat().st_size / 1e6:.2f} MB)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TokoKita E-Commerce Performance Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js" charset="utf-8"></script>
<style>
  :root { --blue:#0F4C81; --orange:#F28C28; --teal:#2A9D8F; --red:#E76F51; --ink:#1f2933; --muted:#64748b;
          --bg:#f4f6fa; --card:#ffffff; --line:#e5e9f0; }
  * { box-sizing: border-box; }
  body { margin:0; font-family: "Segoe UI", Inter, Roboto, Arial, sans-serif; background:var(--bg); color:var(--ink); }
  header { background:linear-gradient(120deg,#0F4C81,#1d6fb8); color:#fff; padding:22px 32px 18px; }
  header h1 { margin:0; font-size:24px; font-weight:700; }
  header p { margin:4px 0 0; opacity:.85; font-size:14px; }
  .filters { display:flex; gap:18px; flex-wrap:wrap; padding:14px 32px; background:#fff; border-bottom:1px solid var(--line);
             position:sticky; top:0; z-index:10; align-items:end; }
  .filters label { font-size:12px; color:var(--muted); display:flex; flex-direction:column; gap:4px; font-weight:600;
                   text-transform:uppercase; letter-spacing:.04em; }
  select { padding:7px 10px; border:1px solid #cbd5e1; border-radius:8px; font-size:14px; min-width:170px; background:#fff; }
  button { padding:8px 14px; border:0; border-radius:8px; background:#e2e8f0; cursor:pointer; font-weight:600; }
  button:hover { background:#cbd5e1; }
  main { padding:22px 32px 40px; max-width:1500px; margin:auto; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:14px; margin-bottom:18px; }
  .kpi { background:var(--card); border-radius:12px; padding:14px 16px; box-shadow:0 1px 3px rgba(0,0,0,.06);
         border-top:4px solid var(--blue); }
  .kpi .label { font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; font-weight:600; }
  .kpi .value { font-size:24px; font-weight:700; margin-top:4px; }
  .kpi .delta { font-size:12px; margin-top:2px; color:var(--muted); }
  .up { color:#15803d !important; } .down { color:#b91c1c !important; }
  .grid { display:grid; grid-template-columns:repeat(12,1fr); gap:16px; }
  .card { background:var(--card); border-radius:12px; padding:14px 16px 6px; box-shadow:0 1px 3px rgba(0,0,0,.06); min-width:0; }
  .card h3 { margin:0 0 2px; font-size:15px; } .card .sub { margin:0; font-size:12px; color:var(--muted); }
  .w12 { grid-column:span 12; } .w8 { grid-column:span 8; } .w6 { grid-column:span 6; } .w4 { grid-column:span 4; }
  @media (max-width: 1000px) { .w8,.w6,.w4 { grid-column:span 12; } }
  .chart { height:330px; }
  .insights { background:#fff7ed; border-left:4px solid var(--orange); border-radius:10px; padding:12px 18px; margin-bottom:18px;
              font-size:14px; line-height:1.55; }
  .insights b { color:#9a3412; }
  footer { text-align:center; color:var(--muted); font-size:12px; padding:0 0 30px; }
</style>
</head>
<body>
<header>
  <h1>TokoKita E-Commerce Performance Dashboard</h1>
  <p>Sales, profitability, retention and operations · Jan 2023 – Dec 2024 · synthetic data · all values in IDR</p>
</header>

<div class="filters">
  <label>Year <select id="fYear"><option value="all">All years</option><option>2023</option><option>2024</option></select></label>
  <label>Region <select id="fRegion"><option value="all">All regions</option></select></label>
  <label>Acquisition channel <select id="fChannel"><option value="all">All channels</option></select></label>
  <button id="reset">Reset filters</button>
</div>

<main>
  <div class="kpis" id="kpis"></div>
  <div class="insights" id="insights"></div>
  <div class="grid">
    <div class="card w8"><h3>Monthly net revenue &amp; gross profit</h3><p class="sub">Completed orders</p><div id="cTrend" class="chart"></div></div>
    <div class="card w4"><h3>Revenue mix by region</h3><p class="sub">Share of net revenue</p><div id="cRegion" class="chart"></div></div>
    <div class="card w6"><h3>Category: revenue vs gross profit</h3><p class="sub">High revenue ≠ high profit</p><div id="cCat" class="chart"></div></div>
    <div class="card w6"><h3>Customer quality by acquisition channel</h3><p class="sub">% of customers with 2+ completed orders · avg revenue per customer</p><div id="cChannel" class="chart"></div></div>
    <div class="card w6"><h3>Delivery speed vs review score</h3><p class="sub">Reviewed, completed orders</p><div id="cDelivery" class="chart"></div></div>
    <div class="card w6"><h3>Cancellation rate by payment method</h3><p class="sub">All orders</p><div id="cPay" class="chart"></div></div>
  </div>
</main>
<footer>Built with Python, SQL (SQLite) &amp; Plotly.js · Portfolio project by <b>Ibnu Nahwitama</b></footer>

<script>
const D = /*__DATA__*/;
const O = D.o, L = D.l, N = O.m.length;
const COMPLETED = D.statuses.indexOf("Completed"), CANCELLED = D.statuses.indexOf("Cancelled");
const C = { blue:"#0F4C81", orange:"#F28C28", teal:"#2A9D8F", red:"#E76F51", grey:"#B0BEC5", dark:"#264653" };
const PAL = ["#0F4C81","#2A9D8F","#F28C28","#8E7DBE","#E76F51","#E9C46A","#264653","#90A4AE"];
const cfg = { displayModeBar:false, responsive:true };
function baseLayout(extra = {}) {
  const b = { margin:{l:60,r:20,t:14,b:40}, font:{family:"Segoe UI, Arial", size:12, color:"#1f2933"},
              paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)",
              xaxis:{gridcolor:"#eef1f5"}, yaxis:{gridcolor:"#eef1f5"}, legend:{orientation:"h", y:1.12} };
  return { ...b, ...extra, xaxis:{ ...b.xaxis, ...(extra.xaxis||{}) }, yaxis:{ ...b.yaxis, ...(extra.yaxis||{}) } };
}

const fmt = v => Math.abs(v) >= 1e9 ? "Rp" + (v/1e9).toFixed(2) + "B" : Math.abs(v) >= 1e6 ? "Rp" + (v/1e6).toFixed(1) + "M" : "Rp" + Math.round(v/1e3) + "K";
const pct = v => (100*v).toFixed(1) + "%";
const num = v => v.toLocaleString("en-US");

D.regions.forEach(r => fRegion.add(new Option(r, r)));
D.channels.forEach(c => fChannel.add(new Option(c, c)));

function mask(yearOverride) {
  const y = yearOverride ?? fYear.value, r = D.regions.indexOf(fRegion.value), ch = D.channels.indexOf(fChannel.value);
  const m = new Uint8Array(N);
  for (let i = 0; i < N; i++) {
    const yr = D.months[O.m[i]].slice(0, 4);
    m[i] = (y === "all" || yr === y) && (r < 0 || O.r[i] === r) && (ch < 0 || O.ch[i] === ch) ? 1 : 0;
  }
  return m;
}

function kpis(m) {
  let rev=0, gp=0, orders=0, done=0, canc=0, rsum=0, rn=0; const cust = new Set();
  for (let i = 0; i < N; i++) if (m[i]) {
    orders++;
    if (O.s[i] === CANCELLED) canc++;
    if (O.s[i] === COMPLETED) { done++; rev += O.rev[i]; gp += O.gp[i]; cust.add(O.c[i]); }
    if (O.rs[i] > 0) { rsum += O.rs[i]; rn++; }
  }
  return { rev, gp, margin: gp/rev, orders, customers: cust.size, aov: rev/done, cancel: canc/orders, rating: rsum/rn };
}

function renderKpis(m) {
  const k = kpis(m);
  const prev = fYear.value === "2024" ? kpis(mask("2023")) : null;
  const delta = (cur, old, isRate) => {
    if (!prev) return "&nbsp;";
    const d = isRate ? (cur - old) * 100 : (cur / old - 1) * 100;
    return d.toFixed(1) + (isRate ? " pp" : "%") + " vs 2023";
  };
  const cards = [
    ["Net revenue", fmt(k.rev), delta(k.rev, prev?.rev), false, true],
    ["Gross profit", fmt(k.gp), delta(k.gp, prev?.gp), false, true],
    ["Gross margin", pct(k.margin), delta(k.margin, prev?.margin, true), true, true],
    ["Orders", num(k.orders), delta(k.orders, prev?.orders), false, true],
    ["Active customers", num(k.customers), delta(k.customers, prev?.customers), false, true],
    ["Avg. order value", fmt(k.aov), delta(k.aov, prev?.aov), false, true],
    ["Cancellation rate", pct(k.cancel), delta(k.cancel, prev?.cancel, true), true, false],
    ["Avg. review score", k.rating.toFixed(2) + " ★", prev ? (k.rating - prev.rating).toFixed(2) + " vs 2023" : "&nbsp;", true, true],
  ];
  const oldVals = prev ? [prev.rev, prev.gp, prev.margin, prev.orders, prev.customers, prev.aov, prev.cancel, prev.rating] : [];
  const curVals = [k.rev, k.gp, k.margin, k.orders, k.customers, k.aov, k.cancel, k.rating];
  kpisEl.innerHTML = cards.map(([l, v, d, , goodUp], i) => {
    let cls = "";
    if (prev) { const up = curVals[i] > oldVals[i]; cls = (up === goodUp) ? "up" : "down"; d = (up ? "▲ +" : "▼ ") + d.replace(/^-/, ""); }
    return `<div class="kpi"><div class="label">${l}</div><div class="value">${v}</div><div class="delta ${cls}">${d}</div></div>`;
  }).join("");
  return k;
}
const kpisEl = document.getElementById("kpis");

function renderTrend(m) {
  const rev = new Array(D.months.length).fill(0), gp = new Array(D.months.length).fill(0);
  for (let i = 0; i < N; i++) if (m[i] && O.s[i] === COMPLETED) { rev[O.m[i]] += O.rev[i]; gp[O.m[i]] += O.gp[i]; }
  const keep = D.months.map((_, j) => rev[j] > 0);
  const x = D.months.filter((_, j) => keep[j]);
  const revM = rev.filter((_, j) => keep[j]).map(v => v / 1e6);
  const gpM = gp.filter((_, j) => keep[j]).map(v => v / 1e6);
  Plotly.newPlot("cTrend", [
    { x, y: revM, name: "Net revenue", type: "scatter", mode: "lines+markers", line:{color:C.blue, width:3}, fill:"tozeroy", fillcolor:"rgba(15,76,129,.08)", hovertemplate:"%{x}<br>Revenue: Rp%{y:,.1f}M<extra></extra>" },
    { x, y: gpM, name: "Gross profit", type: "scatter", mode: "lines+markers", line:{color:C.orange, width:3}, hovertemplate:"%{x}<br>Gross profit: Rp%{y:,.1f}M<extra></extra>" },
  ], baseLayout({ yaxis:{ ticksuffix:"M", tickprefix:"Rp", rangemode:"tozero", type:"linear" }, xaxis:{ type:"category" } }), cfg);
}

function renderRegion(m) {
  const v = new Array(D.regions.length).fill(0);
  for (let i = 0; i < N; i++) if (m[i] && O.s[i] === COMPLETED) v[O.r[i]] += O.rev[i];
  Plotly.newPlot("cRegion", [{ labels: D.regions, values: v, type: "pie", hole: .55, sort: true, marker:{colors: PAL},
    textinfo: "percent", hovertemplate: "%{label}<br>Rp%{value:,.0f}<br>%{percent}<extra></extra>" }],
    baseLayout({ margin:{l:10,r:10,t:10,b:10}, legend:{orientation:"v", x:1, y:.5, font:{size:11}} }), cfg);
}

function renderCategory(m) {
  const rev = new Array(D.categories.length).fill(0), gp = new Array(D.categories.length).fill(0);
  for (let j = 0; j < L.o.length; j++) { const i = L.o[j]; if (m[i] && O.s[i] === COMPLETED) { rev[L.cat[j]] += L.rev[j]; gp[L.cat[j]] += L.gp[j]; } }
  const order = D.categories.map((_, i) => i).filter(i => rev[i] > 0).sort((a, b) => rev[a] - rev[b]);
  const y = order.map(i => D.categories[i]);
  Plotly.newPlot("cCat", [
    { y, x: order.map(i => rev[i] / 1e6), name: "Net revenue", type: "bar", orientation: "h", marker:{color:C.blue}, hovertemplate:"%{y}<br>Revenue: Rp%{x:,.1f}M<extra></extra>" },
    { y, x: order.map(i => gp[i] / 1e6), name: "Gross profit", type: "bar", orientation: "h", marker:{color:C.orange},
      text: order.map(i => rev[i] > 0 ? "margin " + (100 * gp[i] / rev[i]).toFixed(0) + "%" : ""), textposition: "outside", cliponaxis:false,
      hovertemplate:"%{y}<br>Gross profit: Rp%{x:,.1f}M<br>%{text}<extra></extra>" },
  ], baseLayout({ barmode: "group", margin:{l:150,r:75,t:10,b:40}, xaxis:{ ticksuffix:"M", tickprefix:"Rp", type:"linear", rangemode:"tozero" }, yaxis:{ type:"category" } }), cfg);
}

function renderChannel(m) {
  const per = new Map();   // customer -> [channel, orders, revenue]
  for (let i = 0; i < N; i++) if (m[i] && O.s[i] === COMPLETED) {
    const e = per.get(O.c[i]) || [O.ch[i], 0, 0]; e[1]++; e[2] += O.rev[i]; per.set(O.c[i], e);
  }
  const n = new Array(D.channels.length).fill(0), rep = [...n], val = [...n];
  per.forEach(([ch, k, r]) => { n[ch]++; if (k > 1) rep[ch]++; val[ch] += r; });
  const idx = D.channels.map((_, i) => i).filter(i => n[i] > 0).sort((a, b) => rep[a]/n[a] - rep[b]/n[b]);
  Plotly.newPlot("cChannel", [{
    y: idx.map(i => D.channels[i]), x: idx.map(i => 100 * rep[i] / n[i]), type: "bar", orientation: "h",
    marker: { color: idx.map(i => ["Paid Social", "Influencer"].includes(D.channels[i]) ? C.red : C.teal) },
    text: idx.map(i => pct(rep[i] / n[i]) + " · " + fmt(val[i] / n[i]) + "/cust"), textposition: "inside", insidetextanchor: "middle",
    textfont: { color: "#ffffff", size: 11 },
    customdata: idx.map(i => n[i]), hovertemplate: "%{y}<br>Repeat rate: %{x:.1f}%<br>Customers: %{customdata:,}<extra></extra>",
  }], baseLayout({ margin:{l:120,r:25,t:10,b:40}, xaxis:{ ticksuffix:"%", type:"linear", rangemode:"tozero" }, yaxis:{ type:"category" } }), cfg);
}

function renderDelivery(m) {
  const labels = ["1–2 days", "3–4 days", "5–6 days", "7+ days"], s = [0,0,0,0], c = [0,0,0,0], low = [0,0,0,0];
  for (let i = 0; i < N; i++) if (m[i] && O.s[i] === COMPLETED && O.rs[i] > 0) {
    const d = O.dd[i], b = d <= 2 ? 0 : d <= 4 ? 1 : d <= 6 ? 2 : 3;
    s[b] += O.rs[i]; c[b]++; if (O.rs[i] <= 3) low[b]++;
  }
  Plotly.newPlot("cDelivery", [
    { x: labels, y: s.map((v, i) => c[i] ? +(v / c[i]).toFixed(2) : 0), type: "bar", name: "Avg. review score", marker:{color:[C.teal, C.blue, C.orange, C.red]},
      text: s.map((v, i) => c[i] ? (v / c[i]).toFixed(2) : ""), textposition: "outside", cliponaxis:false, hovertemplate:"%{x}<br>Avg score: %{y:.2f} ★<extra></extra>" },
    { x: labels, y: low.map((v, i) => c[i] ? +(100 * v / c[i]).toFixed(1) : 0), type: "scatter", mode: "lines+markers", name: "% reviews 1–3 ★", yaxis: "y2",
      line:{color:C.dark, width:3}, hovertemplate:"%{x}<br>Low reviews: %{y:.1f}%<extra></extra>" },
  ], baseLayout({ xaxis:{ type:"category" }, yaxis:{ range:[1, 5.4], title:"Avg. score", type:"linear" },
       yaxis2:{ overlaying:"y", side:"right", ticksuffix:"%", showgrid:false, rangemode:"tozero", type:"linear", title:"% 1–3 ★" },
       margin:{l:60,r:60,t:14,b:40} }), cfg);
}

function renderPay(m) {
  const n = new Array(D.payments.length).fill(0), c = [...n];
  for (let i = 0; i < N; i++) if (m[i]) { n[O.p[i]]++; if (O.s[i] === CANCELLED) c[O.p[i]]++; }
  const idx = D.payments.map((_, i) => i).filter(i => D.payments[i] !== "Unknown" && n[i]).sort((a, b) => c[a]/n[a] - c[b]/n[b]);
  Plotly.newPlot("cPay", [{ y: idx.map(i => D.payments[i]), x: idx.map(i => +(100 * c[i] / n[i]).toFixed(1)), type: "bar", orientation: "h",
    marker:{color: idx.map(i => D.payments[i] === "COD" ? C.red : C.grey)}, text: idx.map(i => pct(c[i] / n[i])), textposition: "outside", cliponaxis:false,
    customdata: idx.map(i => n[i]), hovertemplate: "%{y}<br>Cancel rate: %{x:.1f}%<br>Orders: %{customdata:,}<extra></extra>" }],
    baseLayout({ margin:{l:110,r:55,t:10,b:40}, xaxis:{ ticksuffix:"%", type:"linear", rangemode:"tozero" }, yaxis:{ type:"category" } }), cfg);
}

function renderInsights(m, k) {
  // pull a few dynamic numbers for the current filter selection
  let codN=0, codC=0, othN=0, othC=0, codLost=0;
  for (let i = 0; i < N; i++) if (m[i]) {
    const p = D.payments[O.p[i]]; if (p === "Unknown") continue;
    if (p === "COD") { codN++; if (O.s[i] === CANCELLED) { codC++; codLost += O.rev[i]; } }
    else { othN++; if (O.s[i] === CANCELLED) othC++; }
  }
  insights.innerHTML = `<b>Key takeaways for this selection:</b> gross margin is <b>${pct(k.margin)}</b>;
    COD orders are cancelled <b>${pct(codC / codN)}</b> of the time vs <b>${pct(othC / othN)}</b> for other payment methods
    (≈ <b>${fmt(codLost)}</b> of revenue lost). Compare channel repeat rates on the right: paid social and influencer customers (red) come back less often.`;
}
const insights = document.getElementById("insights");

function render() {
  const m = mask();
  const k = renderKpis(m);
  renderInsights(m, k); renderTrend(m); renderRegion(m); renderCategory(m); renderChannel(m); renderDelivery(m); renderPay(m);
}
[fYear, fRegion, fChannel].forEach(el => el.addEventListener("change", render));
reset.onclick = () => { fYear.value = fRegion.value = fChannel.value = "all"; render(); };
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
