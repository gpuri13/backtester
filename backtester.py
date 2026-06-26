"""
backtester.py — Core engine for systematic trading backtester
Strategies: MA Crossover, Momentum + Mean Reversion
Metrics: Sharpe, Calmar, Max Drawdown, Benchmark comparison
"""

import pandas as pd
import numpy as np
import yfinance as yf


# ─────────────────────────────────────────
# DATA
# ─────────────────────────────────────────

def fetch_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    df = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
    df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    df = df[["Close"]].rename(columns={"Close": "price"})
    df = df.squeeze()
    df = pd.DataFrame({"price": df})
    df.dropna(inplace=True)
    return df


# ─────────────────────────────────────────
# STRATEGIES
# ─────────────────────────────────────────

def strategy_ma_crossover(df: pd.DataFrame, short_window: int = 20, long_window: int = 50) -> pd.Series:
    """
    Moving Average Crossover.
    Signal = 1 (long) when short MA > long MA, else 0 (cash).
    """
    short_ma = df["price"].rolling(short_window).mean()
    long_ma = df["price"].rolling(long_window).mean()
    signal = (short_ma > long_ma).astype(int)
    return signal.shift(1)  # avoid look-ahead bias


def strategy_momentum_mean_reversion(
    df: pd.DataFrame,
    momentum_window: int = 20,
    z_threshold: float = 1.5
) -> pd.Series:
    returns = df["price"].pct_change()
    rolling_mean = returns.rolling(momentum_window).mean()
    rolling_std = returns.rolling(momentum_window).std()
    z_score = (returns - rolling_mean) / rolling_std

    condition = (z_score.abs() < z_threshold) & (rolling_mean > 0)
    signal = condition.astype(int)
    return signal.shift(1)


def buy_and_hold(df: pd.DataFrame) -> pd.Series:
    """Always long — benchmark."""
    return pd.Series(1, index=df.index)


# ─────────────────────────────────────────
# BACKTEST ENGINE
# ─────────────────────────────────────────

def run_backtest(df: pd.DataFrame, signal: pd.Series, initial_capital: float = 100_000) -> pd.DataFrame:
    """
    Given price series and signal (0/1), simulate portfolio.
    Returns a DataFrame with: price, signal, daily_return, strategy_return, portfolio_value
    """
    result = df.copy()
    result["signal"] = signal
    result["daily_return"] = result["price"].pct_change()
    result["strategy_return"] = result["signal"] * result["daily_return"]
    result["portfolio_value"] = initial_capital * (1 + result["strategy_return"]).cumprod()
    result.loc[result.index[0], "portfolio_value"] = initial_capital
    return result


# ─────────────────────────────────────────
# RISK METRICS
# ─────────────────────────────────────────

def compute_metrics(result: pd.DataFrame, initial_capital: float = 100_000, risk_free_rate: float = 0.05) -> dict:
    """Compute Sharpe, Calmar, Max Drawdown, CAGR, Total Return."""
    returns = result["strategy_return"].dropna()
    portfolio = result["portfolio_value"].dropna()

    # Total return
    total_return = (portfolio.iloc[-1] / initial_capital) - 1

    # CAGR
    n_years = len(returns) / 252
    cagr = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0

    # Sharpe ratio (annualised)
    excess_returns = returns - risk_free_rate / 252
    sharpe = (excess_returns.mean() / excess_returns.std()) * np.sqrt(252) if excess_returns.std() > 0 else 0

    # Max drawdown
    rolling_max = portfolio.cummax()
    drawdown = (portfolio - rolling_max) / rolling_max
    max_drawdown = drawdown.min()

    # Calmar ratio
    calmar = cagr / abs(max_drawdown) if max_drawdown != 0 else 0

    # Win rate
    daily = returns[returns != 0]
    win_rate = (daily > 0).sum() / len(daily) if len(daily) > 0 else 0

    return {
        "Total Return": f"{total_return:.1%}",
        "CAGR": f"{cagr:.1%}",
        "Sharpe Ratio": f"{sharpe:.2f}",
        "Max Drawdown": f"{max_drawdown:.1%}",
        "Calmar Ratio": f"{calmar:.2f}",
        "Win Rate": f"{win_rate:.1%}",
    }


def get_drawdown_series(result: pd.DataFrame) -> pd.Series:
    portfolio = result["portfolio_value"].dropna()
    rolling_max = portfolio.cummax()
    return (portfolio - rolling_max) / rolling_max
