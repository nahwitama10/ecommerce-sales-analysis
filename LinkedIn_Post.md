# LinkedIn Publishing Kit — TokoKita E-Commerce Data Analysis

Below are **two ready-to-post LinkedIn drafts** (one story/insight-driven, one technical/concise) plus a **carousel slide order** using the charts already saved in `images/`.

Before posting:
1. Replace `https://github.com/nahwitama10/ecommerce-sales-analysis` and `https://nahwitama10.github.io/ecommerce-sales-analysis/dashboard/` with your actual URLs.
2. Attach **4–5 images** from `images/` (or export them into a PDF carousel — carousels get strong engagement on LinkedIn):
   - Slide 1: `images/01_monthly_revenue.png` (or a screenshot of `dashboard/index.html`)
   - Slide 2: `images/03_category_revenue_vs_profit.png`
   - Slide 3: `images/06_channel_quality.png`
   - Slide 4: `images/07_delivery_rating_region.png`
   - Slide 5: `images/08_payment_cancellation.png`

---

## Option A — Business Storytelling Hook (Recommended)

**Revenue grew +66% YoY. So why did gross margin drop — and where was Rp308M leaking out the back door?** 📈🔍

I just wrapped up an end-to-end **E-Commerce Sales, Retention & Operations Analytics** project (**Python + SQL + Interactive Plotly Dashboard**) analyzing **23,200+ orders** and **Rp13.39B** in revenue across 24 Indonesian cities.

Instead of stopping at vanity top-line metrics, I wanted to answer the question leadership actually cares about: *"Is our growth healthy?"*

Here are 5 findings that stood out:

1️⃣ **High Revenue ≠ High Profit**
Electronics was the #1 revenue driver (**28.7%** of sales), yet it contributed only **9.0%** of gross profit (8.4% margin). Meanwhile, Home & Living, Fashion, and Beauty drove **63.7% of total profit** from 42.7% of sales.

2️⃣ **Acquisition Shifted Toward Lower-LTV Channels**
In 2024, Paid Social & Influencer grew from **31% → 40%** of new customer acquisitions. The catch? Their 180-day customer value is **~23% lower** than Referral customers, with repeat rates of ~32% vs. 50% for Referral.

3️⃣ **Repeat Buyers Carry the Business**
Only ~16% of new buyers come back in Month 1 — yet the **41% of customers who do repeat generate 67% of total revenue**.

4️⃣ **The 4-Day Delivery Cliff**
Orders delivered in 1–2 days average **4.55 ★** (only 5% low ratings). Once delivery crosses **7+ days** in eastern regions, ratings fall to **3.36 ★** and repeat rates drop by ~8 percentage points compared to Java.

5️⃣ **COD Is a Hidden Rp308M Leak**
Cash-on-Delivery orders cancelled at **16.5%** — more than **3× higher** than E-Wallets, Bank Transfers, and Cards (4.9%).

💡 **The bottom line:** By halving the COD cancellation gap (OTP confirmation + prepaid nudges), shifting 20% of paid-social acquisition into a referral loop, and adding a 30-day post-purchase retention journey, the business can unlock a conservative **+Rp343M/year (+4.1% revenue)** without increasing total ad spend.

🛠️ **Tech Stack & Repo Highlights:**
• **Data Cleaning (Python / pandas):** Standardized 123 messy city spellings, mixed date formats, duplicates & invalid quantities
• **SQL (SQLite):** 11 analytical queries using CTEs, window functions (`LAG`, `DENSE_RANK`), and monthly cohort retention matrices
• **Python (matplotlib / seaborn):** RFM customer segmentation & unit-economics visuals
• **Interactive Dashboard (Plotly.js):** Standalone HTML dashboard with live Year, Region & Channel filters

🔗 **GitHub Repo (Code, SQL & Notebook):** `https://github.com/nahwitama10/ecommerce-sales-analysis`
📊 **Live Interactive Dashboard:** `https://nahwitama10.github.io/ecommerce-sales-analysis/dashboard/`

*(Note: Dataset is 100% synthetic & reproducible, modelled on Indonesian e-commerce seasonality including Ramadan/Lebaran and 9.9–12.12 mega-sales.)*

I'd love feedback from fellow data analysts and e-commerce folks — what metric do you check first when top-line growth looks "too good"? 👇

#DataAnalytics #DataAnalyst #SQL #Python #PortfolioProject #EcommerceAnalytics #BusinessIntelligence #Plotly #CustomerRetention

---

## Option B — Short & Punchy (Technical + Impact)

Built a full-stack **Data Analyst Portfolio Project** covering the complete analytics workflow — from messy raw CSVs to SQL warehouse queries, Python cohort/RFM analysis, and a zero-server interactive HTML dashboard. 🚀

**The Business Case:**
Analyzed 2 years of Indonesian e-commerce transactions (`23,240` orders · `12,265` customers · `Rp13.39B` net revenue) to diagnose why **+66% YoY revenue growth** came with shrinking gross margins (`27.4% → 26.3%`).

**What the data revealed:**
• **Margin mix illusion:** Electronics = 29% of revenue, only 9% of gross profit.
• **CAC quality drift:** Paid Social + Influencer jumped to 40% of new buyers, but retain at 32% vs. 50% for Referrals.
• **Operational leakage:** COD orders cancel at **16.5%** (vs. 4.9% prepaid), costing **Rp308M** in 2024.
• **Sized Action Plan:** 3 targeted initiatives (COD verification, referral reallocation, 30-day post-purchase CRM) worth **~Rp343M/yr (+4.1% revenue)**.

**What's inside the repo:**
✅ Reproducible synthetic data generator + data-quality cleaning pipeline (`pandas`)
✅ 11 business SQL queries with CTEs, `LAG` YoY/MoM growth, `DENSE_RANK`, and cohort retention (`SQLite`)
✅ Executed Jupyter Notebook with RFM segmentation & 8 publication-ready charts (`matplotlib` / `seaborn`)
✅ Interactive `Plotly.js` dashboard hostable directly on GitHub Pages

🔗 **Explore the code & notebook:** `https://github.com/nahwitama10/ecommerce-sales-analysis`
📊 **Try the live dashboard:** `https://nahwitama10.github.io/ecommerce-sales-analysis/dashboard/`

Open to feedback and connecting with data teams!

#DataAnalyst #Python #SQL #Pandas #DataVisualization #AnalyticsPortfolio #Ecommerce
