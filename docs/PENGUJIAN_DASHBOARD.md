# Dokumentasi Pengujian Dashboard dan Sistem

## 1. Tujuan Pengujian

Pengujian dilakukan untuk memastikan bahwa dashboard analisis volatilitas indeks ESG dan IHSG dapat dijalankan dengan baik, menampilkan hasil analisis, serta mendukung proses pemantauan model GARCH dan GJR-GARCH.

Pengujian mencakup pemeriksaan tampilan dashboard secara manual dan pengujian otomatis menggunakan Pytest.

## 2. Lingkungan Pengujian

Pengujian dilakukan menggunakan lingkungan perangkat lunak berikut:

| Komponen | Versi/Keterangan |
|---|---|
| Sistem Operasi | Windows |
| Python | 3.12.4 |
| Pip | 26.3 |
| Pytest | 9.2.0 |
| Framework Dashboard | Streamlit |
| Lingkungan Python | Virtual Environment (.venv) |

Dashboard dijalankan menggunakan perintah:

```bash
python -m streamlit run app/dashboard.py
```

## 3. Pengujian Fungsional Dashboard

Pengujian fungsional dilakukan dengan menjalankan dashboard melalui browser dan memeriksa setiap tab yang tersedia.

Hasil pemeriksaan menunjukkan bahwa seluruh enam tab dashboard berhasil ditampilkan.

| No. | Komponen | Hasil Pengujian |
|---|---|---|
| 1 | Ringkasan | Dashboard berhasil menampilkan ringkasan analisis dan visualisasi volatilitas indeks. |
| 2 | Data | Grafik pergerakan indeks, return harian, heatmap korelasi, dan tabel kualitas data berhasil ditampilkan. |
| 3 | Model | Tabel perbandingan model, estimasi parameter, dan hasil uji asimetri berhasil ditampilkan. |
| 4 | Volatilitas | Grafik volatilitas bersyarat, kurva dampak berita, dan peramalan volatilitas berhasil ditampilkan. |
| 5 | Pemantauan | Grafik kestabilan parameter, evaluasi ramalan out-of-sample, dan hasil pemeriksaan VaR berhasil ditampilkan. |
| 6 | Etika dan Keterbatasan | Informasi mengenai privasi data, bias, reproduktibilitas, dan keterbatasan penelitian berhasil ditampilkan. |

Berdasarkan pemeriksaan visual, seluruh tab dapat dibuka tanpa ditemukan pesan error pada antarmuka dashboard.

## 4. Pengujian Otomatis Menggunakan Pytest

Pengujian otomatis dilakukan menggunakan perintah:

```bash
python -m pytest -v
```

Pengujian mencakup lima kelompok pengujian, yaitu:

| No. | File Pengujian | Jumlah Pengujian |
|---|---|---:|
| 1 | test_acceptance.py | 4 |
| 2 | test_integration_sit.py | 7 |
| 3 | test_regression.py | 11 |
| 4 | test_unit_data.py | 6 |
| 5 | test_unit_models.py | 6 |
| | **Total** | **34** |

### 4.1 Hasil Pengujian

Berdasarkan hasil eksekusi Pytest, diperoleh:

- Total pengujian: 34.
- Pengujian berhasil (passed): 34.
- Pengujian gagal (failed): 0.
- Waktu eksekusi: 12,41 detik.

Dengan demikian, seluruh pengujian otomatis yang tersedia berhasil dijalankan tanpa kegagalan.

### 4.2 Peringatan Pengujian

Selama pengujian ditemukan satu peringatan berupa `StarletteDeprecationWarning` terkait penggunaan `httpx` bersama `starlette.testclient`.

Peringatan tersebut tidak menyebabkan kegagalan pengujian, tetapi dapat menjadi bahan evaluasi untuk penyesuaian dependensi pada pengembangan selanjutnya.

## 5. Kesimpulan Pengujian

Berdasarkan pengujian fungsional dashboard dan pengujian otomatis menggunakan Pytest, dapat disimpulkan bahwa dashboard analisis volatilitas indeks ESG dan IHSG berhasil dijalankan.

Seluruh enam tab dashboard berhasil ditampilkan berdasarkan pemeriksaan visual, sedangkan pengujian otomatis menunjukkan 34 pengujian berhasil dan tidak ditemukan pengujian yang gagal.

Hasil ini menunjukkan bahwa komponen aplikasi yang tercakup dalam pengujian telah memenuhi pemeriksaan awal. Validasi lebih lanjut terhadap ketepatan hasil estimasi model dan interpretasi statistik tetap diperlukan sebagai bagian dari evaluasi penelitian.