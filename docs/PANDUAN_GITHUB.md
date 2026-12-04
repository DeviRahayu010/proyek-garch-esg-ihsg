# Panduan GitHub Kelompok 5

Tujuan: repositori yang menunjukkan kerja ketiga anggota (commit, issue, pull request, board kanban).
Lakukan langkah ini bersama-sama. Setiap anggota memakai akun GitHub sendiri.

## 1. Buat repositori (satu orang, misalnya Rahma)
1. github.com > New repository > nama: `proyek-garch-esg-ihsg`, Public, jangan centang "Add README".
2. Di Settings > Collaborators, undang Devi dan Nayla.

## 2. Unggah isi paket ini
```
cd proyek_garch_esg
git init
git add .
git commit -m "Menambahkan notebook, hasil, dan paket proyek awal"
git branch -M main
git remote add origin https://github.com/<akun>/proyek-garch-esg-ihsg.git
git push -u origin main
```

## 3. Bagi kerja lewat branch dan pull request
Tiap anggota membuat branch sendiri, commit sendiri, lalu buka Pull Request yang di-review anggota lain:
```
git checkout -b fitur/<nama-pekerjaan>
git add <berkas> && git commit -m "Pesan commit yang jelas"
git push -u origin fitur/<nama-pekerjaan>
```
Contoh pembagian setara: Rahma (laporan Bab 1-2 dan README), Devi (notebook dan hasil), Nayla (dashboard dan uji), lalu saling mereview.
Jangan membuat commit atas nama orang lain; riwayat commit adalah bukti pengerjaan.

## 4. Issue dan board kanban
1. Tab Projects > New project > template Board (kolom Backlog, In Progress, Review, Done).
2. Buat satu issue per work package di `docs/KANBAN.md` dan tautkan ke board (script `scripts/buat_issue.sh` bila memakai GitHub CLI `gh`).
3. Pindahkan kartu sesuai kondisi sebenarnya dan tutup issue lewat pull request ("Closes #n").

## 5. CI
Berkas `.github/workflows/ci.yml` otomatis menjalankan pytest tiap push. Cek tab Actions; tanda hijau berarti uji lulus.
Tangkap layar tab Actions, Projects, dan daftar commit untuk bukti laporan.
