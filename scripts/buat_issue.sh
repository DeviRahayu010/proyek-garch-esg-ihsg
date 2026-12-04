#!/usr/bin/env bash
# Membuat issue per work package. Prasyarat: GitHub CLI (gh) sudah login dan dijalankan di folder repositori.
set -e
while IFS='|' read -r kode judul; do
  gh issue create --title "[$kode] $judul" --body "Work package $kode (lihat docs/KANBAN.md). Penanggung jawab diisi saat pengambilan tugas."
done <<'EOF'
1.1|Rumusan masalah, tujuan SMART, SOW
2.1|Pengambilan dan penggabungan data lima indeks
2.2|EDA: deskriptif, ADF, ARCH-LM, Ljung-Box, Jarque-Bera
3.1|Log return, outlier, split data
4.1|Baseline GARCH(1,1)-Gaussian
4.2|20 model, pemilihan orde, pemilihan BIC
5.1|Diagnostik residual, uji asimetri, kekokohan AR(1)
5.2|Out-of-sample, estimasi ulang bergulir, validation split
6.1|Basis data SQLite, API, dashboard
6.2|Unit test, SIT, regression test, CI
6.3|Laporan akhir sesuai templat
6.4|Deploy dashboard ke Streamlit Community Cloud
6.5|UAT dengan pengguna nyata
6.6|Poster dan presentasi final
EOF
