"""Lapisan penyimpanan SQLite: skema relasional untuk data dan hasil (padanan arsitektur data/CDM-LDM-PDM)."""
import sqlite3
from pathlib import Path
import pandas as pd
from .config import DB_PATH, HASIL_R, HASIL_PY
from .data import load_prices, log_returns

SKEMA = """
CREATE TABLE IF NOT EXISTS indeks (kode TEXT PRIMARY KEY, kelompok TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS harga (tanggal TEXT NOT NULL, kode TEXT NOT NULL REFERENCES indeks(kode), close REAL NOT NULL CHECK(close>0), PRIMARY KEY(tanggal,kode));
CREATE TABLE IF NOT EXISTS return_harian (tanggal TEXT NOT NULL, kode TEXT NOT NULL REFERENCES indeks(kode), r REAL NOT NULL, PRIMARY KEY(tanggal,kode));
CREATE TABLE IF NOT EXISTS evaluasi_model (indeks TEXT, model TEXT, loglik REAL, aic REAL, bic REAL, persistensi REAL, half_life REAL, nu REAL, gamma REAL, PRIMARY KEY(indeks,model));
CREATE TABLE IF NOT EXISTS parameter_model (indeks TEXT, model TEXT, parameter TEXT, estimasi REAL, std_error REAL, p_value REAL, PRIMARY KEY(indeks,model,parameter));
CREATE TABLE IF NOT EXISTS model_terpilih (indeks TEXT PRIMARY KEY, model TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS oos (indeks TEXT, model TEXT, mse REAL, qlike REAL, PRIMARY KEY(indeks,model));
CREATE TABLE IF NOT EXISTS drift_parameter (indeks TEXT, akhir TEXT, n INTEGER, alpha REAL, gamma REAL, beta REAL, nu REAL, persistensi REAL, PRIMARY KEY(indeks,akhir));
"""
KELOMPOK = {"SRI-KEHATI": "ESG", "ESGQKEHATI": "ESG", "ESGSKEHATI": "ESG", "IDXESGL": "ESG", "IHSG": "Pasar luas"}


def connect(path=DB_PATH):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys=ON")
    return con


def _csv(name, folder=HASIL_R):
    return pd.read_csv(Path(folder) / name)


def build(path=DB_PATH):
    """Bangun ulang basis data dari CSV data dan hasil."""
    path = Path(path)
    if path.exists():
        path.unlink()
    con = connect(path)
    con.executescript(SKEMA)
    con.executemany("INSERT INTO indeks VALUES (?,?)", KELOMPOK.items())
    pr = load_prices()
    h = pr.reset_index().melt(id_vars="Date", var_name="kode", value_name="close")
    h["tanggal"] = h["Date"].dt.strftime("%Y-%m-%d")
    con.executemany("INSERT INTO harga VALUES (?,?,?)", h[["tanggal", "kode", "close"]].itertuples(index=False, name=None))
    rt = log_returns(pr).reset_index().melt(id_vars="Date", var_name="kode", value_name="r")
    rt["tanggal"] = rt["Date"].dt.strftime("%Y-%m-%d")
    con.executemany("INSERT INTO return_harian VALUES (?,?,?)", rt[["tanggal", "kode", "r"]].itertuples(index=False, name=None))
    ev = _csv("tabel_evaluasi_model.csv").replace("NA", None)
    for c in ["nu", "gamma"]:
        ev[c] = pd.to_numeric(ev[c], errors="coerce")
    con.executemany("INSERT INTO evaluasi_model VALUES (?,?,?,?,?,?,?,?,?)",
                    [(r.Indeks, r.Model, r.LogLik, r.AIC, r.BIC, r.Persistensi, r.Half_life,
                      None if pd.isna(r.nu) else r.nu, None if pd.isna(r.gamma) else r.gamma) for r in ev.itertuples()])
    pa = _csv("tabel_parameter.csv")
    con.executemany("INSERT INTO parameter_model VALUES (?,?,?,?,?,?)",
                    [(r.Indeks, r.Model, r.Parameter, r.Estimasi, r.Std_Error, r.p_value) for r in pa.itertuples()])
    tb = _csv("tabel_model_terpilih.csv")
    con.executemany("INSERT INTO model_terpilih VALUES (?,?)", tb[["Indeks", "Terpilih_BIC_layak"]].itertuples(index=False, name=None))
    oo = _csv("tabel_evaluasi_oos.csv")
    con.executemany("INSERT INTO oos VALUES (?,?,?,?)", oo[["Indeks", "Model", "MSE", "QLIKE"]].itertuples(index=False, name=None))
    dr = Path(HASIL_PY) / "drift_parameter_bergulir.csv"
    if dr.exists():
        d = pd.read_csv(dr)
        con.executemany("INSERT INTO drift_parameter VALUES (?,?,?,?,?,?,?,?)",
                        [(r.Indeks, str(r.Akhir), int(r.N), r.alpha, None if pd.isna(r.gamma) else r.gamma, r.beta,
                          None if pd.isna(r.nu) else r.nu, r.Persistensi) for r in d.itertuples()])
    con.commit()
    return con


def query(sql, params=(), path=DB_PATH):
    con = connect(path)
    try:
        return pd.read_sql_query(sql, con, params=params)
    finally:
        con.close()
