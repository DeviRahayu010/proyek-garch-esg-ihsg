"""API layanan prediksi volatilitas. Jalankan: uvicorn api.main:app --reload"""
import sys
from functools import lru_cache
from pathlib import Path
from typing import List, Optional
import numpy as np
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from garchlib import INDEKS, MODEL_GRID, load_prices, log_returns, fit_model, forecast_variance, persistence, half_life, annual_vol
from garchlib.db import query

app = FastAPI(title="API Volatilitas Indeks ESG dan IHSG", version="1.0.0",
              description="Prediksi varians bersyarat harian dari model GARCH/GJR-GARCH. Bukan rekomendasi investasi.")
_RET = log_returns(load_prices())


class PredictRequest(BaseModel):
    indeks: str = Field(..., examples=["IHSG"])
    model: Optional[str] = Field(None, description="Kosong = model terpilih menurut BIC (hasil R)")
    horizon: int = Field(5, ge=1, le=30)


class BatchRequest(BaseModel):
    indeks: List[str] = Field(..., min_length=1)
    horizon: int = Field(5, ge=1, le=30)


def _terpilih(indeks):
    df = query("SELECT model FROM model_terpilih WHERE indeks=?", (indeks,))
    if df.empty:
        raise HTTPException(500, "Basis data belum dibangun: jalankan scripts/build_db.py")
    return df["model"].iloc[0]


@lru_cache(maxsize=64)
def _fit(indeks, model):
    return fit_model(_RET[indeks].values, model)


def _cek(indeks, model=None):
    if indeks not in INDEKS:
        raise HTTPException(404, f"Indeks tidak dikenal: {indeks}. Pilihan: {INDEKS}")
    if model is not None and model not in MODEL_GRID:
        raise HTTPException(422, f"Model tidak dikenal: {model}. Pilihan: {list(MODEL_GRID)}")


def _prediksi(indeks, model, horizon):
    res = _fit(indeks, model)
    if res is None:
        raise HTTPException(500, "Estimasi model gagal konvergen")
    h = forecast_variance(res, horizon)
    p = persistence(res)
    return {"indeks": indeks, "model": model, "horizon": horizon,
            "tanggal_data_terakhir": str(_RET.index[-1].date()),
            "varians_harian": [round(float(v), 6) for v in h],
            "volatilitas_harian_persen": [round(float(np.sqrt(v)), 4) for v in h],
            "volatilitas_tahunan_model_persen": round(annual_vol(res), 3),
            "persistensi": round(p, 4), "half_life_hari": round(half_life(p), 2),
            "parameter": {k: round(float(v), 5) for k, v in res.params.items()}}


@app.get("/health")
def health():
    return {"status": "ok", "indeks": INDEKS, "n_return": int(len(_RET))}


@app.post("/predict")
def predict(req: PredictRequest):
    _cek(req.indeks, req.model)
    return _prediksi(req.indeks, req.model or _terpilih(req.indeks), req.horizon)


@app.post("/predict/batch")
def predict_batch(req: BatchRequest):
    for k in req.indeks:
        _cek(k)
    return {"hasil": [_prediksi(k, _terpilih(k), req.horizon) for k in req.indeks]}


@app.get("/model/info")
def model_info(indeks: Optional[str] = Query(None)):
    if indeks is not None:
        _cek(indeks)
    sql = ("SELECT e.indeks, e.model, e.loglik, e.aic, e.bic, e.persistensi, e.half_life, e.nu, e.gamma, "
           "(m.model = e.model) AS terpilih FROM evaluasi_model e JOIN model_terpilih m ON m.indeks=e.indeks")
    df = query(sql + (" WHERE e.indeks=?" if indeks else ""), (indeks,) if indeks else ())
    df = df.astype(object).where(df.notna(), None)
    return {"sumber": "hasil/tabel_evaluasi_model.csv", "model": df.to_dict(orient="records")}
