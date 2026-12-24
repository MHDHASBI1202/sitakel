> Arsip pemeriksaan awal. Lihat [audit terbaru 62 butir](Audit%20SITAKEL%2062%20Butir.md) untuk implementasi dan hasil uji setelah bimbingan.

# SITAKEL — pemeriksaan kebutuhan per 16 Desember 2026

Acuan utama adalah Kebutuhan Fungsional dan Nonfungsional Sistem Tata Kelola Kelembagaan – Revisi Bimbingan Final, 20 November 2026. Status di bawah menunjukkan cakupan implementasi. Persetujuan pengguna dan kelulusan UAT memerlukan bukti tersendiri.

## Kebutuhan fungsional

| Butir | Temuan dan tindak lanjut |
|---|---|
| FR-01 | Login, logout, peran dan pencabutan sesi di server. Sesi lama sebelum perubahan perlu login ulang. |
| FR-02–04 | Pencatatan oleh Biro, pencarian, alur tahap dan riwayat. OPD hanya menerima riwayat pengajuan dan keputusan miliknya. Tahap eksternal tetap dicatat manual oleh Biro. |
| FR-05 | Arsip manual dan arsip hasil dengan referensi kasus asal, nomor, tahun, jenis dan PDF. |
| FR-06 | Relasi UPTD melalui parent_id ke perangkat daerah. Pemilihan induk, navigasi dua arah dan validasi publikasi tersedia. Periksa kecocokan nama induk pada data lama sebelum publikasi. |
| FR-07–08 | Status publik berlaku untuk katalog, sumber pencarian, daftar populer dan permintaan PDF baru. Salinan yang sudah diunduh tidak dapat ditarik kembali. |
| FR-09 | Rasa NLU lokal untuk Perda, Pergub dan profil. Sumber dari katalog terbit, dengan tautan PDF atau detail profil. Mode cadangan diberi label. Pertanyaan diproses satu per satu. Evaluasi dengan pertanyaan independen dari pengguna masih diperlukan. |
| FR-10–12 | Draf, indikator, bukti per variabel, kelengkapan, penguncian dan antrean. 11 variabel berasal dari mockup, perlu validasi instrumen periode terkait. |
| FR-13–15 | Pemeriksaan manusia ditandai per variabel. Biro mengirim koreksi atau menyetujui seluruh variabel. OPD hanya memperbaiki variabel bertanda. Catatan pemeriksaan Biro yang belum diputuskan masih berada di browser. |
| FR-16–17 | Pratinjau Biro dan audit hasil terverifikasi memakai Permendagri 99/2018 A.2.b–c. Skor, kategori dan level minimum diuji. Konfirmasi contoh hitung lokal sebelum disahkan. |
| FR-18 | Rekap tahun berjalan mencakup semua akun OPD termasuk yang belum mengirim. Pemeringkatan menunggu aturan dan verifikasi seluruh peserta. Perlu konfirmasi daftar peserta, periode dan aturan seri. |
| FR-19–20 | Akses tertutup secara default. Biro dapat membuka ketika hasil siap atau menutup kembali. OPD tidak menerima skor saat tertutup. Perubahan sumber atau aturan membatalkan kecocokan hasil dengan pengumuman. Buka/tutup telah diuji dengan kebijakan simulasi. Pengesahan lokal belum tersedia. |
| FR-21 | Popularitas dihitung dari klik dokumen hasil pencarian pengunjung. Daftar menampilkan maksimal lima dokumen terbit. Ini ukuran pemilihan dokumen, bukan jumlah orang unik atau frekuensi teks pertanyaan. |
| FR-22–25 | Draf, komentar, revisi dan persetujuan. Referensi versi final disimpan secara eksplisit. Cetak menggunakan penampil PDF browser. Berkas kerja yang sudah bisa dilihat tetap dapat disalin lewat fitur browser. |

## Kebutuhan nonfungsional

