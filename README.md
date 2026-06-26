# Systematic Trading Backtester

A Python backtesting framework for systematic equity strategies, with an interactive Streamlit dashboard.

Built as part of a quant finance portfolio project.

---

## Strategies

### 1. Moving Average Crossover
A classic trend-following strategy. Goes long when the short-term MA crosses above the long-term MA, and moves to cash otherwise. Avoids look-ahead bias by lagging signals by one day.

### 2. Momentum + Mean Reversion
Uses a rolling z-score of daily returns to combine momentum and mean reversion signals. Goes long when recent momentum is positive but price is not overextended (z-score within a configurable threshold).

Both strategies are benchmarked against **buy-and-hold**.

---

## Risk Metrics

| Metric | Description |
|---|---|
| **Sharpe Ratio** | Annualised risk-adjusted return (excess return / volatility) |
| **Max Drawdown** | Largest peak-to-trough decline |
| **Calmar Ratio** | CAGR / Max Drawdown — measures return per unit of drawdown risk |
| **CAGR** | Compound Annual Growth Rate |
| **Win Rate** | % of active trading days with positive returns |

---

## Tech Stack

- `yfinance` — market data
- `pandas` / `numpy` — signal generation and portfolio simulation
- `streamlit` — interactive dashboard
- `plotly` — charts

---

## Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/backtester.git
cd backtester

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the dashboard
streamlit run app.py
```

---

## Project Structure

```
backtester/
├── backtester.py     # Core engine: data fetching, strategies, metrics
├── app.py            # Streamlit dashboard
├── requirements.txt
└── README.md
```

---

## Usage

1. Enter a ticker (e.g. `SPY`, `AAPL`, `QQQ`)
2. Set your date range and initial capital
3. Tune strategy parameters in the sidebar
4. Click **Run Backtest**

The dashboard shows portfolio value over time, drawdown curves, signal overlays on price, and a full metrics table.

---

## Deployment

Deploy free on [Streamlit Community Cloud](https://streamlit.io/cloud):
1. Push this repo to GitHub
2. Connect it at share.streamlit.io
3. Set main file as `app.py`
