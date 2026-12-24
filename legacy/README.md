# SITAKEL · Iterasi pertama

Jalankan Jalankan.cmd dengan klik dua kali. Biarkan terminal terbuka dan kunjungi http://127.0.0.1:5050 di browser. Hentikan dengan Ctrl+C. Di komputer ini Python 3.12 dan Flask sudah tersedia. Jika pindah komputer, instal Python lalu jalankan `python -m pip install -r requirements.txt` dari folder ini.

## Akun lokal untuk demo

| Peran | Nama akun | Kata sandi |
|---|---|---|
| Biro Organisasi | biro | biro-lokal26 |
| Dinas Kehutanan | opd | opd-lokal26 |
| Badan Kesatuan Bangsa dan Politik | opd2 | opd2-lokal26 |

Pengunjung langsung membuka halaman utama. Gunakan data contoh dan PDF nonrahasia. Akun dibuat otomatis saat database kosong. Jangan membuka server pengembangan ini ke jaringan dengan akun contoh.

## Alur penggunaan

1. Masuk sebagai OPD. Buka Penataan → Ajukan draf. Pilih Perangkat daerah, isi judul dan ringkasan, lalu kirim PDF.
2. Keluar dan masuk sebagai Biro. Buka judul, periksa PDF di riwayat, isi catatan dan pilih Minta perbaikan. OPD dapat mengirim revisi pada pengajuan yang sama.
3. Biro memilih jalur, menyetujui draf, membuka PDF yang disetujui untuk dicetak dari browser, lalu mencatat pencetakan. Simpan tiap tahap sesuai urutan. Tanggal tidak boleh mendahului catatan sebelumnya. Dokumen hasil wajib pada tahap terakhir. Pihak luar tidak memiliki akun.
4. Pada jalur produk hukum, buka Arsipkan ke Perda/Pergub. Simpan sebagai Draf, lalu klik Terbitkan di Kelola arsip. Keluar untuk melihat dokumen publik. Masuk kembali sebagai Biro untuk melihat arsip yang sama. Arsip manual tersedia melalui Tambah peraturan. Jalur UPTD yang berakhir pada persetujuan saja tidak menghasilkan Perda/Pergub.
5. Untuk evaluasi, OPD memilih tingkat dan mengisi bukti tiap variabel. Simpan draf atau kirim. Biro membuka Evaluasi kematangan, mengisi catatan di variabel terkait, lalu meminta perbaikan. OPD mengubah bagian bertanda dan mengirim ulang. Biro dapat memverifikasi. Gunakan akun kedua untuk melihat pemisahan data.

## Teknis dan ruang lingkup

Flask, Jinja2, HTML, CSS, JavaScript murni, SQLite. app.py mengatur akses dan transaksi. schema.sql memuat struktur tabel. PDF (maksimal 10 MB per berkas) tersimpan sebagai BLOB di instance/sitakel.db. Cadangkan database saat server berhenti. Jangan publikasikan folder instance. Berkas instrument.json disalin dari Mockup SITAKEL untuk Bimbingan.html dan perlu dicocokkan dengan instrumen resmi sebelum dipakai untuk penilaian sebenarnya.

Mengikuti dokumen kebutuhan revisi bimbingan, termasuk unggah digital yang cakupannya masih perlu diselaraskan dengan proposal. Tahap eksternal dicatat berurutan oleh Biro. Evaluasi menggunakan tahun lokal server dan satu akun per OPD. Validasi tautan memeriksa format, petugas memeriksa isi dan aksesnya.

Belum mencakup direktori profil OPD/UPTD, chatbot, statistik, rekap lintas tahun, pengelolaan akun, penyuntingan metadata arsip, pengujian UAT dan penyiapan server produksi. Belum ada nilai otomatis.
