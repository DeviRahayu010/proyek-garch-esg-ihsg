# Arsitektur data dan sistem
CSV harga (data/) → validasi dan log return (garchlib.data) → estimasi Python (notebook, paket arch) → hasil_R/*.csv → SQLite (garchlib.db) → API (api/main.py) dan dashboard (app/dashboard.py).
Estimasi ulang bergulir dan pemantauan: scripts/run_drift.py (Python/arch) → hasil_python/*.csv.

Model data logis (SQLite): indeks(kode) 1—N harga(tanggal,kode,close); indeks 1—N return_harian; indeks 1—N evaluasi_model; evaluasi_model 1—N parameter_model; indeks 1—1 model_terpilih; indeks 1—N oos; indeks 1—N drift_parameter.
Sumber kebenaran angka: hasil/ (keluaran notebook); R hanya pengecekan silang. Python dipakai untuk layanan, dashboard, dan pemeriksaan drift.
