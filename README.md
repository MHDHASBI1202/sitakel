# SITAKEL · Sumatera Barat

## Demo GitHub Pages

Buka [SITAKEL](https://mhdhasbi1202.github.io/sitakel/). Gunakan profil browser yang sama untuk semua tab demo. Data contoh dan PDF tersimpan di browser itu saja. Semua peran dapat dipilih tanpa sandi. Jangan gunakan data pribadi atau berkas dinas.

1. Pilih **Biro → Akun → Tambah akun**. Masukkan nama akun contoh, pilih **Operator OPD** dan **Dinas Pendidikan**. Simpan dengan **Tambah akun**.
2. Buka tab **Pengunjung → Masuk**, pilih akun baru, lalu **Simulasikan ganti sandi**. Masuk kembali dengan akun tersebut.
3. Di **Penataan kelembagaan**, buat pengajuan dengan PDF contoh. Periksa di tab Biro. Tab OPD Dinas Kehutanan tidak menerima pengajuan ini.
4. Untuk menguji pencabutan sesi, nonaktifkan akun baru dari Biro. Aktifkan kembali jika diperlukan. Pengaturan ulang sandi memicu simulasi ganti sandi lagi.

Kode utama ada di cabang `main`. Cabang `gh-pages` berisi hasil build Vite dengan adapter `frontend/pages-demo`. Demo ini menggunakan pencarian lokal. Untuk menguji autentikasi, database dan integrasi Rasa, jalankan aplikasi lokal.

### Tiga skenario validasi R03

- **Pergantian operator.** Simpan draf penilaian dan pengajuan sebagai OPD. Pada tab Biro, buka Akun dan nonaktifkan akun OPD lama. Tambah akun dengan login baru untuk instansi yang sama. Di tab Pengunjung, pilih Masuk dan akun pengganti. Setelah simulasi ganti sandi, masuk lagi. Periksa draf, tautan bukti dan riwayat pengajuan. Hanya satu operator aktif untuk setiap instansi.
- **Pemeriksaan tim.** Setelah OPD mengirim penilaian, buka Evaluasi kelembagaan sebagai Biro, centang satu variabel dan klik Simpan pemeriksaan. Buka tab Pengunjung, pilih Masuk → tim.biro · Biro Organisasi. Buka Evaluasi kelembagaan → Lanjutkan verifikasi dan periksa variabel lain. Simpan lalu pilih masing-masing variabel untuk memeriksa nama pemeriksa. Simpan pekerjaan sebelum berganti pemeriksa.
- **Penautan UPTD.** Sebagai OPD Dinas Kehutanan, buat pengajuan jenis UPTD dengan pilihan Unit baru atau belum terdaftar. Ajukan contoh pembentukan Balai Bibit. Biro menyetujui draf, memilih Persetujuan Mendagri, mencatat pencetakan, lalu menyelesaikan kedua tahap dengan PDF contoh pada tahap terakhir. Setelah status Selesai, buka Tautkan profil UPTD, pilih Balai Bibit Rimba · Dinas Kehutanan, lalu klik Tautkan UPTD. Muat ulang untuk memeriksa nama awal dan profil tertaut. Jika sudah memilih profil saat membuat pengajuan, tautan sudah tersedia.

Skor GitHub Pages berupa simulasi. Pengesahan perhitungan dan pengumuman peringkat menggunakan konfigurasi backend lokal. Lihat [panduan PostgreSQL](<database/Panduan PostgreSQL.md>).

## Menjalankan di laptop

1. Klik dua kali **Jalankan.cmd** di folder ini. Biarkan jendela terminal yang menjalankan server tetap terbuka. Jika muncul pesan bahwa SITAKEL sudah berjalan, cukup pakai server yang sudah aktif.
2. Buka sendiri [http://127.0.0.1:5051/](http://127.0.0.1:5051/). Tekan Ctrl+F5 jika masih melihat tampilan lama.
3. Pengunjung dapat melihat direktori, peraturan yang terbit, serta pencarian. Klik **Masuk** untuk mengakses ruang kerja.
4. Untuk menghentikan Flask yang dijalankan dari terminal, tekan Ctrl+C di terminal tersebut. PostgreSQL lokal dapat tetap aktif. Setelah aplikasi ditutup, jalankan `python database/local.py stop` dari folder proyek jika ingin menghentikan PostgreSQL juga.

| Peran demo lokal | Nama akun | Kata sandi |
| --- | --- | --- |
| Biro Organisasi | biro | biro-lokal26 |
| Dinas Kehutanan | opd | opd-lokal26 |
| Badan Kesatuan Bangsa dan Politik | opd2 | opd2-lokal26 |

Untuk mendemokan dua akun bersamaan, gunakan jendela biasa untuk Biro dan jendela privat untuk OPD. Tab dalam satu profil berbagi sesi. Muat ulang halaman setelah akun lain mengirim perubahan.

## Alur yang bisa dicoba

- **Penataan** — OPD membuka Penataan kelembagaan → Buat pengajuan dan mengunggah PDF. Biro meninjau versi terakhir, meminta revisi atau memilih Setujui draf. Setelah OPD mengirim versi perbaikan, Biro memilih jalur yang sesuai, mencatat pencetakan lalu membuka Catat perkembangan. Simpan catatan mempertahankan tahap aktif. Centang Tahap ini sudah selesai dan klik Selesaikan tahap untuk maju satu langkah. Di tahap terakhir, centang dahulu lalu lampirkan PDF hasil. Instansi eksternal tidak memiliki akun.
- **Peraturan** — Biro memilih Arsipkan ke Perda/Pergub dari pengajuan selesai yang menghasilkan produk hukum, atau Tambah dokumen untuk PDF manual. Pilih Draf atau Terbit. Untuk menerbitkan draf, buka Kelola, ganti Publikasi ke Terbit dan simpan. Klik Keluar di katalog untuk melihat daftar publik.
- **Evaluasi** — OPD memilih tingkat dan melengkapi tautan bukti tiap variabel. Simpan draf dapat digunakan selama pengisian. Kuning berarti belum lengkap, hijau lengkap dan merah perlu perbaikan. Klik Lengkapi untuk menuju isian yang kurang. Kirim penilaian muncul setelah 11 variabel lengkap. Biro dapat memilih Simpan pemeriksaan untuk melanjutkan nanti. Catatan disimpan secara internal sampai keputusan dikirim. Biro membuka penilaian dan mencatat perbaikan per variabel (termasuk Tautan bermasalah atau Akses terkunci), lalu memilih Kembalikan ke OPD. OPD mengubah variabel bertanda dan memilih Kirim ulang. Biro meninjau lagi dan memutuskan verifikasi.
- **Direktori** — Biro membuka Data kelembagaan → Tambah profil. Simpan perangkat daerah terlebih dahulu. Untuk UPTD, pilih induk dari daftar. Terbitkan induk sebelum menerbitkan UPTD. Untuk menarik induk dari publikasi, pindahkan atau ubah seluruh UPTD yang terbit menjadi draf terlebih dahulu. Perubahan nama induk otomatis tampil pada detail UPTD. Periksa dan pilih ulang induk untuk data lama yang namanya tidak cocok persis.

## Pengembangan

React dan TypeScript dibangun dengan Vite. Tailwind CSS mendukung tata letak bersama CSS proyek. Dialog menggunakan Radix UI, ikon menggunakan Lucide. Flask melayani REST API dan hasil build dari satu alamat. SQLAlchemy menggunakan PostgreSQL melalui psycopg. Data lokal tersimpan di instance/pgdata, dengan kredensial lokal di instance/pgpass. Jangan membagikan folder instance. Database SQLite lama tersimpan di instance/sitakel.db, terpisah dari versi aktif.

Gunakan Python 3.12 dan Node.js 24 di Windows x64. Jalankan `npm.cmd run build --prefix frontend` setelah mengubah React. Untuk pengembangan dengan pemuatan otomatis, jalankan Flask lalu `npm.cmd run dev --prefix frontend` di terminal kedua. Port Flask 5051 dan PostgreSQL lokal 55439. Instalasi awal pada komputer baru memerlukan internet. DATABASE_URL dapat mengarah ke PostgreSQL tersendiri dengan format postgresql+psycopg. Akun contoh hanya dibuat pada mode lokal.

Versi ini untuk demo lokal. Gunakan dokumen contoh. Baca [audit kebutuhan](<Audit Kebutuhan.md>) untuk melihat cakupan dan hal yang masih menunggu persetujuan.

Saat verifikasi akhir, Biro perlu memeriksa setiap variabel dan mencentang bukti yang sesuai. Jika ada kekurangan, simpan catatan pada variabel yang perlu dikoreksi lalu pilih Kembalikan ke OPD. Catatan baru tersimpan di server sesudah keputusan dikirim. Riwayat versi dan keputusan tersedia bagi OPD pemilik, sedangkan tahap eksternal hanya tersedia bagi Biro.

### Evaluasi kematangan

Buka menu Evaluasi → Rekap penilaian sebagai Biro. Dasar perhitungan adalah [Lampiran Permendagri 99 Tahun 2018 bagian A.2.b–c, halaman 20–21](https://peraturan.bpk.go.id/Download/284222/Permendagri%20Nomor%2099%20Tahun%202018.pdf#page=20). Lihat juga [materi implementasi Biro Organisasi Jawa Tengah, halaman 18–19](https://www.karanganyarkab.go.id/wp-content/uploads/2019/08/MATERI-IMPLEMENTASI-PERMENDAGRI-99-TAHUN-2018.pdf#page=19) untuk contoh pembatasan kenaikan level.

- Sistem menjumlahkan tingkat 1–5 dari 11 variabel terverifikasi. Batas atas kategori berturut-turut 19, 28, 37, 46 dan 55. Lampiran mulai dari 10, tetapi 11 jawaban sah menghasilkan minimal 11.
- Level organisasi mengikuti nilai minimum dari seluruh tingkat. Pemeriksa bertanggung jawab memeriksa bukti pemenuhan bertahap. Contoh simulasi 10 × 5 + 1 = 51, kategori sangat tinggi dan level I. Sistem menyimpan hasil verifikasi baru di audit maturity dan menghitung ulang rekap dari jawaban.
- KOD = jumlah skor semua OPD / jumlah OPD. Pratinjau memakai seluruh akun OPD periode berjalan, menunggu semua terverifikasi, lalu membulatkan tampilan ke dua desimal. Cocokkan peserta dengan daftar OPD resmi sebelum publikasi.
- Sesuai FR-16–20, pratinjau internal belum disahkan sebagai hasil lokal. Konfirmasi contoh hitung dengan Biro, urutan pemeringkatan, hasil seri dan peserta. Simpan salinan konfigurasi lama sebelum memperbarui backend/rules.json. Isi year dengan tahun numerik, approval dengan referensi pengesahan, participants dengan daftar login OPD terurut dan instrument dengan hasil backend.results.digest(instrument) atas instrumen API termasuk requires_link. Gunakan versi yang sama dengan backend.results.VERSION. Implementasi mendukung ranking score_desc dan ties dense (1,1,2) atau competition (1,1,3) hanya bila disetujui. Aturan lain memerlukan perubahan kode dan uji ulang. Biro tetap harus membuka akses. Perubahan data atau kebijakan menutup akses secara otomatis.
- Jalankan `python -m unittest backend.test_results -v` dan `python ui-preview/workflow.py` dari direktori proyek setelah build. Uji kedua memakai PostgreSQL sementara dan Chrome tanpa jendela pada lingkungan pengembangan ini. Konfigurasi persetujuan simulasi hanya dibuat di direktori sementara.


## Chatbot & pencarian

Tanya SITAKEL mencari profil dan regulasi terbit. Coba “Daftar Pergub”, “Di mana alamat Dinas Kehutanan?” atau “Siapa induk UPTD Balai Hutan?”. Hasil bergantung pada katalog. Setiap pertanyaan berdiri sendiri. Klik PDF dari hasil pencarian pengunjung ikut dihitung dalam daftar populer.

Rasa NLU berjalan dalam Python 3.10 terpisah di 127.0.0.1 port 5056. Flask menangani validasi, pencarian di PostgreSQL dan penyusunan jawaban. Saat model belum siap, label Pencarian cadangan menandai penggunaan aturan kata kunci. Percakapan hanya tampil selama halaman aktif.

Pada instalasi baru, jalankan `chatbot\setup.cmd` dari folder proyek dengan internet tersedia sebelum menjalankan `Jalankan.cmd`. Untuk memperbarui contoh, edit `chatbot/data/nlu.yml`, jalankan `chatbot\train.cmd` dan mulai ulang aplikasi. Periksa `chatbot/worker.log` jika mode cadangan terus muncul. Jalankan `python chatbot/check.py` ketika model siap untuk memeriksa klasifikasi, entitas dan hasil dengan data sintetis.


### Audit setelah bimbingan

[Lihat hasil pemeriksaan 62 butir](Audit%20SITAKEL%2062%20Butir.md). Saat aplikasi dimulai, database/002.sql menambah status aktif akun, waktu pencatatan, catatan pemeriksaan dan arsip pengumuman. Periksa pada salinan sebelum digunakan dengan data instansi. Jangan mengisi manual jam peristiwa lama.

- Catat usulan pada akun Biro membuat register internal. Nama OPD dalam register tidak memberikan hak baca kepada OPD. Entri dengan draf awal dari OPD tetap mengikuti alur revisi OPD. Konfirmasi versi sebelum menyetujui. Opsi Tidak dilanjutkan perlu alasan dan konfirmasi serta mengakhiri proses.
- Perubahan nama perangkat daerah dan UPTD memerlukan dasar peraturan. Pemeriksa tetap bertanggung jawab atas kebenaran rujukan.
- Pilih periode pada Rekap penilaian untuk melihat arsip pengumuman. Hanya tahun berjalan dan rekaman pengumuman tersimpan yang tersedia. Akses periode tertutup tetap diperiksa oleh server.
- Untuk mengulang regresi, jalankan python chatbot/regression.py dengan Rasa lokal aktif. Berkas chatbot/evaluation/regression-audit.csv diperbarui tanpa mengubah jawaban lama. Gunakan data uji baru untuk penilaian independen.
