"""
app.py — Streamlit dashboard for the systematic trading backtester
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from backtester import (
    fetch_data,
    strategy_ma_crossover,
    strategy_momentum_mean_reversion,
    buy_and_hold,
    run_backtest,
    compute_metrics,
    get_drawdown_series,
)

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────

st.set_page_config(
    page_title="Systematic Trading Backtester",
    page_icon="📈",
    layout="wide",
)

st.title("📈 Systematic Trading Backtester")
st.markdown("Backtest two quantitative strategies against a buy-and-hold benchmark. Built with Python, yfinance & Streamlit.")

# ─────────────────────────────────────────
# SIDEBAR — PARAMETERS
# ─────────────────────────────────────────

st.sidebar.header("⚙️ Parameters")

ticker = st.sidebar.text_input("Ticker Symbol", value="SPY").upper()
start_date = st.sidebar.date_input("Start Date", value=pd.Timestamp("2018-01-01"))
end_date = st.sidebar.date_input("End Date", value=pd.Timestamp("2024-12-31"))
initial_capital = st.sidebar.number_input("Initial Capital (USD)", value=100_000, step=10_000)
risk_free_rate = st.sidebar.slider("Risk-Free Rate (%)", 0.0, 8.0, 5.0, 0.25) / 100

st.sidebar.markdown("---")
st.sidebar.subheader("MA Crossover Settings")
short_window = st.sidebar.slider("Short MA Window (days)", 5, 50, 20)
long_window = st.sidebar.slider("Long MA Window (days)", 20, 200, 50)

st.sidebar.markdown("---")
st.sidebar.subheader("Momentum + Mean Reversion Settings")
momentum_window = st.sidebar.slider("Momentum Lookback (days)", 5, 60, 20)
z_threshold = st.sidebar.slider("Z-Score Threshold", 0.5, 3.0, 1.5, 0.1)

run_btn = st.sidebar.button("▶ Run Backtest", type="primary", use_container_width=True)

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────

if run_btn:
    with st.spinner(f"Fetching data for {ticker}..."):
        try:
            df = fetch_data(ticker, str(start_date), str(end_date))
        except Exception as e:
            st.error(f"Failed to fetch data: {e}")
            st.stop()

    if df.empty or len(df) < long_window + 10:
        st.error("Not enough data for the selected date range and window sizes. Try a longer date range.")
        st.stop()

    # Signals
    sig_ma = strategy_ma_crossover(df, short_window, long_window)
    sig_mmr = strategy_momentum_mean_reversion(df, momentum_window, z_threshold)
    sig_bh = buy_and_hold(df)

    # Backtests
    res_ma = run_backtest(df, sig_ma, initial_capital)
    res_mmr = run_backtest(df, sig_mmr, initial_capital)
    res_bh = run_backtest(df, sig_bh, initial_capital)

    # Metrics
    metrics_ma = compute_metrics(res_ma, initial_capital, risk_free_rate)
    metrics_mmr = compute_metrics(res_mmr, initial_capital, risk_free_rate)
    metrics_bh = compute_metrics(res_bh, initial_capital, risk_free_rate)

    # ─────────────────────────────────────────
    # METRICS TABLE
    # ─────────────────────────────────────────

    st.subheader("📊 Performance Summary")

    metric_names = list(metrics_bh.keys())
    col_labels = ["Metric", "MA Crossover", "Momentum + MR", "Buy & Hold"]
    rows = []
    for m in metric_names:
        rows.append([m, metrics_ma[m], metrics_mmr[m], metrics_bh[m]])

    metrics_df = pd.DataFrame(rows, columns=col_labels)
    st.dataframe(metrics_df.set_index("Metric"), use_container_width=True)

    # ─────────────────────────────────────────
    # PORTFOLIO VALUE CHART
    # ─────────────────────────────────────────

    st.subheader("💰 Portfolio Value Over Time")

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=res_ma.index, y=res_ma["portfolio_value"],
        name="MA Crossover", line=dict(color="#2563eb", width=2)
    ))
    fig1.add_trace(go.Scatter(
        x=res_mmr.index, y=res_mmr["portfolio_value"],
        name="Momentum + MR", line=dict(color="#16a34a", width=2)
    ))
    fig1.add_trace(go.Scatter(
        x=res_bh.index, y=res_bh["portfolio_value"],
        name="Buy & Hold", line=dict(color="#9ca3af", width=1.5, dash="dash")
    ))
    fig1.update_layout(
        yaxis_title="Portfolio Value (USD)",
        xaxis_title="Date",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        height=420,
    )
    st.plotly_chart(fig1, use_container_width=True)

    # ─────────────────────────────────────────
    # DRAWDOWN CHART
    # ─────────────────────────────────────────

    st.subheader("📉 Drawdown")

    dd_ma = get_drawdown_series(res_ma)
    dd_mmr = get_drawdown_series(res_mmr)
    dd_bh = get_drawdown_series(res_bh)

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=dd_ma.index, y=dd_ma * 100,
        name="MA Crossover", line=dict(color="#2563eb"), fill="tozeroy", fillcolor="rgba(37,99,235,0.08)"
    ))
    fig2.add_trace(go.Scatter(
        x=dd_mmr.index, y=dd_mmr * 100,
        name="Momentum + MR", line=dict(color="#16a34a"), fill="tozeroy", fillcolor="rgba(22,163,74,0.08)"
    ))
    fig2.add_trace(go.Scatter(
        x=dd_bh.index, y=dd_bh * 100,
        name="Buy & Hold", line=dict(color="#9ca3af", dash="dash")
    ))
    fig2.update_layout(
        yaxis_title="Drawdown (%)",
        xaxis_title="Date",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        height=320,
    )
    st.plotly_chart(fig2, use_container_width=True)

    # ─────────────────────────────────────────
    # SIGNAL CHART (MA Crossover)
    # ─────────────────────────────────────────

    st.subheader("🔀 MA Crossover — Price & Signals")

    short_ma = df["price"].rolling(short_window).mean()
    long_ma = df["price"].rolling(long_window).mean()

    fig3 = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25],
                         vertical_spacing=0.05)
    fig3.add_trace(go.Scatter(x=df.index, y=df["price"], name="Price",
                              line=dict(color="#374151", width=1)), row=1, col=1)
    fig3.add_trace(go.Scatter(x=short_ma.index, y=short_ma,
                              name=f"MA{short_window}", line=dict(color="#2563eb", width=1.5)), row=1, col=1)
    fig3.add_trace(go.Scatter(x=long_ma.index, y=long_ma,
                              name=f"MA{long_window}", line=dict(color="#dc2626", width=1.5)), row=1, col=1)
    fig3.add_trace(go.Scatter(x=res_ma.index, y=res_ma["signal"],
                              name="Position (1=Long, 0=Cash)", line=dict(color="#7c3aed"),
                              fill="tozeroy", fillcolor="rgba(124,58,237,0.1)"), row=2, col=1)
    fig3.update_layout(height=500, hovermode="x unified",
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
    fig3.update_yaxes(title_text="Price", row=1, col=1)
    fig3.update_yaxes(title_text="Signal", row=2, col=1)
    st.plotly_chart(fig3, use_container_width=True)

    # ─────────────────────────────────────────
    # RAW DATA
    # ─────────────────────────────────────────

    with st.expander("🗂 Raw Strategy Returns Data"):
        combined = pd.DataFrame({
            "Price": df["price"],
            "MA Signal": res_ma["signal"],
            "MA Daily Return": res_ma["strategy_return"].map("{:.4%}".format),
            "MMR Signal": res_mmr["signal"],
            "MMR Daily Return": res_mmr["strategy_return"].map("{:.4%}".format),
        })
        st.dataframe(combined.tail(100), use_container_width=True)

else:
    st.info("👈 Configure your parameters in the sidebar and click **Run Backtest** to start.")
    st.markdown("""
    ### How it works
    **Strategy 1 — MA Crossover:** Goes long when the short-term moving average crosses above the long-term moving average. A classic trend-following approach.

    **Strategy 2 — Momentum + Mean Reversion:** Uses a rolling z-score of daily returns. Goes long when recent momentum is positive but price is not overextended (z-score within threshold). Combines both trend and reversion signals.

    **Benchmark:** Buy-and-hold the selected ticker for the full period.

    **Metrics explained:**
    - **Sharpe Ratio** — risk-adjusted return (excess return per unit of volatility). >1 is good, >2 is excellent.
    - **Max Drawdown** — largest peak-to-trough decline. Measures downside risk.
    - **Calmar Ratio** — CAGR divided by max drawdown. Higher = better risk-adjusted growth.
    - **Win Rate** — % of trading days with positive returns.
    """)
