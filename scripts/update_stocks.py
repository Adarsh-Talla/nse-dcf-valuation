import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

# Nifty 50 Constituents (NSE Tickers)
NIFTY_50_TICKERS = [
    "CIPLA.NS", "TCS.NS", "RELIANCE.NS", "HDFCBANK.NS", "ICICIBANK.NS",
    "INFY.NS", "ITC.NS", "BHARTIARTL.NS", "SBIN.NS", "LT.NS",
    "SUNPHARMA.NS", "HINDUNILVR.NS", "AXISBANK.NS", "KOTAKBANK.NS", "M&M.NS",
    "MARUTI.NS", "BAJFINANCE.NS", "HCLTECH.NS", "NTPC.NS", "TITAN.NS",
    "ULTRACEMCO.NS", "ASIANPAINT.NS", "TATAMOTORS.NS", "POWERGRID.NS", "ONGC.NS",
    "ADANIENT.NS", "ADANIPORTS.NS", "WIPRO.NS", "COALINDIA.NS", "BAJAJFINSV.NS",
    "NESTLEIND.NS", "JSWSTEEL.NS", "TATASTEEL.NS", "DRREDDY.NS", "GRASIM.NS",
    "TECHM.NS", "HINDALCO.NS", "BAJAJ-AUTO.NS", "EICHERMOT.NS", "APOLLOHOSP.NS",
    "DIVISLAB.NS", "BRITANNIA.NS", "SBILIFE.NS", "HDFCLIFE.NS", "HEROMOTOCO.NS",
    "INDUSINDBK.NS", "TATACONSUM.NS", "SHRIRAMFIN.NS", "TRENT.NS", "BEL.NS"
]

CRORE = 1e7


def safe_float(val, default=0.0):
    try:
        if val is None:
            return default
        return float(val)
    except (TypeError, ValueError):
        return default


def fetch_stock_snapshot(ticker: str):
    try:
        tk = yf.Ticker(ticker)
        info = tk.info or {}

        price = safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))
        if price <= 0:
            return None

        prev_close = safe_float(info.get("previousClose"), price)
        change = price - prev_close
        change_pct = (change / prev_close * 100.0) if prev_close > 0 else 0.0

        mcap_cr = safe_float(info.get("marketCap")) / CRORE
        revenue_cr = safe_float(info.get("totalRevenue")) / CRORE
        cash_cr = safe_float(info.get("totalCash")) / CRORE
        debt_cr = safe_float(info.get("totalDebt")) / CRORE
        shares_cr = safe_float(info.get("sharesOutstanding")) / CRORE

        if shares_cr <= 0 and mcap_cr > 0:
            shares_cr = mcap_cr / price

        ebit_margin = safe_float(info.get("operatingMargins"), 0.18) * 100.0
        ebit_margin = max(2.0, min(55.0, ebit_margin))

        rev_growth_raw = safe_float(info.get("revenueGrowth"), 0.11) * 100.0
        rev_growth = max(4.0, min(25.0, rev_growth_raw if rev_growth_raw > 0 else 11.0))

        beta = safe_float(info.get("beta"), 1.0)
        beta = max(0.3, min(2.2, beta))

        # Estimate sensible WACC from CAPM (India 10Y G-Sec 6.85% + Beta * 6.5% ERP)
        est_wacc = round(max(8.5, min(16.0, 6.85 + beta * 6.5)), 1)
        exit_mult = safe_float(info.get("enterpriseToEbitda"), 16.0)
        exit_mult = round(max(6.0, min(35.0, exit_mult if exit_mult > 0 else 16.0)), 1)

        return {
            "ticker": ticker,
            "name": info.get("shortName") or info.get("longName") or ticker.replace(".NS", ""),
            "sector": info.get("sector") or "Equities",
            "price": round(price, 2),
            "change": round(change, 2),
            "changePct": round(change_pct, 2),
            "low52": round(safe_float(info.get("fiftyTwoWeekLow"), price * 0.85), 2),
            "high52": round(safe_float(info.get("fiftyTwoWeekHigh"), price * 1.15), 2),
            "mcap": round(mcap_cr, 1),
            "pe": round(safe_float(info.get("trailingPE"), 0.0), 1) or None,
            "beta": round(beta, 2),
            "revenue": round(revenue_cr, 1) if revenue_cr > 0 else round(mcap_cr * 0.25, 1),
            "ebitMargin": round(ebit_margin, 1),
            "cash": round(cash_cr, 1),
            "debt": round(debt_cr, 1),
            "shares": round(shares_cr, 2),
            "revGrowth": round(rev_growth, 1),
            "daPct": 4.0,
            "capexPct": 5.5,
            "nwcPct": 8.0,
            "wacc": est_wacc,
            "termGrowth": 5.0,
            "exitMultiple": exit_mult,
        }
    except Exception as exc:
        print(f"[WARN] Skipping {ticker}: {exc}")
        return None


def main():
    ist = timezone(timedelta(hours=5, minutes=30))
    now_ist = datetime.now(ist).strftime("%Y-%m-%d %H:%M IST")

    results = []
    for ticker in NIFTY_50_TICKERS:
        print(f"Fetching {ticker}...")
        row = fetch_stock_snapshot(ticker)
        if row:
            results.append(row)

    payload = {
        "last_updated": now_ist,
        "count": len(results),
        "stocks": results,
    }

    with open("stocks_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Saved {len(results)} stocks to stocks_data.json at {now_ist}")


if __name__ == "__main__":
    main()
