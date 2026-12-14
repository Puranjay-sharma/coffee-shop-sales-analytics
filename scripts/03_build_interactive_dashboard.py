"""Build a standalone interactive HTML Executive Dashboard from cleaned Coffee Shop data."""

import json
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
CLEAN_FILE = PROJECT_DIR / "output" / "cleaned_coffee_shop_sales.csv"
OUT_HTML = PROJECT_DIR / "reports" / "coffee_shop_interactive_dashboard.html"
PAGES_HTML = PROJECT_DIR / "docs" / "index.html"


def main() -> None:
    df = pd.read_csv(CLEAN_FILE)

    # Pre-aggregate at (year_month, month_name, store_location, product_category, daypart, transaction_hour, product_detail)
    # so the standalone HTML stays lightweight while supporting live multi-filter slicing!
    agg_main = (
        df.groupby(
            ["year_month", "month_name", "store_location", "product_category", "daypart"],
            as_index=False,
        )
        .agg(
            revenue=("revenue", "sum"),
            units=("transaction_qty", "sum"),
            tx=("transaction_id", "count"),
        )
    )
    agg_main["revenue"] = agg_main["revenue"].round(2)

    agg_hourly = (
        df.groupby(["store_location", "year_month", "product_category", "day_of_week", "transaction_hour"], as_index=False)
        .agg(revenue=("revenue", "sum"))
    )
    agg_hourly["revenue"] = agg_hourly["revenue"].round(2)

    agg_prod = (
        df.groupby(["store_location", "year_month", "product_category", "product_detail"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("transaction_qty", "sum"))
    )
    agg_prod["revenue"] = agg_prod["revenue"].round(2)

    payload = {
        "main": agg_main.to_dict(orient="records"),
        "hourly": agg_hourly.to_dict(orient="records"),
        "products": agg_prod.to_dict(orient="records"),
        "months": df[["year_month", "month_name"]].drop_duplicates().sort_values("year_month")["month_name"].tolist(),
        "stores": sorted(df["store_location"].unique().tolist()),
        "categories": sorted(df["product_category"].unique().tolist()),
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Coffee Shop Executive Dashboard (Jan–Jun 2023)</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #F8FAFC; --card: #FFFFFF; --border: #E2E8F0;
      --text: #0F172A; --muted: #64748B; --accent: #92400E;
      --accent2: #0F766E; --amber: #D97706;
    }}
    * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ margin: 0; padding: 24px; background: var(--bg); color: var(--text); }}
    .wrap {{ max-width: 1280px; margin: 0 auto; }}
    .header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; margin-bottom: 20px; }}
    .title h1 {{ margin: 0; font-size: 22px; font-weight: 700; }}
    .title p {{ margin: 4px 0 0; color: var(--muted); font-size: 13px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: stretch; }}
    .filter-box {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; min-width: 140px; }}
    .filter-box label {{ display: block; font-size: 11px; color: var(--muted); font-weight: 600; margin-bottom: 4px; text-transform: uppercase; }}
    .filter-box select {{ width: 100%; border: none; outline: none; font-size: 13px; font-weight: 600; color: var(--text); background: transparent; cursor: pointer; }}
    .reset-btn {{ background: var(--accent); color: #fff; border: none; border-radius: 8px; padding: 8px 14px; font-size: 12px; font-weight: 600; cursor: pointer; }}
    .reset-btn:hover {{ opacity: 0.92; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin-bottom: 20px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 20px; }}
    .kpi .label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
    .kpi .val {{ font-size: 26px; font-weight: 700; margin-top: 6px; color: var(--text); }}
    .kpi .sub {{ font-size: 12px; color: var(--accent2); margin-top: 4px; font-weight: 500; }}
    .grid {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 16px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; min-width: 0; }}
    .span-7 {{ grid-column: span 7; }}
    .span-5 {{ grid-column: span 5; }}
    .span-6 {{ grid-column: span 6; }}
    .span-12 {{ grid-column: span 12; }}
    @media (max-width: 960px) {{ .span-7, .span-5, .span-6 {{ grid-column: span 12; }} }}
    @media (max-width: 640px) {{
      body {{ padding: 14px; }}
      .title h1 {{ font-size: 18px; }}
      .filters {{ width: 100%; }}
      .filter-box {{ flex: 1 1 140px; }}
      .kpis {{ grid-template-columns: repeat(2, 1fr); }}
      .kpi .val {{ font-size: 20px; }}
      .chart-wrap {{ height: 230px; }}
    }}
    .card h3 {{ margin: 0 0 12px; font-size: 14px; font-weight: 700; color: var(--text); }}
    .chart-wrap {{ position: relative; height: 270px; }}
    .table-wrap {{ width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
    table {{ width: 100%; min-width: 520px; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #F1F5F9; }}
    th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; font-weight: 700; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .foot {{ margin-top: 16px; font-size: 12px; color: var(--muted); text-align: center; }}
  </style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div class="title">
      <h1>Coffee Shop Sales &amp; Menu Performance (Jan–Jun 2023)</h1>
      <p>Multi-Location POS Analytics — Hell's Kitchen, Astoria &amp; Lower Manhattan</p>
    </div>
    <div class="filters">
      <div class="filter-box">
        <label for="fStore">Store</label>
        <select id="fStore"><option value="ALL">All Stores</option></select>
      </div>
      <div class="filter-box">
        <label for="fMonth">Month</label>
        <select id="fMonth"><option value="ALL">All Months</option></select>
      </div>
      <div class="filter-box">
        <label for="fCat">Category</label>
        <select id="fCat"><option value="ALL">All Categories</option></select>
      </div>
      <button class="reset-btn" id="btnReset" type="button">Reset Filters</button>
    </div>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="label">Total Revenue</div><div class="val" id="kRev">$0</div><div class="sub" id="kDaily">Avg daily run-rate</div></div>
    <div class="kpi"><div class="label">Total Transactions</div><div class="val" id="kTx">0</div><div class="sub">POS line items</div></div>
    <div class="kpi"><div class="label">Total Units Sold</div><div class="val" id="kUnits">0</div><div class="sub">Total items served</div></div>
    <div class="kpi"><div class="label">Avg Line Value</div><div class="val" id="kAvg">$0.00</div><div class="sub">Revenue / line item</div></div>
  </div>

  <div class="grid">
    <div class="card span-7">
      <h3>Monthly Revenue Trend</h3>
      <div class="chart-wrap"><canvas id="cMonthly"></canvas></div>
    </div>
    <div class="card span-5">
      <h3>Revenue by Store Location</h3>
      <div class="chart-wrap"><canvas id="cStore"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Revenue by Category</h3>
      <div class="chart-wrap"><canvas id="cCategory"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Revenue by Daypart</h3>
      <div class="chart-wrap"><canvas id="cDaypart"></canvas></div>
    </div>
    <div class="card span-12">
      <h3>Top 10 Menu Items by Revenue (Filtered)</h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Product</th><th>Category</th><th class="num">Units Sold</th><th class="num">Revenue</th><th class="num">Avg Unit Price</th></tr></thead>
          <tbody id="tProducts"></tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="foot">Source: Kaggle Coffee Shop Sales (149,116 POS line items, Jan–Jun 2023) · Gross top-line sales only (excludes COGS/labor).</div>
</div>

<script>
const DATA = {json.dumps(payload)};
const fmtUSD = v => "$" + v.toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
const fmtInt = v => Math.round(v).toLocaleString("en-US");

const fStore = document.getElementById("fStore");
const fMonth = document.getElementById("fMonth");
const fCat = document.getElementById("fCat");

DATA.stores.forEach(s => fStore.add(new Option(s, s)));
DATA.months.forEach(m => fMonth.add(new Option(m, m)));
DATA.categories.forEach(c => fCat.add(new Option(c, c)));

let charts = {{}};
function makeChart(id, cfg) {{
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(document.getElementById(id), cfg);
}}

function render() {{
  const s = fStore.value, m = fMonth.value, c = fCat.value;
  const rows = DATA.main.filter(r =>
    (s === "ALL" || r.store_location === s) &&
    (m === "ALL" || r.month_name === m) &&
    (c === "ALL" || r.product_category === c)
  );
  const totRev = rows.reduce((a, r) => a + r.revenue, 0);
  const totTx = rows.reduce((a, r) => a + r.tx, 0);
  const totUnits = rows.reduce((a, r) => a + r.units, 0);
  const avgLine = totTx ? totRev / totTx : 0;

  document.getElementById("kRev").textContent = fmtUSD(totRev);
  document.getElementById("kTx").textContent = fmtInt(totTx);
  document.getElementById("kUnits").textContent = fmtInt(totUnits);
  document.getElementById("kAvg").textContent = fmtUSD(avgLine);

  // Monthly
  const mMap = {{}};
  DATA.months.forEach(mn => mMap[mn] = 0);
  rows.forEach(r => mMap[r.month_name] = (mMap[r.month_name] || 0) + r.revenue);
  makeChart("cMonthly", {{
    type: "bar",
    data: {{ labels: DATA.months, datasets: [{{ label: "Revenue ($)", data: DATA.months.map(mn => +mMap[mn].toFixed(2)), backgroundColor: "#92400E", borderRadius: 5 }}] }},
    options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
  }});

  // Store
  const sMap = {{}};
  rows.forEach(r => sMap[r.store_location] = (sMap[r.store_location] || 0) + r.revenue);
  const sKeys = Object.keys(sMap).sort((a, b) => sMap[b] - sMap[a]);
  makeChart("cStore", {{
    type: "bar",
    data: {{ labels: sKeys, datasets: [{{ label: "Revenue ($)", data: sKeys.map(k => +sMap[k].toFixed(2)), backgroundColor: ["#92400E", "#0F766E", "#D97706"], borderRadius: 5 }}] }},
    options: {{ indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ x: {{ beginAtZero: true }} }} }}
  }});

  // Category
  const cMap = {{}};
  rows.forEach(r => cMap[r.product_category] = (cMap[r.product_category] || 0) + r.revenue);
  const cKeys = Object.keys(cMap).sort((a, b) => cMap[b] - cMap[a]);
  makeChart("cCategory", {{
    type: "bar",
    data: {{ labels: cKeys, datasets: [{{ label: "Revenue ($)", data: cKeys.map(k => +cMap[k].toFixed(2)), backgroundColor: "#0F766E", borderRadius: 5 }}] }},
    options: {{ indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ x: {{ beginAtZero: true }} }} }}
  }});

  // Daypart
  const dMap = {{}};
  rows.forEach(r => dMap[r.daypart] = (dMap[r.daypart] || 0) + r.revenue);
  const dKeys = Object.keys(dMap).sort((a, b) => dMap[b] - dMap[a]);
  const legPos = window.innerWidth < 640 ? "bottom" : "right";
  makeChart("cDaypart", {{
    type: "doughnut",
    data: {{ labels: dKeys, datasets: [{{ data: dKeys.map(k => +dMap[k].toFixed(2)), backgroundColor: ["#92400E", "#0F766E", "#D97706", "#CBD5E1"] }}] }},
    options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: legPos }} }} }}
  }});

  // Top 10 Products
  const pRows = DATA.products.filter(r =>
    (s === "ALL" || r.store_location === s) &&
    (m === "ALL" || DATA.main.some(mr => mr.month_name === m && mr.year_month === r.year_month)) &&
    (c === "ALL" || r.product_category === c)
  );
  const pAgg = {{}};
  pRows.forEach(r => {{
    const k = r.product_detail + "||" + r.product_category;
    if (!pAgg[k]) pAgg[k] = {{ name: r.product_detail, cat: r.product_category, rev: 0, units: 0 }};
    pAgg[k].rev += r.revenue;
    pAgg[k].units += r.units;
  }});
  const top10 = Object.values(pAgg).sort((a, b) => b.rev - a.rev).slice(0, 10);
  document.getElementById("tProducts").innerHTML = top10.length
    ? top10.map(p =>
        `<tr><td>${{p.name}}</td><td>${{p.cat}}</td><td class="num">${{fmtInt(p.units)}}</td><td class="num">${{fmtUSD(p.rev)}}</td><td class="num">${{fmtUSD(p.units ? p.rev / p.units : 0)}}</td></tr>`
      ).join("")
    : `<tr><td colspan="5" style="text-align:center;color:#64748B;padding:16px;">No product records match the selected filters.</td></tr>`;
}}

[fStore, fMonth, fCat].forEach(el => el.addEventListener("change", render));
document.getElementById("btnReset").addEventListener("click", () => {{
  fStore.value = "ALL"; fMonth.value = "ALL"; fCat.value = "ALL"; render();
}});
window.addEventListener("resize", () => render());
render();
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    PAGES_HTML.parent.mkdir(parents=True, exist_ok=True)
    PAGES_HTML.write_text(html, encoding="utf-8")
    print("INTERACTIVE_HTML_OK:", OUT_HTML, "and", PAGES_HTML)


if __name__ == "__main__":
    main()
