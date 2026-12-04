# Log bug dan isu
Severity (teknis, oleh QA): Critical / Major / Moderate / Low. Priority (urgensi, oleh PM): Critical / High / Medium / Low.

| ID | Temuan | Severity | Priority | Status | Resolusi |
|---|---|---|---|---|---|
| BUG-001 | Berkas IHSG memakai koma sebagai pemisah desimal sehingga terbaca sebagai teks | Major | High | Closed | Konversi ke numerik pada tahap impor; divalidasi `load_prices()` |
| BUG-002 | Heatmap korelasi bawaan R tanpa legenda dan angka, label terpotong | Low | Medium | Closed | Heatmap kustom dengan angka dan skala |
| BUG-003 | BIC Python berbeda 1,1–5,8 poin dari R | Moderate | Medium | Closed (diterima) | Beda algoritma optimisasi; model terpilih sama; R jadi acuan, dijaga `test_regression.py` |
| BUG-004 | Kode Rmd berakhir baris CRLF sehingga potongan kode tidak terbaca otomatis | Low | Low | Closed | Normalisasi baris baru |
| ISU-005 | Keunggulan out-of-sample tidak konsisten pada IDXESGL dan IHSG | Moderate | Medium | Open (dilaporkan) | Dicatat sebagai keterbatasan pada laporan |
| ISU-006 | Pelanggaran VaR 5% pada data uji 7,1–8,0% (di atas nominal 5%) | Moderate | Medium | Open (dilaporkan) | Pemantauan; estimasi ulang berkala disarankan |
