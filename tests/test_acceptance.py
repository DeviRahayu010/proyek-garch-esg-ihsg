"""Pengujian penerimaan otomatis terhadap kriteria SOW (bukan UAT dengan pengguna nyata)."""
import pandas as pd
from garchlib import INDEKS
from garchlib.config import HASIL_R

EV = pd.read_csv(HASIL_R / "tabel_evaluasi_model.csv")
DG = pd.read_csv(HASIL_R / "tabel_diagnostik.csv")
SEL = pd.read_csv(HASIL_R / "tabel_model_terpilih.csv")


def test_A1_dua_puluh_model_konvergen_valid_stasioner():
    assert len(EV) == 20 and EV[["Konvergen", "Valid", "Stasioner"]].all().all()


def test_A2_model_terpilih_lolos_diagnostik():
    for _, r in SEL.iterrows():
        d = DG[(DG.Indeks == r.Indeks) & (DG.Model == r.Terpilih_BIC_layak)].iloc[0]
        assert min(d.LB_z_Q10_p, d.LB_z_Q20_p, d.LB_z2_Q10_p, d.LB_z2_Q20_p, d.ARCH_LM_p) > 0.05


def test_A3_satu_model_per_indeks():
    assert sorted(SEL.Indeks) == sorted(INDEKS)


def test_A4_student_t_menurunkan_bic():
    for k in INDEKS:
        for vm in ["GARCH", "GJR-GARCH"]:
            g = EV[(EV.Indeks == k) & (EV.Model == f"{vm}-Gaussian")].BIC.iloc[0]
            t = EV[(EV.Indeks == k) & (EV.Model == f"{vm}-Student-t")].BIC.iloc[0]
            assert t < g
