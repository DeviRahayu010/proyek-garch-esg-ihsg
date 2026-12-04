import numpy as np, pytest
from garchlib import fit_model, forecast_variance, persistence, half_life
from garchlib.models import kupiec_pof, qlike, mse


def test_fit_gjr_t_memenuhi_syarat(returns):
    r = fit_model(returns["IHSG"].values, "GJR-GARCH-Student-t")
    p = r.params
    assert p["omega"] > 0 and p["alpha[1]"] >= 0 and p["beta[1]"] >= 0 and p["alpha[1]"] + p["gamma[1]"] / 2 >= 0
    assert 2 < p["nu"] < 30 and persistence(r) < 1


def test_model_tidak_dikenal(returns):
    with pytest.raises(ValueError):
        fit_model(returns["IHSG"].values, "EGARCH")


def test_forecast_positif_dan_menuju_rata2(returns):
    r = fit_model(returns["IHSG"].values, "GARCH-Student-t")
    h = forecast_variance(r, 60)
    assert (h > 0).all() and len(h) == 60
    uncond = r.params["omega"] / (1 - persistence(r))
    assert abs(h[-1] - uncond) < abs(h[0] - uncond) + 1e-9


def test_half_life_rumus():
    assert np.isclose(half_life(0.94), np.log(0.5) / np.log(0.94))
    assert half_life(1.0) == float("inf")


def test_qlike_mse_nol_saat_sempurna():
    x = np.array([1.0, 2.0, 3.0])
    assert mse(x, x) == 0 and np.isclose(qlike(x, x), np.mean(np.log(x)) + 1)


def test_kupiec_proporsi_nominal_tidak_ditolak():
    lr, p = kupiec_pof(10, 200, 0.05)
    assert lr < 1e-9 and p > 0.99
