# TokoKita E-Commerce Analytics: Growth, Profitability & Retention (2023–2024)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![Plotly](https://img.shields.io/badge/Dashboard-Plotly.js-3F4F75?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

An end-to-end **Data Analyst portfolio project** investigating revenue growth, unit economics, customer retention, acquisition channel quality, and operational leakage for **TokoKita** — a fictional Indonesian online retailer selling **350 products** across **8 categories** and **24 cities** (`23,240` cleaned orders · `12,265` customers · `Rp13.39B` net revenue over Jan 2023 – Dec 2024).

> **Live Interactive Dashboard:** Once you enable GitHub Pages on this repository, your standalone interactive dashboard will be live at `https://nahwitama10.github.io/ecommerce-sales-analysis/dashboard/` (or open [`dashboard/index.html`](dashboard/index.html) locally in any browser — no server required).

---

## Executive Summary

TokoKita's top-line net revenue grew **+66.1% YoY** in 2024 (`Rp5.03B` → `Rp8.36B`), driven by a **+57.3%** surge in completed orders. However, beneath strong top-line growth sit three structural risks — and a **Rp343M+/year (+4.1% of 2024 revenue)** immediate optimization opportunity:

| Metric | 2023 | 2024 | YoY Change |
|---|---:|---:|---:|
| **Completed Orders** | 8,078 | 12,706 | **+57.3%** |
| **Active Customers** | 4,990 | 7,740 | **+55.1%** |
| **Net Revenue** | Rp5.03B | Rp8.36B | **+66.1%** |
| **Gross Profit** | Rp1.38B | Rp2.20B | **+59.4%** |
| **Gross Margin** | 27.42% | 26.32% | **-1.10 pp** |
| **Average Order Value (AOV)** | Rp622,829 | Rp657,704 | **+5.6%** |
| **Effective Discount Rate** | 5.41% | 5.88% | **+0.47 pp** |
| **Order Cancellation Rate** | 7.20% | 7.26% | **+0.06 pp** |

---

## Key Findings & Visual Walkthrough

### 1. Growth & Seasonality — Predictable Campaign & Ramadan Peaks
![Monthly Net Revenue](images/01_monthly_revenue.png)
![Daily Seasonality](images/02_daily_seasonality.png)

- **Mega-sale double dates (`9.9`, `10.10`, `11.11`, `12.12`)** generate **2.5×** the revenue of a regular day (`Rp45.7M` vs `Rp18.0M`/day).
- **Ramadan (30 days leading to Lebaran)** lifts daily revenue by **1.19×** organically, followed by a brief holiday dip during *mudik*.

### 2. Category Unit Economics — Revenue ≠ Profit
![Category Revenue vs Profit](images/03_category_revenue_vs_profit.png)

- **Electronics** accounts for **28.7%** of net revenue (`#1` category) but only **9.0%** of gross profit due to an **8.4%** gross margin.
- **Home & Living (34.3% margin), Fashion (43.4% margin), and Beauty & Personal Care (49.2% margin)** together represent **42.7%** of revenue yet generate **63.7% of total gross profit**.

### 3. Customer Retention & RFM Segmentation
![Cohort Retention](images/04_cohort_retention.png)
![RFM Segments](images/05_rfm_segments.png)

- **Early drop-off is steep:** Only **~15–18%** of first-time buyers return in Month 1, and average Month 1–3 retention slipped from **12.1% (2023 cohorts)** to **11.1% (2024 cohorts)**.
- **Repeat buyers carry the business:** Repeat customers (**41.4%** of the customer base) generate **67.1% of total revenue**.
- **34.6% of customers are Hibernating**, while high-value *At Risk* (`560` customers, `Rp2.12M` avg spend) and *Can't Lose Them* (`54` customers, `Rp4.26M` avg spend) segments represent urgent win-back targets.

### 4. Acquisition Channel Shift — Volume vs. Customer Quality
![Channel Quality](images/06_channel_quality.png)

- In 2024, acquisition shifted heavily toward **Paid Social + Influencer** (**31.2% → 40.4%** of new customers).
- However, Paid Social (`31.5%` 180-day repeat rate, `Rp929K` 180-day value) and Influencer (`32.7%` repeat, `Rp885K` value) produce **~23–26% lower 180-day customer value** than **Referral** (`50.3%` repeat, `Rp1.19M` value) and **Email & Direct** (`47.9%` repeat, `Rp1.17M` value).

### 5. Operations — Delivery Speed & COD Cancellation Leakage
![Delivery vs Rating](images/07_delivery_rating_region.png)
![Payment Cancellation](images/08_payment_cancellation.png)

- **Delivery SLA threshold:** Orders delivered in **1–2 days** score **4.55 ★** (only `5.2%` low 1–3 ★ reviews). At **7+ days** (common in Maluku & Papua at `7.45` avg days, and Kalimantan/Sulawesi at `~5.1` days), ratings drop to **3.36 ★** with **54.3%** low reviews — pulling repeat rates down to **~35%** vs **43.0%** in Java.
- **COD revenue leak:** Cash-on-Delivery accounts for **20.6%** of orders (`4,706` orders) but suffers a **16.3% cancellation rate** (16.5% in 2024) compared to **4.9%** across prepaid/digital methods — losing **Rp308M** in cancelled gross order value in 2024 alone.

