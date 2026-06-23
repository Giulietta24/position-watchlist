import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime

st.set_page_config(
    page_title="Watchlist Dashboard",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Watchlist Opportunity Dashboard")

# -----------------------------------
# Sidebar
# -----------------------------------

default_tickers = "RKLB,SOFI,PLTR,TSLA,AMD,NVDA"

ticker_input = st.sidebar.text_input(
    "Tickers",
    value=default_tickers
)

tickers = [t.strip().upper() for t in ticker_input.split(",")]

# -----------------------------------
# Helper Functions
# -----------------------------------

@st.cache_data(ttl=3600)
def get_data(ticker):

    stock = yf.Ticker(ticker)

    hist = stock.history(period="1y")

    if len(hist) < 200:
        return None

    info = stock.info

    hist["MA20"] = hist["Close"].rolling(20).mean()
    hist["MA50"] = hist["Close"].rolling(50).mean()
    hist["MA200"] = hist["Close"].rolling(200).mean()

    close = hist["Close"].iloc[-1]

    ma20 = hist["MA20"].iloc[-1]
    ma50 = hist["MA50"].iloc[-1]
    ma200 = hist["MA200"].iloc[-1]

    high52 = hist["High"].max()
    low52 = hist["Low"].min()

    try:
        target_price = info.get("targetMeanPrice", np.nan)
    except:
        target_price = np.nan

    try:
        pe = info.get("forwardPE", np.nan)
    except:
        pe = np.nan

    try:
        peg = info.get("pegRatio", np.nan)
    except:
        peg = np.nan

    try:
        beta = info.get("beta", np.nan)
    except:
        beta = np.nan

    upside = np.nan

    if pd.notna(target_price):
        upside = ((target_price - close) / close) * 100

    trend_score = 0

    if close > ma20:
        trend_score += 10

    if close > ma50:
        trend_score += 20

    if close > ma200:
        trend_score += 30

    if ma20 > ma50:
        trend_score += 20

    if ma50 > ma200:
        trend_score += 20

    trend_score = min(100, trend_score)

    fair_value = target_price

    valuation_score = 50

    if pd.notna(fair_value):

        discount = ((fair_value - close) / close) * 100

        valuation_score = np.clip(
            50 + discount,
            0,
            100
        )

    long_score = (
        trend_score * 0.5 +
        valuation_score * 0.5
    )

    short_score = (
        (100 - trend_score) * 0.5 +
        (100 - valuation_score) * 0.5
    )

    return {

        "Ticker": ticker,

        "Price": round(close, 2),

        "52W High": round(high52, 2),

        "52W Low": round(low52, 2),

        "% From High":
        round(
            ((close - high52) / high52) * 100,
            2
        ),

        "% From Low":
        round(
            ((close - low52) / low52) * 100,
            2
        ),

        "MA20": round(ma20, 2),

        "MA50": round(ma50, 2),

        "MA200": round(ma200, 2),

        "% vs MA20":
        round(
            ((close - ma20) / ma20) * 100,
            2
        ),

        "% vs MA50":
        round(
            ((close - ma50) / ma50) * 100,
            2
        ),

        "% vs MA200":
        round(
            ((close - ma200) / ma200) * 100,
            2
        ),

        "Golden Cross":
        ma50 > ma200,

        "Fair Value":
        round(fair_value, 2)
        if pd.notna(fair_value)
        else np.nan,

        "Upside %":
        round(upside, 2)
        if pd.notna(upside)
        else np.nan,

        "Forward PE":
        pe,

        "PEG":
        peg,

        "Beta":
        beta,

        "Trend Score":
        round(trend_score, 0),

        "Long Score":
        round(long_score, 0),

        "Short Score":
        round(short_score, 0)
    }

# -----------------------------------
# Build Dashboard
# -----------------------------------

rows = []

with st.spinner("Loading watchlist..."):

    for ticker in tickers:

        try:

            data = get_data(ticker)

            if data:
                rows.append(data)

        except Exception:
            pass

df = pd.DataFrame(rows)

if len(df):

    st.subheader("Watchlist")

    st.dataframe(
        df.sort_values(
            "Long Score",
            ascending=False
        ),
        use_container_width=True
    )

    st.subheader("Top Long Opportunities")

    st.dataframe(
        df.sort_values(
            "Long Score",
            ascending=False
        ).head(10),
        use_container_width=True
    )

    st.subheader("Top Short Opportunities")

    st.dataframe(
        df.sort_values(
            "Short Score",
            ascending=False
        ).head(10),
        use_container_width=True
    )

else:

    st.warning("No data found.")
