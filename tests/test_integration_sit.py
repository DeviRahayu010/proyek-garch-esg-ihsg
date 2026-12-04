"""SIT: memverifikasi modul CSV -> SQLite -> model -> API bertukar data dengan benar."""
import numpy as np, pandas as pd
from fastapi.testclient import TestClient
from api.main import app
from garchlib import INDEKS
from garchlib.db import query

client = TestClient(app)


def test_db_konsisten_dengan_csv(returns):
    n = query("SELECT COUNT(*) n FROM return_harian")["n"][0]
    assert n == returns.size
    r = query("SELECT r FROM return_harian WHERE kode='IHSG' ORDER BY tanggal")["r"].values
    assert np.allclose(r, returns["IHSG"].values)


def test_health():
    j = client.get("/health").json()
    assert j["status"] == "ok" and j["n_return"] == 1058


def test_predict_model_terpilih_default():
    j = client.post("/predict", json={"indeks": "IDXESGL", "horizon": 3}).json()
    assert j["model"] == "GARCH-Student-t" and len(j["varians_harian"]) == 3 and j["persistensi"] < 1


def test_predict_model_eksplisit():
    j = client.post("/predict", json={"indeks": "IHSG", "model": "GJR-GARCH-Student-t", "horizon": 5}).json()
    assert j["model"] == "GJR-GARCH-Student-t" and min(j["varians_harian"]) > 0


def test_batch_semua_indeks():
    j = client.post("/predict/batch", json={"indeks": INDEKS, "horizon": 2}).json()
    assert [h["indeks"] for h in j["hasil"]] == INDEKS


def test_model_info_sesuai_hasil_R():
    j = client.get("/model/info", params={"indeks": "SRI-KEHATI"}).json()["model"]
    assert len(j) == 4 and sum(m["terpilih"] for m in j) == 1
    best = min(j, key=lambda m: m["bic"])
    assert best["model"] == "GJR-GARCH-Student-t"


def test_error_handling():
    assert client.post("/predict", json={"indeks": "XXX"}).status_code == 404
    assert client.post("/predict", json={"indeks": "IHSG", "model": "EGARCH"}).status_code == 422
    assert client.post("/predict", json={"indeks": "IHSG", "horizon": 0}).status_code == 422