---

## Business Recommendations & Sized Impact

| # | Recommendation | Target Mechanism | Conservative Annual Impact (2024 Basis) |
|---|---|---|---|
| **1** | **Rebalance Acquisition Budget Toward Referral & CRM** | Shift 20% of Paid Social / Influencer volume into an *"Ajak Teman"* referral loop & evaluate channels on 180-day LTV rather than first-order CAC. | **+Rp150M** net revenue (**+Rp39M** gross profit) |
| **2** | **Curb COD Cancellations** | Add automated WhatsApp/OTP confirmation before dispatch for COD orders, offer free-shipping nudges for E-Wallet switchers, and cap COD after repeat refusals (halving the COD cancel gap `16.5% → 10.7%`). | **+Rp108M** net revenue (**+Rp29M** gross profit) |
| **3** | **30-Day Post-Purchase Retention Flow** | Trigger category-matched cross-sell vouchers (Home, Fashion, Beauty) at Day 10 & Day 25 after a customer's first order (`+2 pp` Month-1 repeat lift). | **+Rp85M** net revenue (**+Rp22M** gross profit) |
| **4** | **Protect Margin Mix on Mega-Sale Days** | Use Electronics as traffic anchor on `11.11`/`12.12`, cap deep Electronics voucher stacking, and bundle high-margin accessories/Home items at checkout. | Margin expansion (+0.5–1.0 pp) |
| **5** | **Regional Fulfilment Partner for Eastern Indonesia** | Pilot 3PL micro-fulfilment / cross-docking in Makassar & Balikpapan to bring Sulawesi/Kalimantan delivery under the **4-day** satisfaction threshold. | Rating lift (`3.88 → 4.2+ ★`) & repeat lift |

**Total Sized Revenue Opportunity:** **~Rp343M / year (+4.1% of 2024 net revenue, ~Rp90M gross profit)** before margin-mix and eastern logistics upside.

---

## Repository Structure

```text
ecommerce-sales-analysis/
├── dashboard/
│   └── index.html                  # Standalone interactive Plotly.js dashboard (Year/Region/Channel filters)
├── data/
│   ├── raw/                        # Raw CSVs with realistic data quality issues injected
│   └── processed/                  # Cleaned CSVs ready for BI / SQL / modelling
├── images/                         # Publication-ready charts exported by the notebook
├── notebooks/
│   └── tokokita_analysis.ipynb     # Full executed Jupyter Notebook walkthrough
├── outputs/
│   └── sql_results/                # CSV outputs of all 11 analytical SQL queries
├── sql/
│   └── analysis_queries.sql        # 11 SQL queries (CTEs, window functions, cohorts, rankings)
├── src/
│   ├── generate_data.py            # Reproducible behaviour-driven synthetic data generator (seed=42)
│   ├── clean_data.py               # Data cleaning pipeline + SQLite loader
│   ├── run_sql.py                  # Executes sql/analysis_queries.sql and exports CSV results
│   └── build_dashboard.py          # Compiles dashboard/index.html from SQLite data
├── LinkedIn_Post.md                # Ready-to-publish LinkedIn post drafts & carousel outline
├── requirements.txt
└── LICENSE                         # MIT License
```

---

## Data Engineering & Cleaning Highlights

To mirror real production exports, `src/generate_data.py` simulates Indonesian shopping behaviour and injects realistic data quality defects that `src/clean_data.py` audits and resolves:
- **140 exact duplicate order records** removed (`23,532` → `23,363` valid orders with items).
- **490 inconsistent city strings** (`"Kota Surabaya"`, `"jakarta  "`, mixed casing) standardized from `123` variants down to `24` canonical cities mapped to provinces & regions.
- **467 mixed-format timestamps** (`dd/mm/yyyy HH:MM` vs ISO `YYYY-MM-DD HH:MM:SS`) parsed cleanly.
- **75 invalid order lines** (`quantity <= 0`) filtered out; missing categorical attributes (`payment_method`, `age_group`) explicitly imputed as `"Unknown"`.

---

## Quickstart (Reproduce Everything Locally)

```bash
# 1. Clone the repository
git clone https://github.com/nahwitama10/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis

# 2. Create a virtual environment & install dependencies
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt

# 3. Run the full pipeline (generate -> clean -> SQL -> interactive dashboard)
python src/generate_data.py
python src/clean_data.py
python src/run_sql.py
python src/build_dashboard.py
```

Then open `dashboard/index.html` in your browser or launch `jupyter notebook notebooks/tokokita_analysis.ipynb`.

---

## Dataset Disclaimer & License

All data in this repository is **100% synthetic**, generated programmatically via `src/generate_data.py` (`SEED = 42`) to model realistic Indonesian e-commerce patterns without exposing any private or proprietary company information. Released under the [MIT License](LICENSE) — free to fork, adapt, and publish.
