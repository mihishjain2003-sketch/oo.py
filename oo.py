# app.py
import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import datetime

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(page_title="Nifty & Sensex Live Dashboard", layout="wide")
st.title("📊 Nifty 50 & Sensex — Live Dashboard")

st.caption(f"🔄 Auto-refresh every 60 seconds | Last updated: {datetime.now().strftime('%H:%M:%S')}")

# -----------------------------
# Index Mapping
# -----------------------------
INDEXES = {
    "Nifty 50": "^NSEI",    # Yahoo Finance: Nifty 50
    "Sensex": "^BSESN"      # Yahoo Finance: Sensex
}

# -----------------------------
# Cached Data Fetching
# -----------------------------
@st.cache_data(ttl=60)
def get_index_history(ticker, period="5d", interval="1d"):
    t = yf.Ticker(ticker)
    hist = t.history(period=period, interval=interval)
    hist.index = hist.index.tz_localize(None)
    return hist

# -----------------------------
# Live Index Metrics
# -----------------------------
cols = st.columns(len(INDEXES))
for col, (name, ticker) in zip(cols, INDEXES.items()):
    with col:
        data = get_index_history(ticker, period="5d", interval="1d")
        if not data.empty:
            last = data['Close'].iloc[-1]
            prev = data['Close'].iloc[-2] if len(data) > 1 else last
            change = last - prev
            pct = (change / prev) * 100 if prev != 0 else 0
            st.metric(label=f"{name}", value=f"{last:,.2f}", delta=f"{pct:.2f}%")
        else:
            st.write(f"⚠️ No data for {ticker}")

# -----------------------------
# Interactive Chart
# -----------------------------
st.markdown("---")
selected_index = st.selectbox("📈 Select Index", list(INDEXES.keys()), index=0)
period = st.selectbox("Select Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)
interval = st.selectbox("Select Interval", ["1d", "1wk", "1mo"], index=0)

hist = get_index_history(INDEXES[selected_index], period=period, interval=interval)
st.line_chart(hist['Close'], use_container_width=True)

# -----------------------------
# Nifty 50 Constituents (Example)
# -----------------------------
st.markdown("---")
st.header("🏢 Nifty 50 Top Constituents — Live Prices")

nifty_example = [
    "RELIANCE.NS","HDFCBANK.NS","ICICIBANK.NS","TCS.NS","INFY.NS",
    "KOTAKBANK.NS","HINDUNILVR.NS","SBIN.NS","LT.NS","AXISBANK.NS"
]

@st.cache_data(ttl=60)
def fetch_quotes(ticker_list):
    df = yf.download(ticker_list, period="1d", interval="1m", progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        closes = df['Close'].iloc[-1]
    else:
        closes = df['Close']
    return closes

with st.spinner("Fetching live prices..."):
    closes = fetch_quotes(nifty_example)

prices_df = pd.DataFrame({
    "Ticker": list(closes.index),
    "Live Price (₹)": [f"{v:,.2f}" for v in closes.values]
})
st.dataframe(prices_df, use_container_width=True)

st.markdown("""
💡 *Note:*  
Data is from Yahoo Finance (refreshed every 60 seconds).  
For truly **real-time tick data**, use APIs from brokers such as **Zerodha Kite**, **Upstox**, or **TrueData**.
""")
