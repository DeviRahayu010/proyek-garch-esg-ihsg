# Volatilitas Indeks ESG dan IHSG (Kelompok 5, SD25-41002 Projek Sains Data)
GARCH dan GJR-GARCH dengan inovasi Gaussian dan Student-t pada SRI-KEHATI, ESGQKEHATI, ESGSKEHATI, IDXESGL, dan IHSG (20 Des 2021 – 29 Mei 2026).

## Struktur
- `notebook/Notebook_GARCH_ESG_IHSG_Template.ipynb`: analisis utama (Python, arch); tabel hasil di `hasil/`
- `validasi_R/`: analisis R (rugarch) hanya sebagai pengecekan silang
- `src/garchlib/`: pustaka Python (data, model, SQLite)
- `scripts/`: `build_db.py` (basis data), `run_drift.py` (estimasi ulang bergulir dan pemantauan)
- `api/main.py`: API FastAPI; `app/dashboard.py`: dashboard Streamlit
- `tests/`: unit, integrasi (SIT), dan regression test; `docs/`: arsitektur, kanban, bug log, etika

## Panduan
`docs/PANDUAN_GITHUB.md` (repositori, branch, kanban), `docs/PANDUAN_DEPLOY_STREAMLIT.md` (hosting dashboard), `docs/PANDUAN_UAT.md` (uji pengguna).

## Menjalankan
```
pip install -r requirements.txt
python scripts/build_db.py
python scripts/run_drift.py        # opsional, membuat hasil_python/
python -m pytest
streamlit run app/dashboard.py
uvicorn api.main:app --reload       # dokumentasi di /docs
```
Hasil bersifat historis dan bukan rekomendasi investasi.

## Dashboard
https://garch-esg-ihsg-kelompok5.streamlit.app

