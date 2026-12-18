# NSE All-Stock DCF Valuation Engine

An interactive, browser-based **Unlevered Free Cash Flow (FCFF) Discounted Cash Flow (DCF)** valuation platform built for **NSE Nifty 50** stocks (defaulting to **Cipla Ltd.**) and custom equity valuations — powered by a zero-server, automated daily NSE EOD pipeline via GitHub Actions.

**[Launch Live Web App](https://adarsh-talla.github.io/nse-dcf-valuation/)**

---

## Key Features

* **Nifty 50 Search + Custom Stock Mode:** Instantly search and load financials for all 50 Nifty constituents (with quick-load chips for Cipla, TCS, Reliance, Sun Pharma, ITC, and HDFC Bank), or switch to **Custom Stock Mode** to value any mid-cap, small-cap, or unlisted company manually.
* **5-Year FCFF Projection Engine:** Interactive sliders for Revenue CAGR, EBIT Margin, Tax Rate, D&A, CapEx, ΔNWC, WACC, Terminal Growth Rate, and Exit EV/EBITDA Multiple — with one-click **Bear / Base / Bull** scenario presets.
* **Reverse DCF (Market-Implied Growth):** Uses a binary-search solver to reverse-engineer the **implied 5-Year Revenue CAGR** currently priced into the stock's market price.
* **Interactive CAPM WACC Builder:** Built-in modal calculating Cost of Equity ($K_e$), After-Tax Cost of Debt, and WACC from the India 10Y G-Sec Risk-Free Rate, stock Beta, India Equity Risk Premium, and capital structure weights.
* **Dual Terminal Value & Football Field Chart:** Cross-checks Perpetuity Growth (Gordon Growth) valuation against an **Exit EV/EBITDA Multiple**, visualised alongside the **52-Week Trading Range** and Current Market Price (CMP).
* **5×5 Sensitivity Heatmap:** Colour-coded matrix mapping implied share prices across WACC and Terminal Growth Rate variations.
* **Financial Sector Guardrail:** Automatically detects Banks, NBFCs, and Insurance stocks and displays an analytical advisory explaining why standard FCFF DCF is unsuitable for financial institutions (recommending P/B vs. ROE, Residual Income, or DDM instead).
* **Export & Sharing:** Copy **Shareable Scenario Links** (URL-encoded assumptions), export full 5-year schedules to **CSV**, or print a clean **1-Page PDF Equity Research Tear-Sheet**.

---

## Architecture & Automated EOD Data Pipeline

Instead of relying on rate-limited client-side proxies or paid servers, the repository uses a lightweight 3-file static + CI/CD architecture:

```text
nse-dcf-valuation/
├── index.html                        # Self-contained DCF web app (Tailwind CSS + Chart.js)
├── stocks_data.json                  # Auto-generated daily Nifty 50 EOD snapshot
├── scripts/
│   └── update_stocks.py              # Python yfinance ETL script (converts INR to ₹ Crores)
└── .github/
    └── workflows/
        └── update_data.yml           # Scheduled GitHub Action (Mon–Fri, 4:00 PM IST)
```

1. **Daily Sync (`update_data.yml`):** Runs automatically Monday–Friday at **10:30 UTC (4:00 PM IST)** right after the NSE closes (and supports manual on-demand runs via `workflow_dispatch`).
2. **Data Extraction (`update_stocks.py`):** Fetches closing price, 1-day change, 52-week high/low, Market Cap, Trailing P/E, Beta, TTM Revenue, Operating Margin, Cash, Debt, and Diluted Shares via `yfinance`, converting all monetary figures into **₹ Crores**.
3. **Frontend (`index.html`):** Silently fetches `./stocks_data.json` on load (with a built-in fallback snapshot so the app never breaks offline).

---

## Tech Stack

* **Frontend:** HTML5, Vanilla JavaScript, Tailwind CSS, Chart.js
* **Data Pipeline:** Python 3.11, `yfinance`
* **Automation & Hosting:** GitHub Actions, GitHub Pages

---

## Disclaimer

This tool is built strictly for **educational and equity research analysis** purposes. All outputs depend on user-defined assumptions and publicly available financial data, and do not constitute investment advice.
