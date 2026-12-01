"""Shock-and-reversal tests on the 10-year Treasury. Every signal at week t uses only data up to t."""
import numpy as np
import pandas as pd
import statsmodels.api as sm


def weekly_last(s: pd.Series) -> pd.Series:
    return s.groupby(pd.Grouper(freq="W-FRI")).last().dropna()


def par_duration(y: float, n: int) -> float:
    """Modified duration of an n-year semiannual par bond at yield y (decimal)."""
    return float(n) if y <= 1e-6 else (1 - (1 + y / 2) ** (-2 * n)) / y


def bond_return(y: pd.Series, n: int) -> pd.Series:
    """Weekly return of a constant-maturity par bond: carry minus duration times the yield change."""
    y0 = y.shift(1)
    dur = y0.apply(lambda v: par_duration(v, n) if pd.notna(v) else np.nan)
    return (y0 / 52 - dur * (y - y0)).dropna()


def shock_z(dy: pd.Series, window: int) -> pd.Series:
    """Week-t yield change divided by the sd of the previous `window` weekly changes (ending t-1)."""
    sd = dy.shift(1).rolling(window, min_periods=window).std()
    return dy / sd


def forward_change(y: pd.Series, h: int) -> pd.Series:
    """Yield change from the end of week t to the end of week t+h."""
    return y.shift(-h) - y


def event_test(fwd: pd.Series, flag: pd.Series, lags: int) -> dict:
    """Regress forward change on an event dummy with Newey-West errors."""
    d = pd.concat({"f": fwd, "s": flag.astype(float)}, axis=1).dropna()
    f = sm.OLS(d["f"], sm.add_constant(d["s"])).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {"gap": float(f.params["s"]), "t": float(f.tvalues["s"]), "n_events": int(d["s"].sum()), "n": int(len(d)),
            "mean_after": float(d.loc[d.s == 1, "f"].mean()) if d["s"].sum() else float("nan"), "mean_other": float(d.loc[d.s == 0, "f"].mean())}


def rule_returns(bond: pd.Series, bill: pd.Series, flag: pd.Series, hold: int, cost_bp: float):
    """Hold the bond for weeks t+1..t+hold after a flag at t (extended by new flags), bills otherwise."""
    inn = pd.Series(False, index=bond.index); left = 0
    for i in range(len(bond)):
        inn.iloc[i] = left > 0
        left = max(left - 1, 0)
        if flag.iloc[i]:
            left = hold
    r = pd.Series(np.where(inn, bond.values, bill.reindex(bond.index).values), index=bond.index)
    return r - inn.astype(int).diff().abs().fillna(0) * cost_bp / 1e4, inn


def stats(r: pd.Series, bill: pd.Series) -> dict:
    ex = r - bill.reindex(r.index); w = (1 + r).cumprod()
    return {"cagr": float(w.iloc[-1] ** (52 / len(r)) - 1), "vol": float(r.std() * np.sqrt(52)),
            "sharpe": float(ex.mean() / ex.std() * np.sqrt(52)), "max_dd": float((w / w.cummax() - 1).min())}
