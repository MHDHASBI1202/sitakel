# SITAKEL untuk GitHub Pages

Build ini memakai antarmuka React dan instrument.json dari repo. Vite mengganti pemanggilan API dan alamat berkas hanya saat memakai konfigurasi di folder ini. Build aplikasi Flask tetap terpisah.

Jalankan dari folder frontend setelah pemasangan dependensi.

```powershell
node node_modules/vite/bin/vite.js build --config pages-demo/vite.config.mjs
Copy-Item pages-demo/contoh.pdf pages-demo/dist/contoh.pdf
New-Item -ItemType File pages-demo/dist/.nojekyll -Force
node node_modules/vite/bin/vite.js preview --config pages-demo/vite.config.mjs
```

Buka /sitakel/ pada alamat preview. Publikasikan hanya isi pages-demo/dist ke cabang gh-pages. Perubahan main tidak diterbitkan otomatis. Jalankan pengujian dari folder frontend dengan node pages-demo/check.mjs dan Playwright serta Chrome terpasang.

Semua peran adalah simulasi per tab. Data tersimpan di localStorage dan PDF di IndexedDB pada profil browser yang sama. Gunakan hanya data contoh. Tombol Atur ulang demo menghapus data simulasi untuk profil ini. Muat ulang tab lain sesudah reset. Pencarian berbasis kata kunci, bukan Rasa. Hasil evaluasi adalah simulasi, peringkat tetap tertutup. Tidak tersedia autentikasi server atau sinkronisasi lintas perangkat.

## Pengujian Iterasi 2

Dari frontend, siapkan Node.js, Google Chrome dan Playwright (misalnya npm install --no-save --package-lock=false playwright@1.62.1). Jalankan npm ci sebelum memasang Playwright. Setelah build dan penyalinan PDF di atas, jalankan:

    node pages-demo/check.mjs
    node pages-demo/multi.mjs

Uji kedua memakai tiga tab terpisah, termasuk koreksi pengajuan, lima tahap, publikasi draf, koreksi evaluasi dan keputusan setelah 11 variabel diperiksa. Untuk menguji situs yang sudah terbit, set TEST_URL ke URL dasar Pages dengan garis miring di akhir. Gunakan hanya situs demo dengan data simulasi.
