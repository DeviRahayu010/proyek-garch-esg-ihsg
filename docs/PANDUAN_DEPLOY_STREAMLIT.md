# Deploy Dashboard ke Streamlit Community Cloud (gratis)

Prasyarat: repositori sudah di GitHub (lihat PANDUAN_GITHUB.md) dan berstatus Public.

1. Buka share.streamlit.io, masuk dengan akun GitHub.
2. Klik **Create app** > **Deploy a public app from GitHub**.
3. Isi: Repository `<akun>/proyek-garch-esg-ihsg`, Branch `main`, Main file path `app/dashboard.py`.
4. Di **Advanced settings** pilih Python 3.12, lalu **Deploy**. Instalasi pertama beberapa menit.
5. Salin tautan aplikasi (`https://....streamlit.app`), taruh di README dan di laporan (Appendix D).
6. Uji tiap tab (Ringkasan, Data, Model, Volatilitas, Pemantauan, Etika dan keterbatasan) dan ambil tangkapan layar.

Menjalankan lokal: `pip install -r requirements.txt` lalu `streamlit run app/dashboard.py`.
API (opsional, lokal): `uvicorn api.main:app --reload`, dokumentasi interaktif di http://127.0.0.1:8000/docs.
