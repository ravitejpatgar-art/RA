import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from textblob import TextBlob

st.set_page_config(page_title="AI Stock Dashboard", layout="wide")

st.title("📊 AI Stock Analysis Dashboard")

# ---------------- SIDEBAR ----------------
st.sidebar.header("Controls")

stock_symbol = st.sidebar.text_input("Stock Symbol", "TSLA")
compare_symbol = st.sidebar.text_input("Compare With", "AAPL")
period = st.sidebar.selectbox("Period", ["1mo", "3mo", "6mo", "1y"], index=2)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data(symbol):
    data = yf.download(symbol, period=period)
    return data

data = load_data(stock_symbol)
data2 = load_data(compare_symbol)

# ---------------- CHECK DATA ----------------
if data.empty:
    st.error("No data found")
    st.stop()

# Fix multi-column issue
if hasattr(data.columns, "levels"):
    data.columns = data.columns.get_level_values(0)

# ---------------- INDICATORS ----------------
data["MA20"] = data["Close"].rolling(20).mean()
data["MA50"] = data["Close"].rolling(50).mean()

# Buy/Sell Signal
data["Signal"] = 0
data.loc[data["MA20"] > data["MA50"], "Signal"] = 1
data.loc[data["MA20"] < data["MA50"], "Signal"] = -1
latest_signal = data["Signal"].iloc[-1]

# ---------------- KPI METRICS ----------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("Open", f"{data['Open'].iloc[-1]:.2f}")
col2.metric("High", f"{data['High'].iloc[-1]:.2f}")
col3.metric("Low", f"{data['Low'].iloc[-1]:.2f}")
col4.metric("Close", f"{data['Close'].iloc[-1]:.2f}")

# ---------------- MAIN LAYOUT ----------------
col_left, col_right = st.columns([3, 1])

# ---------------- CANDLESTICK ----------------
with col_left:
    st.subheader("📈 Candlestick Chart")

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=data.index,
        open=data["Open"],
        high=data["High"],
        low=data["Low"],
        close=data["Close"],
        name="Price"
    ))

    # Moving averages
    fig.add_trace(go.Scatter(x=data.index, y=data["MA20"], name="MA20", line=dict(color="orange")))
    fig.add_trace(go.Scatter(x=data.index, y=data["MA50"], name="MA50", line=dict(color="blue")))

    # Volume
    fig.add_trace(go.Bar(
        x=data.index,
        y=data["Volume"],
        name="Volume",
        opacity=0.3
    ))

    fig.update_layout(
        template="plotly_dark",
        height=600,
        xaxis_title="Date",
        yaxis_title="Price"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- RIGHT PANEL ----------------
with col_right:
    st.subheader("💰 Latest Price")
    latest_price = data["Close"].iloc[-1]
    st.metric(stock_symbol, f"{latest_price:.2f}")

    st.subheader("📊 Signal")

    if latest_signal == 1:
        st.success("📈 BUY Signal")
    elif latest_signal == -1:
        st.error("📉 SELL Signal")
    else:
        st.warning("⚖️ HOLD")

# ---------------- SENTIMENT ----------------
st.subheader("🧠 News Sentiment")

news = st.text_area("Enter News", "Company profit increased strongly")

if news:
    score = TextBlob(news).sentiment.polarity

    if score > 0:
        st.success(f"Positive 😊 (Score: {score:.2f})")
    elif score < 0:
        st.error(f"Negative 😟 (Score: {score:.2f})")
    else:
        st.warning("Neutral 😐")

# ---------------- STOCK COMPARISON ----------------
st.subheader("📊 Stock Comparison")

if not data2.empty:
    if hasattr(data2.columns, "levels"):
        data2.columns = data2.columns.get_level_values(0)

    fig2 = go.Figure()

    fig2.add_trace(go.Scatter(
        x=data.index,
        y=data["Close"],
        name=stock_symbol
    ))

    fig2.add_trace(go.Scatter(
        x=data2.index,
        y=data2["Close"],
        name=compare_symbol
    ))

    fig2.update_layout(template="plotly_dark", height=400)

    st.plotly_chart(fig2, use_container_width=True)