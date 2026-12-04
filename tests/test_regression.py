"""Regression: hasil Python tidak berubah dan tetap konsisten dengan hasil R."""
import pandas as pd, pytest
from garchlib import fit_model, INDEKS
from garchlib.config import HASIL_R, MODEL_GRID

EV = pd.read_csv(HASIL_R / "tabel_evaluasi_model.csv")
SEL = pd.read_csv(HASIL_R / "tabel_model_terpilih.csv").set_index("Indeks")["Terpilih_BIC_layak"]


def _bic(res):
    return res.bic


@pytest.mark.parametrize("indeks", INDEKS)
def test_model_terpilih_python_sama_dengan_R(returns, indeks):
    bic = {m: _bic(fit_model(returns[indeks].values, m)) for m in MODEL_GRID}
    assert min(bic, key=bic.get) == SEL[indeks]


@pytest.mark.parametrize("indeks", INDEKS)
def test_selisih_bic_python_vs_R_kecil(returns, indeks):
    for m in MODEL_GRID:
        r = EV[(EV.Indeks == indeks) & (EV.Model == m)].iloc[0]
        assert abs(_bic(fit_model(returns[indeks].values, m)) - r.BIC) < 8


def test_student_t_selalu_lebih_baik_dari_gaussian(returns):
    for k in INDEKS:
        for vm in ["GARCH", "GJR-GARCH"]:
            assert _bic(fit_model(returns[k].values, f"{vm}-Student-t")) < _bic(fit_model(returns[k].values, f"{vm}-Gaussian"))
