"""Run the pre-registered tests; write reports/metrics.json, weekly.csv, events.csv and figures."""
import json, yaml
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from tsr import core

cfg = yaml.safe_load(open("configs/default.yaml")); H = cfg["horizon_weeks"]; L = cfg["nw_lags"]
NAVY, GOLD, GREY = "#1f3a5f", "#b08d2a", "#9aa5b1"
ts = pd.read_parquet("data/tsy.parquet"); ts["d"] = pd.to_datetime(ts["d"]); ts = ts.set_index("d").sort_index()
y = core.weekly_last(ts["y10"]); y3 = core.weekly_last(ts["y3m"]).reindex(y.index).ffill()
W = pd.DataFrame({"y10": y, "y3m": y3})
W["dy"] = W["y10"].diff(); W["z"] = core.shock_z(W["dy"], cfg["vol_window_weeks"])
W["bond"] = core.bond_return(W["y10"], cfg["maturity"]); W["bill"] = W["y3m"].shift(1) / 52
W["fwd"] = core.forward_change(W["y10"], H)
W = W[(W.index >= cfg["start"]) & (W.index <= cfg["end"])]
W["sell"] = W["z"] > cfg["shock_z"]; W["rally"] = W["z"] < -cfg["shock_z"]
W.round(6).to_csv("reports/weekly.csv")
W[W.sell | W.rally][["y10", "dy", "z", "fwd"]].round(5).to_csv("reports/events.csv")

mid = pd.Timestamp(cfg["split"])
def block(D):
    return {"H1_selloff": core.event_test(D["fwd"], D["sell"], L), "H2_rally": core.event_test(D["fwd"], D["rally"], L)}
M = {"data": {"weeks": int(len(W)), "first": str(W.index[0].date()), "last": str(W.index[-1].date()), "weeks_with_signal_history": int(W["z"].notna().sum())},
     "full": block(W), "first_half": block(W[W.index <= mid]), "second_half": block(W[W.index > mid])}
bw = W.dropna(subset=["bond", "bill"])
rule, inn = core.rule_returns(bw["bond"], bw["bill"], bw["sell"], H, cfg["cost_bp_per_switch"])
M["rule"] = {}
for name, idx in [("full", bw.index), ("first_half", bw.index[bw.index <= mid]), ("second_half", bw.index[bw.index > mid])]:
    M["rule"][name] = {"hold_10y": core.stats(bw["bond"].loc[idx], bw["bill"]), "after_selloffs": core.stats(rule.loc[idx], bw["bill"]),
                       "bills": core.stats(bw["bill"].loc[idx], bw["bill"]), "share_weeks_in": float(inn.loc[idx].mean())}
M["verdict"] = {"H1": M["full"]["H1_selloff"]["t"] < -2 and M["full"]["H1_selloff"]["gap"] < 0,
                "H2": M["full"]["H2_rally"]["t"] > 2,
                "H3": all(M["rule"][h]["after_selloffs"]["sharpe"] > M["rule"][h]["hold_10y"]["sharpe"] for h in ("first_half", "second_half")),
                "H4": all(M[h]["H1_selloff"]["t"] < -2 for h in ("first_half", "second_half"))}
json.dump(M, open("reports/metrics.json", "w"), indent=1, default=float)

# Figure 1: average path of the 10-year yield around selloff and rally weeks
fig, ax = plt.subplots(figsize=(10, 5)); k = np.arange(-4, 9)
for col, lab, c in [("sell", "Selloff weeks (yield up > 2 sd)", NAVY), ("rally", "Rally weeks (yield down > 2 sd)", GOLD)]:
    idx = [W.index.get_loc(t) for t in W.index[W[col]]]
    paths = np.array([[W["y10"].iloc[i + j] - W["y10"].iloc[i] if 0 <= i + j < len(W) else np.nan for j in k] for i in idx]) * 100
    ax.plot(k, np.nanmean(paths, axis=0), color=c, lw=2, marker="o", label=f"{lab}, n = {len(idx)}")
ax.axhline(0, color="black", lw=0.8); ax.axvline(0, color=GREY, ls="--", lw=1)
ax.set_xlabel("Weeks from the shock week (0 = end of the shock week)"); ax.set_ylabel("10-year yield vs shock-week close, percentage points")
ax.set_title("What the 10-year yield did after its biggest weekly moves, 1993–2026"); ax.legend(frameon=False)
ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("reports/figures/event_paths.png", dpi=150)

# Figure 2: growth of $1
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot((1 + bw["bond"]).cumprod(), color=NAVY, lw=1.8, label="10-year Treasury, held all the time")
ax.plot((1 + rule).cumprod(), color=GOLD, lw=1.8, label="10-year for 4 weeks after each selloff, bills otherwise")
ax.plot((1 + bw["bill"]).cumprod(), color=GREY, lw=1.4, label="3-month bills")
ax.set_ylabel("Growth of $1"); ax.xaxis.set_major_locator(mdates.YearLocator(4)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_title("Buying duration after a Treasury selloff vs holding it, 1993–2026"); ax.legend(frameon=False)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("reports/figures/rule_growth.png", dpi=150)
print(json.dumps({k: M[k] for k in ["data", "verdict"]}, indent=1))
for h in ("full", "first_half", "second_half"): print(h, M[h])
print(json.dumps(M["rule"], indent=1))