| Butir | Bukti teknis dan batas pemeriksaan |
|---|---|
| NFR-01–04 | Pembatasan server, pemilik dari sesi, transaksi, nomor revisi, filter publik dan akses PDF. Uji sampel meliputi penolakan OPD lain, koreksi terbatas dan penarikan dokumen. Uji beban konkurensi belum dilakukan. |
| NFR-05 | Hash kata sandi, sid acak dengan hash di database, masa aktif delapan jam untuk demo dan pencabutan saat logout. Cookie lama ditolak dalam pengujian. Ganti akun contoh sebelum penggunaan nyata. |
| NFR-06–07 | Pesan simpan setelah respons server, pemeriksaan input, status, navigasi koreksi dan pengingat perubahan. Simulasi kegagalan penyimpanan dan validasi istilah oleh pengguna masih diperlukan. |
| NFR-08 | Header Server-Timing memberikan durasi pemrosesan aplikasi sebelum commit dan transfer jaringan. Belum ada target, dataset, skenario pengguna serentak atau hasil uji performa yang disepakati. |
| NFR-09 | Build TypeScript dan Vite berhasil. Pengujian visual browser dan ukuran layar masih terbuka. |
| NFR-10 | Tabel audit mencatat pelaku, waktu, objek dan perubahan untuk kasus, penilaian, profil, dokumen dan kebijakan. Tabel decisions menyimpan snapshot jawaban saat keputusan. Belum ada halaman audit khusus. |
| NFR-11–12 | Pemeriksaan manusia, aturan di backend/rules.json dan pencarian di backend/search.py. Simpan versi aturan terdahulu dan uji ulang dengan contoh resmi sebelum mengaktifkan skor. Belum ada pengelolaan versi aturan melalui UI. |
| NFR-13 | Tabel hits hanya menyimpan jenis, ID dan total. Pertanyaan dikirim melalui POST. Kebijakan retensi log teknis server masih perlu disepakati. |
| NFR-14–15 | PDF diperiksa melalui ekstensi, penanda awal/akhir dan ukuran maksimal 10 MB. Tidak termasuk pemeriksaan mendalam isi PDF. Versi terdahulu tetap tersimpan dan versi disetujui ditandai. |

## Keputusan yang diperlukan dalam bimbingan

1. Minta contoh perhitungan resmi untuk dua OPD termasuk kasus prasyarat gagal dan nilai seri. Pastikan siapa yang mengesahkan aturan serta kapan hasil boleh dibuka.
2. Konfirmasi apakah OPD hanya melihat riwayat draf dan keputusan, sesuai FR-04 dan FR-25, atau perlu melihat sebagian tahap eksternal.
3. Sepakati arti dokumen populer, contoh pertanyaan publik, retensi log, waktu respons, jumlah pengguna serentak, browser dan ukuran layar UAT.
4. Selaraskan batasan proposal dengan unggah digital. Validasi korpus Rasa, penilaian entitas serta relevansi hasil bersama Biro.

## Pemeriksaan yang dilakukan

Pada 16 Desember 2026, delapan skenario di `chatbot/check.py` lulus dengan model Rasa lokal dan katalog sintetis. Uji mencakup dua jenis peraturan dengan nomor dan tahun sama, alamat, induk UPTD, daftar unit di bawah induk, nomor yang tidak tersedia, sapaan dan pertanyaan di luar domain. API aplikasi mengembalikan mode Rasa NLU. Hasil ini hanya memeriksa fungsi dasar. Sebagian kalimat mirip data latih sehingga angka tersebut tidak mengukur akurasi pada pertanyaan pengguna baru.

Uji PostgreSQL terpisah mencakup perubahan nama induk, penolakan nama ganda, induk kosong, hubungan ke diri sendiri, perubahan induk menjadi UPTD saat masih memiliki anak, serta pemblokiran publikasi jika induk masih draf. Profil dan regulasi draf tidak muncul dalam jawaban chatbot.

Build React dan pemeriksaan tipe berhasil. Pengujian API memakai PostgreSQL sementara dengan dua OPD, Biro dan pengunjung, terpisah dari data demo. Skenario mencakup pembuatan kasus, revisi, lima tahap, arsip manual dan terkait pengajuan, pengembalian publikasi menjadi draf, profil, pencarian, hit populer, penolakan sesi lama, evaluasi, koreksi, verifikasi dan peringkat tertutup. PDF uji berupa data sintetis untuk alur unggah. Pembacaan dan cetak berkas nyata perlu diperiksa di browser.
