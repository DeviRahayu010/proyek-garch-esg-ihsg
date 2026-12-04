"""Dashboard volatilitas indeks ESG dan IHSG. Jalankan: streamlit run app/dashboard.py"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import plotly.express as px, plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from garchlib import INDEKS, MODEL_GRID, load_prices, log_returns, fit_model, forecast_variance, persistence, half_life, annual_vol
from garchlib.data import quality_report
from garchlib.config import HASIL_R, HASIL_PY

st.set_page_config(page_title="Volatilitas Indeks ESG dan IHSG", layout="wide")
WARNA = {"SRI-KEHATI": "#1f77b4", "ESGQKEHATI": "#2ca02c", "ESGSKEHATI": "#9467bd", "IDXESGL": "#d62728", "IHSG": "#444444"}


@st.cache_data
def muat():
    pr = load_prices(); rt = log_returns(pr)
    ev = pd.read_csv(HASIL_R / "tabel_evaluasi_model.csv")
    sel = pd.read_csv(HASIL_R / "tabel_model_terpilih.csv").set_index("Indeks")["Terpilih_BIC_layak"].to_dict()
    par = pd.read_csv(HASIL_R / "tabel_parameter.csv")
    lr = pd.read_csv(HASIL_R / "tabel_uji_LR_gamma.csv")
    oos = pd.read_csv(HASIL_R / "tabel_evaluasi_oos.csv")
    vol = pd.read_csv(HASIL_R / "tabel_volatilitas_antarindeks.csv")
    def opsi(n):
        p = HASIL_PY / n
        return pd.read_csv(p) if p.exists() else pd.DataFrame()
    return pr, rt, ev, sel, par, lr, oos, vol, pd.read_csv(HASIL_R / "nb_drift_parameter.csv"), pd.read_csv(HASIL_R / "nb_monitoring.csv"), oos


@st.cache_resource
def fit(k, m):
    return fit_model(load_prices().pipe(log_returns)[k].values, m)


pr, rt, ev, sel, par, lr, oos, vol, drift, mon, oosb = muat()
st.title("Volatilitas Indeks ESG dan IHSG")
st.caption("Kelompok 5 · Proyek Sains Data · data harian 20 Des 2021 – 29 Mei 2026 · hasil bersifat historis, bukan rekomendasi investasi")

with st.sidebar:
    k = st.selectbox("Indeks", INDEKS, index=INDEKS.index("IHSG"))
    m = st.selectbox("Model", list(MODEL_GRID), index=list(MODEL_GRID).index(sel[k]),
                     help="Bawaan: model terpilih menurut BIC dari analisis R")
    hz = st.slider("Horizon peramalan (hari)", 1, 30, 10)
    st.markdown(f"Model terpilih untuk **{k}**: `{sel[k]}`")

res = fit(k, m)
pers = persistence(res)
t1, t2, t3, t4, t5, t6 = st.tabs(["Ringkasan", "Data", "Model", "Volatilitas", "Pemantauan", "Etika dan keterbatasan"])

with t1:
    v = vol.set_index("Indeks")
    c = st.columns(4)
    c[0].metric("Volatilitas tahunan", f"{v.loc[k, 'Vol_tahunan_persen']:.2f}%")
    c[1].metric("Persistensi (model terpilih)", f"{ev[(ev.Indeks == k) & (ev.Model == sel[k])].Persistensi.iloc[0]:.3f}")
    c[2].metric("Half-life", f"{ev[(ev.Indeks == k) & (ev.Model == sel[k])].Half_life.iloc[0]:.1f} hari")
    c[3].metric("Puncak volatilitas harian", f"{v.loc[k, 'Vol_harian_maks']:.2f}%", help=f"Terjadi pada {v.loc[k, 'Tanggal_maks']}")
    c[3].caption(f"pada {v.loc[k, 'Tanggal_maks']}")
    hl = ev[(ev.Indeks == k) & (ev.Model == sel[k])].Half_life.iloc[0]
    st.markdown(f"**Cara membaca:** setelah lonjakan volatilitas, {k} kembali setengah jalan ke tingkat normalnya dalam sekitar "
                f"**{hl:.0f} hari perdagangan**. Semakin besar angka tahunan, semakin besar naik-turun nilai indeks.")
    d = vol.sort_values("Vol_tahunan_persen")
    fig = px.bar(d, x="Vol_tahunan_persen", y="Indeks", orientation="h", text=d.Vol_tahunan_persen.round(2),
                 labels={"Vol_tahunan_persen": "Volatilitas tahunan (%)"})
    fig.update_traces(marker_color=[WARNA[i] for i in d.Indeks]); fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, width='stretch')
    st.info("Pada periode ini indeks ESG tidak lebih tenang daripada IHSG: IDXESGL paling volatil, IHSG paling rendah.")

with t2:
    a, b = st.columns(2)
    norm = pr / pr.iloc[0] * 100
    f1 = px.line(norm, labels={"value": "Indeks (20 Des 2021 = 100)", "Date": "", "variable": ""}); f1.update_layout(height=340, margin=dict(t=10))
    a.plotly_chart(f1, width='stretch')
    f2 = px.line(rt[k], labels={"value": "Return harian (%)", "Date": ""}); f2.update_layout(height=340, margin=dict(t=10), showlegend=False)
    b.plotly_chart(f2, width='stretch')
    a, b = st.columns(2)
    cr = rt.corr().round(3)
    a.plotly_chart(px.imshow(cr, text_auto=True, color_continuous_scale="Blues", zmin=0.7, zmax=1).update_layout(height=380, margin=dict(t=10)), width='stretch')
    q = quality_report(pr); q["Lolos"] = q["Lolos"].map({True: "Ya", False: "Tidak"})
    b.markdown("**Kualitas data (enam dimensi)**"); b.dataframe(q, hide_index=True, width='stretch')

with t3:
    e = ev[ev.Indeks == k][["Model", "LogLik", "AIC", "BIC", "Persistensi", "nu", "gamma"]].copy()
    st.markdown("**Perbandingan empat model** (BIC terkecil = terbaik)")
    st.dataframe(e.style.highlight_min(subset=["BIC"], color="#d9ead3").format({c: "{:.3f}" for c in ["LogLik", "AIC", "BIC", "Persistensi"]}, na_rep="–"), hide_index=True, width='stretch')
    base = e.set_index("Model").loc["GARCH-Gaussian", "BIC"]
    st.plotly_chart(px.bar(e.assign(dBIC=e.BIC - base), x="Model", y="dBIC", labels={"dBIC": "Selisih BIC terhadap baseline"}).update_layout(height=300, margin=dict(t=10)), width='stretch')
    p = par[(par.Indeks == k) & (par.Model == m)][["Parameter", "Estimasi", "Std_Error", "p_value"]]
    st.markdown(f"**Parameter {m}** (galat baku robust)"); st.dataframe(p.round(4), hide_index=True, width='stretch')
    l = lr[(lr.Indeks == k)][["Distribusi", "gamma", "p_Wald", "LR", "p_LR", "Keputusan_LR"]]
    st.markdown("**Uji asimetri (γ = 0)**"); st.dataframe(l.round(4), hide_index=True, width='stretch')

with t4:
    cv = pd.Series(res.conditional_volatility, index=rt.index[: len(res.conditional_volatility)])
    st.plotly_chart(px.line(cv, labels={"value": "Volatilitas bersyarat harian (%)", "index": ""}).update_layout(height=320, showlegend=False, margin=dict(t=10)), width='stretch')
    a, b = st.columns(2)
    P = res.params; mean_h = float(np.mean(res.conditional_volatility ** 2))
    g = P.get("gamma[1]", 0.0); eps = np.linspace(-5, 5, 201)
    nic = P["omega"] + P["alpha[1]"] * eps ** 2 + g * (eps < 0) * eps ** 2 + P["beta[1]"] * mean_h
    a.plotly_chart(px.line(x=eps, y=nic, labels={"x": "Kejutan return kemarin (%)", "y": "Varians hari ini"}, title="Kurva dampak berita").update_layout(height=340), width='stretch')
    h = forecast_variance(res, hz)
    b.plotly_chart(px.line(x=np.arange(1, hz + 1), y=np.sqrt(h), markers=True, labels={"x": "Hari ke depan", "y": "Volatilitas harian (%)"}, title=f"Peramalan {hz} hari").update_layout(height=340), width='stretch')
    st.caption(f"Volatilitas tahunan dari model terpilih (rata-rata dalam sampel): {annual_vol(res):.2f}%. Kurva yang lebih curam di sisi negatif berarti kabar buruk menaikkan volatilitas lebih besar.")

with t5:
    st.markdown("**Kestabilan parameter** (estimasi ulang setiap 21 hari dengan jendela yang bertambah, sama dengan Subbab 3.5.4 notebook)")
    dd = drift[drift.Indeks == k].copy(); dd["Akhir"] = pd.to_datetime(dd["Akhir jendela"])
    kol = [c for c in ["alpha[1]", "gamma[1]", "beta[1]"] if c in dd.columns and dd[c].notna().any()]
    long = dd.melt(id_vars=["Akhir"], value_vars=kol)
    st.plotly_chart(px.line(long, x="Akhir", y="value", color="variable", markers=True, labels={"value": "Nilai", "Akhir": "Akhir jendela estimasi", "variable": ""}).update_layout(height=340, margin=dict(t=10)), width='stretch')
    a, b = st.columns(2)
    a.markdown("**Kinerja ramalan data uji (parameter tetap dari data latih)**")
    a.dataframe(oosb[oosb.Indeks == k][["Model", "MSE", "QLIKE"]].round(4), hide_index=True, width='stretch')
    b.markdown("**Pemeriksaan model terpilih pada data uji (estimasi ulang bergulir)**")
    mm = mon[mon.Indeks == k][["Model", "Rata-rata z^2", "Pelanggaran VaR 5%", "N", "Proporsi", "Kupiec p", "Status"]]
    b.dataframe(mm.round(4), hide_index=True, width='stretch')
    st.caption("Rata-rata z² mendekati 1 dan proporsi pelanggaran VaR 5% mendekati 0,05 menandakan varians diprakirakan baik; nilai lebih tinggi berarti risiko diremehkan. Status Tinjau ulang muncul bila uji Kupiec menolak (p < 0,05).")

with t6:
    st.markdown("""
**Data dan privasi.** Hanya harga penutupan indeks publik; tidak ada data pribadi, sehingga UU PDP tidak relevan secara langsung.
**Bias dan keadilan.** Model univariat pada indeks tidak memperlakukan kelompok orang; bias yang relevan adalah bias sampel (satu periode dengan satu episode ekstrem).
**Reproducibility.** Seluruh angka berasal dari analisis_garch.Rmd dan tabel CSV; versi paket dicatat; uji otomatis menjaga hasil tetap konsisten.
**Keterbatasan.** Hasil historis, bukan prediksi harga atau saran beli/jual. Lonjakan April 2025 berada pada data latih. Bukti asimetri pada IDXESGL lemah.
""")
