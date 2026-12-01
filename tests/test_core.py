import numpy as np
import pandas as pd
from tsr import core


def test_shock_z_uses_only_past_volatility():
    idx = pd.date_range("2000-01-07", periods=300, freq="W-FRI"); rng = np.random.default_rng(0)
    dy = pd.Series(rng.normal(0, 0.001, 300), index=idx); z1 = core.shock_z(dy, 156)
    dy2 = dy.copy(); dy2.iloc[250:] *= 50
    assert np.allclose(z1.iloc[156:250], core.shock_z(dy2, 156).iloc[156:250]) and np.isnan(z1.iloc[155])


def test_forward_change_looks_ahead_exactly_h_weeks():
    y = pd.Series([0.01, 0.02, 0.03, 0.05], index=pd.date_range("2020-01-03", periods=4, freq="W-FRI"))
    f = core.forward_change(y, 2)
    assert abs(f.iloc[0] - 0.02) < 1e-12 and np.isnan(f.iloc[3])


def test_bond_return_sign_and_carry():
    y = pd.Series([0.04, 0.04, 0.05], index=pd.date_range("2020-01-03", periods=3, freq="W-FRI"))
    r = core.bond_return(y, 10)
    assert abs(r.iloc[0] - 0.04 / 52) < 1e-12 and r.iloc[1] < -0.07


def test_event_test_detects_planted_reversal():
    idx = pd.date_range("2000-01-07", periods=800, freq="W-FRI"); rng = np.random.default_rng(1)
    flag = pd.Series(rng.random(800) < 0.05, index=idx); fwd = pd.Series(rng.normal(0, 0.001, 800), index=idx) - 0.003 * flag
    out = core.event_test(fwd, flag, 4)
    assert out["gap"] < 0 and out["t"] < -5


def test_rule_in_market_only_after_flag():
    idx = pd.date_range("2020-01-03", periods=7, freq="W-FRI")
    b = pd.Series(0.01, index=idx); bill = pd.Series(0.001, index=idx); fl = pd.Series(False, index=idx); fl.iloc[2] = True
    r, inn = core.rule_returns(b, bill, fl, 2, 0)
    assert list(inn.values) == [False, False, False, True, True, False, False]
