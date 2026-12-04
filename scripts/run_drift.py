"""Uji kestabilan parameter, estimasi ulang bergulir, validation split, dan monitoring (Python/arch).
Keluaran: hasil_python/*.csv. Hasil notebook menjadi acuan utama; skrip ini menambah pemeriksaan drift."""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from garchlib import *
from garchlib.config import HASIL_R, HASIL_PY, MODEL_GRID
from garchlib.models import one_step_variance_fixed, qlike, mse, lower_quantile, kupiec_pof

warnings.filterwarnings("ignore")
HASIL_PY.mkdir(exist_ok=True)
STEP, MINWIN = 21, 400

ret = log_returns(load_prices())
sel = pd.read_csv(HASIL_R / "tabel_model_terpilih.csv").set_index("Indeks")["Terpilih_BIC_layak"].to_dict()
train_all, test = split_train_test(ret)
n_tr = len(train_all)

# ---- 1. estimasi ulang berkembang: kestabilan parameter model terpilih
rows = []
for k in INDEKS:
    x = ret[k]
    for end in range(MINWIN, len(x) + 1, STEP):
        r = fit_model(x.iloc[:end].values, sel[k])
        if r is None: continue
        p = r.params
        rows.append(dict(Indeks=k, Model=sel[k], Akhir=x.index[end - 1].date(), N=end, mu=p["mu"], omega=p["omega"],
                         alpha=p["alpha[1]"], gamma=p.get("gamma[1]", np.nan), beta=p["beta[1]"],
                         nu=p.get("nu", np.nan), Persistensi=persistence(r)))
drift = pd.DataFrame(rows); drift.to_csv(HASIL_PY / "drift_parameter_bergulir.csv", index=False)

ring = []
for k, g in drift.groupby("Indeks"):
    full = fit_model(ret[k].values, sel[k]); pf = full.params
    for nm, col in [("alpha","alpha[1]"),("gamma","gamma[1]"),("beta","beta[1]"),("nu","nu"),("Persistensi",None)]:
        v = g[nm] if nm in g else None
        if v is None or v.isna().all(): continue
        fv = persistence(full) if nm == "Persistensi" else pf[col]
        ring.append(dict(Indeks=k, Parameter=nm, Min=v.min(), Maks=v.max(), Rata2=v.mean(), SimpBaku=v.std(), Sampel_penuh=fv,
                         Jumlah_estimasi=len(v)))
pd.DataFrame(ring).to_csv(HASIL_PY / "drift_ringkasan.csv", index=False)

# ---- 2. OOS: parameter tetap dari data latih vs estimasi ulang bergulir (setiap 21 hari)
oos = []; mon = []
for k in INDEKS:
    x = ret[k].values; proxy_all = None
    mu_tr = x[:n_tr].mean()
    for m in MODEL_GRID:
        rfix = fit_model(x[:n_tr], m)
        if rfix is None: continue
        h_fix = one_step_variance_fixed(rfix, x, n_tr)
        # estimasi ulang bergulir
        h_roll = np.empty(len(x) - n_tr)
        for s in range(0, len(h_roll), STEP):
            n_fit = n_tr + s
            r = fit_model(x[:n_fit], m) or rfix
            hh = one_step_variance_fixed(r, x[:min(n_fit + STEP, len(x))], n_fit)
            h_roll[s:s + len(hh)] = hh
        proxy = (x[n_tr:] - mu_tr) ** 2
        for nama, h, r in [("Parameter tetap", h_fix, rfix), ("Estimasi ulang bergulir", h_roll, rfix)]:
            oos.append(dict(Indeks=k, Model=m, Skema=nama, MSE=mse(proxy, h), QLIKE=qlike(proxy, h)))
        if m == sel[k]:
            for nama, h in [("Parameter tetap", h_fix), ("Estimasi ulang bergulir", h_roll)]:
                z = (x[n_tr:] - rfix.params["mu"]) / np.sqrt(h)
                q = lower_quantile(rfix, h, 0.05); exc = int((x[n_tr:] < q).sum()); n = len(h)
                lr, p = kupiec_pof(exc, n, 0.05)
                lb = acorr_ljungbox(z ** 2, lags=[10], return_df=True)["lb_pvalue"].iloc[0]
                mon.append(dict(Indeks=k, Model=m, Skema=nama, Rata2_z2=float(np.mean(z ** 2)), Pelanggaran_5persen=exc, N=n,
                                Proporsi=exc / n, Kupiec_LR=lr, Kupiec_p=p, LB_z2_Q10_p=float(lb)))
pd.DataFrame(oos).to_csv(HASIL_PY / "oos_bergulir.csv", index=False)
pd.DataFrame(mon).to_csv(HASIL_PY / "monitoring_model_terpilih.csv", index=False)

# ---- 3. train / validation / test: pilih model pada validation, lalu uji
tr, va, te = split_train_val_test(ret)
vrows = []
for k in INDEKS:
    for m in MODEL_GRID:
        r = fit_model(tr[k].values, m)
        if r is None: continue
        xa = np.concatenate([tr[k].values, va[k].values]); n0 = len(tr)
        h = one_step_variance_fixed(r, xa, n0); proxy = (va[k].values - tr[k].values.mean()) ** 2
        vrows.append(dict(Indeks=k, Model=m, N_latih=len(tr), N_validasi=len(va), N_uji=len(te), MSE_val=mse(proxy, h), QLIKE_val=qlike(proxy, h)))
val = pd.DataFrame(vrows)
val["Terbaik_QLIKE_val"] = val.groupby("Indeks")["QLIKE_val"].transform(lambda s: s == s.min())
val["Terbaik_MSE_val"] = val.groupby("Indeks")["MSE_val"].transform(lambda s: s == s.min())
val.to_csv(HASIL_PY / "validasi_split.csv", index=False)
print(drift.shape, len(oos), len(mon), val.shape)
