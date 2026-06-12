import pandas as pd
import streamlit as st
import yfinance as yf

# Page Configuration
st.set_page_config(
    page_title="Nifty 50 Pivot & Volume Screener", page_icon="📈", layout="wide"
)

st.title("📈 Nifty 50 Support, Resistance & Volume Screener")
st.markdown(
    "This app screens all Nifty 50 stocks to find which ones are trading near their **S1 (Support 1)** or **R1 (Resistance 1)** levels, "
    "while analyzing if the move is backed by **High Volume** (relative to its 20-day average)."
)

# Sidebar Options
st.sidebar.header("Screener Settings")
threshold_pct = st.sidebar.slider(
    "Proximity Threshold (%)",
    min_value=0.1,
    max_value=2.0,
    value=0.5,
    step=0.1,
    help="How close the current price needs to be to the pivot level.",
)

# Complete Nifty 50 Ticker List
TICKERS = [
    "ADANIENT.NS",
    "ADANIPORTS.NS",
    "APOLLOHOSP.NS",
    "ASIANPAINT.NS",
    "AXISBANK.NS",
    "BAJAJ-AUTO.NS",
    "BAJFINANCE.NS",
    "BAJAJFINSV.NS",
    "BEL.NS",
    "BHARTIARTL.NS",
    "CIPLA.NS",
    "COALINDIA.NS",
    "DRREDDY.NS",
    "EICHERMOT.NS",
    "ETERNAL.NS",
    "GRASIM.NS",
    "HCLTECH.NS",
    "HDFCBANK.NS",
    "HDFCLIFE.NS",
    "HEROMOTOCO.NS",
    "HINDALCO.NS",
    "HINDUNILVR.NS",
    "ICICIBANK.NS",
    "ITC.NS",
    "INDIGO.NS",
    "INFY.NS",
    "JSWSTEEL.NS",
    "JIOFIN.NS",
    "KOTAKBANK.NS",
    "LT.NS",
    "M&M.NS",
    "MARUTI.NS",
    "MAXHEALTH.NS",
    "NESTLEIND.NS",
    "NTPC.NS",
    "ONGC.NS",
    "POWERGRID.NS",
    "RELIANCE.NS",
    "SBILIFE.NS",
    "SHRIRAMFIN.NS",
    "SBIN.NS",
    "SUNPHARMA.NS",
    "TCS.NS",
    "TATACONSUM.NS",
    "TATAMOTORS.NS",
    "TATASTEEL.NS",
    "TECHM.NS",
    "TITAN.NS",
    "TRENT.NS",
    "ULTRACEMCO.NS",
    "WIPRO.NS",
]


def calculate_pivot_levels(df):
    """Calculates S1 and R1 using Pivot Points from the previous day's candle."""
    if len(df) < 2:
        return None, None
    prev_day = df.iloc[-2]
    high, low, close = prev_day["High"], prev_day["Low"], prev_day["Close"]
    pivot = (high + low + close) / 3
    r1 = (2 * pivot) - low
    s1 = (2 * pivot) - high
    return s1, r1


def format_vol(v):
    """Safely formats large volume integers into clean strings."""
    if pd.isna(v) or v is None:
        return "0"
    return f"{v/1000000:.2f}M" if v >= 1000000 else f"{v/100:.1f}K"


# Action Button to run the scan
if st.button("🔍 Run Nifty 50 Scan"):
    near_s1 = []
    near_r1 = []

    progress_bar = st.progress(0)
    status_text = st.empty()

    for idx, ticker in enumerate(TICKERS):
        status_text.text(f"Scanning {ticker}...")
        progress_bar.progress((idx + 1) / len(TICKERS))

        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period="35d", interval="1d")

            if df.empty or len(df) < 22:
                continue

            s1, r1 = calculate_pivot_levels(df)
            if s1 is None or r1 is None:
                continue

            last_row = df.iloc[-1]
            if (
                pd.isna(last_row["Close"])
                or pd.isna(last_row["Volume"])
                or last_row["Volume"] == 0
            ):
                continue

            current_price = last_row["Close"]
            current_volume = last_row["Volume"]

            avg_20_volume = df.iloc[-21:-1]["Volume"].mean()
            vol_ratio = current_volume / avg_20_volume if avg_20_volume > 0 else 1.0

            dist_to_s1 = abs((current_price - s1) / s1) * 100
            dist_to_r1 = abs((current_price - r1) / r1) * 100

            # Safe single-line dictionary structure to avoid syntax errors
            if dist_to_s1 <= threshold_pct:
                near_s1.append(
                    {
                        "Ticker": ticker.replace(".NS", ""),
                        "Live Price (₹)": round(current_price, 2),
                        "S1 Support (₹)": round(s1, 2),
                        "Gap (%)": round(dist_to_s1, 2),
                        "Today's Vol": format_vol(current_volume),
                        "20D Avg Vol": format_vol(avg_20_volume),
                        "Vol Surge (x)": round(vol_ratio, 2),
                    }
                )

            if dist_to_r1 <= threshold_pct:
                near_r1.append(
                    {
                        "Ticker": ticker.replace(".NS", ""),
                        "Live Price (₹)": round(current_price, 2),
                        "R1 Resistance (₹)": round(r1, 2),
                        "Gap (%)": round(dist_to_r1, 2),
                        "Today's Vol": format_vol(current_volume),
                        "20D Avg Vol": format_vol(avg_20_volume),
                        "Vol Surge (x)": round(vol_ratio, 2),
                    }
                )

        except Exception as e:
            pass

    status_text.empty()
    progress_bar.empty()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🟢 Near Support 1 (S1)")
        if near_s1:
            st.dataframe(pd.DataFrame(near_s1), use_container_width=True)
        else:
            st.info("No stocks near S1 right now.")

    with col2:
        st.subheader("🔴 Near Resistance 1 (R1)")
        if near_r1:
            st.dataframe(pd.DataFrame(near_r1), use_container_width=True)
        else:
            st.info("No stocks near R1 right now.")
