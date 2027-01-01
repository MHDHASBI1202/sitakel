# PostgreSQL lokal SITAKEL

Jalankan **Jalankan.cmd** di folder utama SITAKEL, lalu buka http://127.0.0.1:5051/. Jika proses Flask lama masih aktif, hentikan proses tersebut lebih dulu dan jalankan kembali. Perubahan ini tidak memerlukan Laravel atau Laragon.

## Koneksi dan migrasi

React memakai API Flask. SQLAlchemy dan psycopg mengakses PostgreSQL. Tanpa DATABASE_URL, aplikasi memulai PostgreSQL lokal di 127.0.0.1 port 55439 dengan basis data postgres dan skema public. Data ada di instance/pgdata. Jaga kerahasiaan instance/pgpass dan instance/secret. Jangan unggah folder instance. Akun lokal bawaan hanya untuk pengembangan.

Saat aplikasi mulai, backend menjalankan skema 001, profil, 002, 003, lalu 004 dalam transaksi. Hindari mengarahkan DATABASE_URL ke server bersama tanpa cadangan dan peninjauan migrasi. Untuk server terpisah gunakan URL SQLAlchemy postgresql+psycopg melalui variabel lingkungan. Pengguna eksternal perlu disiapkan oleh administrator.

## Cara memeriksa fitur

1. Biro → Data kelembagaan → Perda & Pergub. Simpan satu PDF terbit dan satu PDF draf.
2. Daftar instansi → Tambah profil atau Kelola. Pilih kedua peraturan di bagian Dasar hukum dari arsip, lalu simpan.
3. Muat ulang, buka Lihat profil dan cek kedua dokumen. Pengunjung hanya dapat membuka regulasi terbit pada profil terbit. Teks dasar peraturan lama tetap tersimpan terpisah.
4. Sebagai OPD, simpan draf evaluasi. Keluar, masuk kembali dan periksa pilihan tingkat serta tautan. Penilaian baru membuat 11 baris assessment_items. Tingkat kosong diizinkan pada draf.
5. Kirim penilaian lengkap. Tim Biro dapat menyimpan pemeriksaan sementara, meminta koreksi, dan memverifikasi setelah OPD mengirim ulang.

## Struktur evaluasi dan profil

Skema lokal memiliki 22 tabel setelah migrasi 004. Lima tabel tambahan adalah profile_laws, instruments, variables, indicators dan assessment_items. Satu versi instrumen ditentukan dari sidik SHA-256 konten instrument.json setelah penentuan syarat tautan. Mengganti instrumen ketika sudah ada isian periode berjalan membutuhkan keputusan migrasi. Versi lama tetap bisa dibaca. Rekap lintas versi dalam satu tahun diblokir.

Kunci penilaian masih owner dan year. Isian rinci disimpan dalam transaksi yang sama dengan salinan JSON untuk kompatibilitas rekap. Draf pemeriksaan tim tetap menggunakan review_notes dan riwayat keputusan menggunakan decisions. Isian lama tanpa versi tetap dibaca dari JSON dan harus diperiksa kesesuaian instrumennya sebelum disimpan kembali. Tidak ada pencocokan otomatis teks dasar hukum dengan nomor arsip.

## Migrasi 004 dan hak akses

- assessment_rules mencatat versi instrumen, parameter, dan versi mesin. assessment_results menyimpan skor, tingkat terendah, dan penjelasan untuk satu keputusan terverifikasi. Buka Evaluasi kelembagaan → Rekap penilaian → Rincian hasil tersimpan. Menyimpan draf, meminta revisi, atau menyimpan pemeriksaan sementara tidak menghasilkan keputusan akhir.
- Hasil perhitungan teknis dibedakan dari izin publikasi. Peringkat tetap tertutup sampai kebijakan backend/rules.json memenuhi seluruh syarat dan Biro memilih untuk membuka. Referensi persetujuan serta waktu pencatatan pertama disimpan ketika membuka peringkat. Data historis tanpa edisi aturan tidak diberi persetujuan otomatis.
- created_by berasal dari akun masuk. applicant_profile_id hanya diisi untuk OPD. profile_id menunjuk objek yang ditata jika sudah terdaftar. subject_name menyimpan nama objek saat pengajuan, termasuk calon unit. Register BIRO tidak mempunyai pengaju dan tidak terlihat oleh OPD. OPD dapat memilih profil sendiri atau UPTD di bawahnya.
- Untuk data lama, cocokkan profil berdasarkan nama instansi. Jika profil belum ada, buat draf internal. Sebelum migrasi eksternal, periksa kesamaan nama, duplikasi akun per OPD dan riwayat Draf awal. Jika data kasus lama hanya mempunyai judul atau pemilik, konfirmasi objek secara manual. Basis lokal tidak memiliki kasus atau asesmen saat migrasi.
- Perbedaan terhadap rancangan R03: kunci kompatibilitas (owner, year) dipertahankan. Satu akun operator per OPD termasuk akun nonaktif supaya penilaian tahunan tidak terduplikasi. Perubahan login, peran atau pemindahan akun antarinstansi tidak disediakan. Jangan mengubahnya langsung di basis data.

## Mengelola akun

1. Masuk sebagai biro pada aplikasi lokal. Klik Akun → Sandi saya. Jika masih memakai sandi bawaan, ganti dengan sandi unik minimal 12 karakter lalu masuk kembali. Tidak ada pengelolaan kredensial di GitHub Pages.
2. Untuk OPD baru, buat dahulu profil Perangkat daerah melalui Data kelembagaan. Profil draf bisa dipilih. UPTD tidak mempunyai akun pengaju tersendiri.
3. Klik Akun → Kelola akun → Tambah akun. Pilih Operator OPD dan profil atau Staf Biro Organisasi. Masukkan nama akun dan sandi sementara. Pengguna wajib mengganti sandi sementara saat masuk dan melakukan login ulang.
4. Cari akun untuk mengatur ulang sandi atau mengaktifkan dan menonaktifkan akses. Penonaktifan dan reset mengakhiri sesi akun terkait. Akun administrator tidak dapat dinonaktifkan melalui halaman ini. Staf Biro tidak mendapat izin mengelola akun.
5. Untuk basis eksternal, pengelola database perlu memberikan manage_accounts pada akun Biro yang ditunjuk secara terpisah. Jangan gunakan kredensial demo untuk layanan produksi.

## Pemeriksaan teknis

Dari folder proyek jalankan `python -m database.test_integration` setelah dependensi lokal terpasang. Pengujian memakai skema PostgreSQL sementara yang dibuat khusus dan dibersihkan kembali. Jalankan `python -m unittest backend.test_results` untuk uji perhitungan.

GitHub Pages menggunakan data contoh dalam browser. Data tersebut tidak disalin ke PostgreSQL lokal. Untuk akses lintas perangkat diperlukan penyebaran API Flask dan PostgreSQL pada server yang sesuai.

Untuk menjalankan pemeriksaan tampilan tambahan, bangun frontend terlebih dahulu. Sediakan Chrome dan Playwright untuk Node.js, lalu jalankan `python -m database.test_integration --browser`. Chrome berjalan tanpa jendela dan memakai akun contoh pada skema uji. Pengujian ini memeriksa pergantian sandi, pencabutan sesi staf, ringkasan hasil, pembuatan register Biro dan pembatasan regulasi publik.
