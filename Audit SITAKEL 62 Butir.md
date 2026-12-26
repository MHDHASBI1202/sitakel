# Audit implementasi SITAKEL setelah bimbingan prototipe

Acuan utama adalah [proposal final](../../Proposal%20Fix/Proposal_TA_MHD_HASBI_2311522032_Final_UAT_ISO25010.docx) §1.3, §3.2.1 dan §3.5 serta [kebutuhan revisi final](../../Kebutuhan%20Sistem/Kebutuhan%20Fungsional%20dan%20Nonfungsional%20Sistem%20Tata%20Kelola%20Kelembagaan%20-%20Revisi%20Bimbingan%20Final.docx). Tujuan use case diambil dari deskripsi dan diperiksa bersama alur utama serta alternatif. Matriks mencatat tinjauan kode dan uji terpilih. Satu alur dapat mendukung beberapa butir.

| Kelompok | Terimplementasi | Sebagian | Perlu validasi |
|---|---:|---:|---:|
| Fungsional | 22 | 0 | 3 |
| Nonfungsional | 11 | 0 | 4 |
| Use case | 20 | 0 | 2 |
| Total | 53 | 0 | 9 |

**Terimplementasi** berarti fungsi inti ditemukan pada kode dan alur terkait diperiksa. **Sebagian** berarti masih ada keterbatasan teknis atau bukti uji belum mencukupi. **Perlu validasi** berarti keputusan instansi atau parameter uji menentukan penerimaan. Tidak ada butir yang seluruh fungsinya absen. Kategori ini tidak menyatakan kelulusan UAT, sertifikasi ISO atau persentase penyelesaian TA.

## Pembaruan chatbot v19

[Laporan uji dan batas pengukuran](chatbot/evaluation/audit19/Laporan.md) mencatat 189/200 maksud dan 192/200 jawaban benar pada uji awal model aktif. Pengulangan setelah koreksi menghasilkan 200/200 respons sesuai kunci pada soal yang sama. NFR-12 dan NFR-13 ditinjau pada instalasi lokal. Uji integrasi mencakup riwayat sumber lama dan aktif, statistik anonim, publikasi dan pergantian periode simulasi. Kesesuaian konfigurasi log infrastruktur produksi tetap memerlukan keputusan instansi.

## Keputusan untuk bimbingan

1. Proposal §1.3 menempatkan penataan sebagai register internal Biro. FR-22 sampai FR-25 menambahkan pengajuan digital oleh OPD. Pertahankan dua jalur dalam rancangan dan selaraskan proposal bersama pembimbing. Entri awal oleh Biro dianggap internal, termasuk data lama. Pastikan pemetaan ini sebelum memakai data nyata. OPD melihat draf, keputusan dan versi miliknya. Akses tahap eksternal masih perlu persetujuan Biro.
2. Uji di depan Biro dengan satu draf revisi dan satu tautan terkunci. Simpan pemeriksaan, muat ulang, cek bahwa OPD belum menerima catatan sampai keputusan dikirim. Periksa apakah tindakan penghentian dan kewenangan penutupan arsip tahun lalu sesuai prosedur.
3. Validasi dua contoh hasil OPD, termasuk satu kasus nilai seri atau level tertahan. Konfirmasi peserta per tahun dan aturan publikasi. Jangan memakai persetujuan simulasi sebagai pengesahan. Riwayat periode baru tersedia sejak pengumuman tersimpan. Rekap historis yang sudah ditutup tidak dibuka ulang dari layar arsip.
4. Prioritaskan kesalahan pencarian dan klarifikasi chatbot sebelum demo publik. Minta pertanyaan baru dari pengguna untuk evaluasi independen. Tetapkan definisi statistik populer, periode, retensi, batas berkas, perangkat dan beban uji.
5. Lanjutkan log iterasi, UAT dan evaluasi kualitas sesuai proposal. Uji perpindahan versi basis data pada salinan terpisah dan cek PDF nyata sebelum penggunaan operasional.

## Pemetaan BPMN To-Be dan arahan pembimbing

Acuan [Kegiatan 5, Gambar 2, 4 dan 6](../../Persiapan%20Wawancara/Kegiatan%205%20-%20Revisi%20Identifikasi%20Masalah%20dan%20ESIA.docx) dilengkapi revisi pengajuan digital dalam dokumen kebutuhan final. Seluruh 62 uraian kebutuhan dan tujuan use case dicocokkan dengan teks dokumen final.

| Proses | Alur dan batas peran | Bukti |
|---|---|---|
| P1 Penataan | Register internal atau draf OPD, keputusan Biro, revisi, konfirmasi final dan pencatatan cetak. Hanya tahap aktif dapat diselesaikan. Biro mencatat pekerjaan instansi luar. OPD melihat draf serta keputusan miliknya. | UC-02–05 dan UC-19–22. Empat rute diuji melalui API, satu rute lima tahap juga melalui browser. |
| P2 Evaluasi | Satu pengiriman setelah 11 variabel lengkap. Kuning menandai isian belum lengkap, merah untuk koreksi, hijau untuk lengkap. Garis tepi menunjukkan posisi. Catatan sementara tetap di Biro. OPD memperbaiki bagian yang dikembalikan. | UC-10–17. Dua OPD simulasi, jumlah 84 dan rata-rata 42. Kebijakan contoh hanya untuk uji pembukaan dan penutupan. |
| P3 Repositori | Profil dan induk UPTD, publikasi, penarikan dokumen, pencarian kata kunci dan chatbot. Akses publik mengikuti izin terbaru. | UC-05–09 dan UC-18. PDF publik dibuka dan diuji kembali setelah ditarik. |

**Definisi sementara FR-21** menggunakan maksimum lima dokumen terbit. Satu pencarian pengunjung yang mengembalikan tepat satu dokumen menambah totalnya satu kali. Pengulangan dihitung sebagai pencarian baru. Daftar ini tidak mengukur jumlah orang unik. Hitungan kumulatif dimulai sejak perubahan ini. Klik lama dipisahkan dalam kategori lain. Penarikan menyembunyikan dokumen, penerbitan ulang ID yang sama mempertahankan hitungannya. Konfirmasi definisi dan periode kepada Biro.

## Bukti dan batas pengujian

- [Log regresi](ui-preview/regresi-62.log), [uji API](ui-preview/workflow.py) dan [uji browser](ui-preview/workflow.cjs). PostgreSQL sementara, Chrome tanpa jendela, PDF simulasi dua halaman. Skenario mencakup alur utama serta alternatif terpilih. Satu skenario dapat mendukung beberapa butir.
- TypeScript dan build React berhasil. Tujuh uji unit pada backend.test_results dan backend.test_chat lulus. Sebagian uji chatbot menggunakan simulasi klasifikasi. Uji Rasa aktif dijalankan terpisah dengan 200 pertanyaan baru.
- Sampel server lokal sebelum pembaruan v19 dalam milidetik mencakup pencarian 4,70–14,22, simpan draf berhasil 11,73–11,98, verifikasi 7,10–22,67 dan rekap 4,18–10,92. Pengujian ini belum mengukur beban bersamaan.
- Uji gangguan mencakup pembatalan permintaan di browser dan kegagalan commit buatan. Belum mencakup koneksi putus setelah server berhasil menyimpan. Pencetakan fisik, izin Google Drive nyata, perangkat instansi dan penerimaan pengguna masih perlu diuji.
- [Riwayat regresi chatbot terdahulu](chatbot/evaluation/regression-audit.csv) tetap terpisah dari hasil iterasi ini.

## Matriks 62 butir

Lokasi berkas Python berada di backend, berkas React di frontend/src, SQL di database, dan skrip alur di ui-preview. [Versi untuk Excel](Matriks%20Audit%20SITAKEL.csv) memuat ID, pernyataan, hubungan, status, bukti dan lokasi kode.


### Kebutuhan fungsional

| ID | Kebutuhan dan acuan | Status | Temuan | Kode |
|---|---|---|---|---|
| FR-01 | Sistem mengautentikasi akun dan membuka fungsi sesuai peran serta menyediakan keluar akun. (UC-01) | Terimplementasi | Sesi sesuai peran. Akun nonaktif dan sesi setelah keluar ditolak. | api.py · sesi / main.tsx |
| FR-02 | Sistem menyimpan catatan penataan internal berisi organisasi, jenis usulan, ringkasan, draf awal, dan lampiran tambahan opsional. (UC-02) | Terimplementasi | Biro membuat register internal dengan draf dan lampiran. OPD terkait tidak dapat mengambil berkasnya. | api.py · cases / Tracking.tsx |
| FR-03 | Sistem mencatat pembaruan tahap, tanggal, catatan, dan dokumen hasil tahap pada kasus yang sama; riwayat sebelumnya tetap dapat ditelusuri. (UC-03) | Terimplementasi | Empat jalur diuji. Tahap aktif bisa diberi catatan berulang. Penghentian perlu alasan dan konfirmasi. | api.py · detail / Tracking.tsx |
| FR-04 | Sistem mencari dan menampilkan status terakhir, riwayat tahap, catatan serta dokumen satu kasus penataan. (UC-04) | Terimplementasi | Filter kode, OPD, judul dan status ada di Tracking. Detail serta pembatasan riwayat diuji melalui API. | Tracking.tsx · register |
| FR-05 | Sistem menyimpan salinan final Perda/Pergub beserta jenis, nomor, tahun, judul dan hubungan dengan kasus asal jika tersedia. (UC-05) | Terimplementasi | Arsip manual dan dari kasus selesai diuji. Kunci jenis, nomor dan tahun menolak duplikat persis. | api.py · laws / Catalog.tsx |
| FR-06 | Sistem menambah dan memperbarui profil OPD/UPTD, hubungan induk UPTD, alamat informasi, serta dasar peraturan jika relevan. (UC-06) | Terimplementasi | Profil memeriksa induk, publikasi induk, duplikasi dan dasar perubahan nama. Keabsahan dasar diperiksa manusia. | api.py · profiles / Catalog.tsx |
| FR-07 | Sistem mengatur status publik/internal untuk profil dan dokumen final yang diizinkan serta menerapkan perubahan itu pada pencarian dan chatbot. (UC-07) | Terimplementasi | Pencabutan publikasi diuji pada pencarian, chatbot, popularitas dan akses PDF berikutnya. | api.py · profile_rows, laws |
| FR-08 | Sistem mencari profil dan Perda/Pergub yang dipublikasikan, menampilkan detail serta membuka atau mengunduh salinan yang diizinkan. (UC-08) | Terimplementasi | Katalog terbit dan sumber PDF diuji. Detail profil memuat ulang daftar terbaru sebelum tampil. | Catalog.tsx / search.py |
| FR-09 | Sistem menerima pertanyaan bahasa natural untuk mencari Perda/Pergub dan profil publik, lalu menampilkan hasil dengan tautan sumber atau pemberitahuan tidak ditemukan. (UC-09) | Terimplementasi | Rasa aktif. Pada 200 soal baru, 189 maksud dan 192 respons benar. Pencarian mengembalikan sumber, klarifikasi atau pesan kosong sesuai hasil. | chat.py / relevance.py / Chat.tsx |
| FR-10 | Sistem menampilkan petunjuk, variabel dan pilihan tingkat serta menyimpan dan membuka kembali isian penilaian mandiri sebagai draft. (UC-10) | Terimplementasi | OPD membuka 11 variabel dan dapat menyimpan serta melanjutkan draf. | Evaluation.tsx · Editor |
| FR-11 | Sistem mengaitkan tautan bukti dukung dengan variabel atau syarat yang dinilai, termasuk perubahan tautan saat isian dapat diedit. (UC-10) | Terimplementasi | Tautan diuji saat pengisian dan revisi. Pengecekan izin baca dilakukan pemeriksa. | Evaluation.tsx · Editor |
| FR-12 | Sistem memeriksa kelengkapan isian wajib sebelum kirim final, mengunci isian yang berhasil dikirim, dan memasukkannya ke daftar verifikasi Biro. (UC-11) | Terimplementasi | Tombol kirim menunggu isian lengkap. Server menolak data kurang dan versi lama. | api.py · assessment |
| FR-13 | Sistem menampilkan isian final, petunjuk tingkat dan tautan bukti per variabel untuk diperiksa manusia, serta mencatat hasil pemeriksaannya. (UC-12) | Terimplementasi | Tanda pemeriksaan dan catatan sementara bertahan setelah muat ulang serta tidak terkirim ke OPD. | api.py · assessment / review_notes |
| FR-14 | Sistem menyimpan keputusan setuju atau minta perbaikan dengan catatan yang menunjuk bagian terkait; pengembalian membuka kembali akses koreksi OPD. (UC-12) | Terimplementasi | Keputusan koreksi memuat catatan per variabel. Persetujuan mensyaratkan seluruh pemeriksaan. | api.py · assessment / review_notes |
| FR-15 | Sistem menampilkan catatan pengembalian, mengizinkan perbaikan pada isian yang dikembalikan, dan mengunci kembali isian saat kirim ulang berhasil. (UC-13) | Terimplementasi | Hanya variabel bertanda dibuka. Pengiriman ulang mengunci isian dan mempertahankan riwayat. | Evaluation.tsx · riwayat |
| FR-16 | Sistem memeriksa prasyarat tingkat dari hasil verifikasi manusia menggunakan aturan yang telah disahkan; syarat belum terpenuhi tidak boleh dianggap terpenuhi. (UC-14) | Perlu validasi | Pratinjau memakai tingkat minimum dan verifikasi manual. Biro perlu memvalidasi bukti bertahap per variabel. | results.py · individual |
| FR-17 | Sistem menghasilkan nilai dan tingkat dari data terverifikasi menggunakan rumus, bobot dan versi aturan yang disetujui; perhitungan ditahan bila aturan belum lengkap. (UC-14) | Perlu validasi | Skor 11–55 dan kategori diuji. Pengesahan aturan serta contoh hitung resmi lokal belum tersedia. | results.py · individual |
| FR-18 | Sistem menyajikan rekap dan pemeringkatan dari hasil terverifikasi pada periode yang sama, dengan penanda data yang belum selesai. (UC-15) | Perlu validasi | Rekap memisahkan hasil lengkap. Peringkat simulasi berjalan. Peserta, urutan dan aturan seri perlu pengesahan. | results.py · calculate |
| FR-19 | Sistem membuka atau menutup akses pemeringkatan bagi OPD; kondisi awal tertutup dan pembukaan mensyaratkan hasil siap diumumkan. (UC-16) | Terimplementasi | Akses tertutup saat belum siap. Uji membuka dan menutup memakai kebijakan sementara khusus pengujian. | api.py · results |
| FR-20 | Sistem menampilkan pemeringkatan yang diizinkan hanya ketika hasil telah selesai diverifikasi dan akses dibuka Biro; saat tertutup tampilkan status akses tanpa nilai/peringkat. (UC-17) | Terimplementasi | OPD menerima hasil hanya saat dibuka. Periode arsip tersimpan dapat dipilih. Uji lintas tahun memakai data sintetis. | Results.tsx / ranking_snapshots |
| FR-21 | Sistem menampilkan kata kunci atau dokumen yang paling sering dicari berdasarkan catatan pencarian agregat tanpa meminta atau menampilkan identitas pengunjung. (UC-18) | Terimplementasi | Pencarian publik dengan satu hasil peraturan dihitung per permintaan. Klik PDF, akses internal, hasil kosong dan ambigu dikecualikan. Urutan dan penarikan terbitan diuji. | api.py · search, popular / Catalog.tsx |
| FR-22 | Sistem menerima unggahan draf dokumen penataan kelembagaan dari OPD dan mengaitkannya dengan pengajuan yang dibuat. (UC-19) | Terimplementasi | Unggah PDF awal terikat ke pemilik sesi. Transaksi gagal tidak meninggalkan kasus baru. | api.py · cases |
| FR-23 | Sistem menampilkan dokumen yang diajukan OPD, memungkinkan Biro memeriksa dan menyimpan komentar atau keputusan perlu revisi/setujui final. (UC-20) | Terimplementasi | Komentar wajib saat koreksi. Biro harus mengonfirmasi versi terakhir untuk persetujuan final. | Tracking.tsx · Setujui draf |
| FR-24 | Sistem menampilkan catatan revisi dari Biro dan menerima unggahan versi perbaikan serta pengajuan ulang sampai dokumen disetujui final. (UC-21) | Terimplementasi | Versi revisi baru dapat dikirim dan ditinjau kembali. | api.py · Kirim revisi |
| FR-25 | Sistem menyimpan dan menampilkan riwayat versi, komentar, dan keputusan pada satu pengajuan; setelah final disetujui, sistem menyediakan berkas final untuk diunduh atau dicetak. (UC-22) | Terimplementasi | Kontrol unduh final hanya setelah persetujuan. Isi PDF dibandingkan dengan berkas masukan dan akses OPD diperiksa. Pencatatan cetak diuji tanpa printer. | Tracking.tsx / api.py · detail, pdf |

### Kebutuhan nonfungsional

| ID | Kebutuhan dan acuan | Status | Temuan | Kode |
|---|---|---|---|---|
| NFR-01 | Otorisasi diperiksa di server pada setiap operasi dan akses berkas; Biro mengakses tracking, OPD mengakses isian miliknya, publik hanya objek publik. (Keamanan) | Terimplementasi | Uji lintas peran meliputi register, detail, draf, lampiran dan PDF publik yang ditarik. | api.py · start, pdf, detail |
| NFR-02 | Identitas OPD berasal dari sesi, bukan dipercaya dari isian permintaan; akun OPD A tidak dapat membaca/mengubah bukti penilaian OPD B. Peringkat yang diumumkan mengikuti FR-20. (Keamanan data OPD) | Terimplementasi | Pemilik diambil dari sesi. OPD kedua ditolak saat membuka penilaian pertama. | api.py · assessment |
| NFR-03 | Penyimpanan kirim final, penguncian dan antrean verifikasi dilakukan sebagai satu transaksi; kirim berulang tidak menciptakan isian final ganda. Koreksi hanya pada status dikembalikan. (Integritas status) | Terimplementasi | Transaksi dan nomor revisi melindungi kirim final. Kirim dengan revisi lama tidak menggandakan keputusan. | api.py · check_rev, finish |
| NFR-04 | Filter publik/internal diterapkan pada daftar, detail, berkas, pencarian dan chatbot; perubahan ke internal berlaku untuk permintaan baru termasuk tautan langsung. (Kerahasiaan publikasi) | Terimplementasi | Filter terbit diuji saat pencabutan. Salinan yang sudah diunduh tetap berada di luar kendali sistem. | api.py · profiles, search, pdf |
| NFR-05 | Kata sandi tidak disimpan sebagai teks biasa, sesi dibatalkan saat keluar, dan fungsi terlindungi menolak penggunaan ulang sesi yang dibatalkan. (Keamanan sesi) | Terimplementasi | Hash kata sandi, validitas akun dan sesi server diperiksa. Penggunaan ulang sesi setelah keluar ditolak. | api.py · login, logout |
| NFR-06 | Pesan berhasil hanya muncul setelah penyimpanan terkonfirmasi; kegagalan tidak menghapus versi terakhir yang berhasil disimpan dan pengguna memperoleh pesan tindakan lanjut. (Keandalan penyimpanan) | Terimplementasi | Simulasi putus koneksi mempertahankan formulir sampai berhasil dicoba ulang. Kegagalan commit simulasi mengembalikan 503 dan tidak menaikkan revisi. | ui.tsx · Form / api.py · finish |
| NFR-07 | Label tahap, variabel, status dan tindakan menggunakan istilah yang disepakati Biro/OPD; pesan validasi menunjuk kolom serta perbaikannya; simpan draft dibedakan dari kirim final. (Kemudahan penggunaan) | Perlu validasi | Warna aktif dan nonaktif diuji pada navigasi. Label serta petunjuk perlu penilaian pengguna. | Evaluation.tsx / Tracking.tsx |
| NFR-08 | Waktu respons pencarian, simpan draft, verifikasi dan rekap dicatat pada dataset serta jumlah pengguna serentak yang disepakati. Batas penerimaan tiap operasi ditetapkan sebelum uji kinerja. (Kinerja) | Perlu validasi | Sampel waktu server tersedia. Target, volume data dan jumlah pengguna serentak belum disepakati. | ui-preview/regresi-62.log · TIMING |
| NFR-09 | Alur utama dapat dijalankan pada browser desktop yang digunakan calon pengguna tanpa elemen terpotong atau tombol tidak dapat diakses. Daftar browser/versi dan ukuran layar disepakati saat evaluasi. (Kompatibilitas) | Perlu validasi | Chrome tanpa jendela, sampel lebar 390, 880, 1024, 1360 dan 1440 piksel. Browser dan perangkat instansi belum diuji. | workflow.cjs · snap |
| NFR-10 | Perubahan status penataan, versi final, keputusan verifikasi dan kebijakan hasil menyimpan pelaku, waktu serta nilai/status sebelum dan sesudah sesuai operasi. (Keterlacakan) | Terimplementasi | Audit menyimpan pelaku, waktu dan perubahan. Hasil dan keputusan terlacak. Waktu entri lama yang tidak tersedia tidak direka. | api.py · audit / 002.sql |
| NFR-11 | Penghitungan menggunakan versi aturan yang tercatat dan menghasilkan keluaran yang sama untuk masukan/versi yang sama; sistem tidak menetapkan isi bukti sebagai sah hanya karena tautan tersedia. (Konsistensi aturan) | Perlu validasi | Uji perhitungan konsisten dan bukti wajib diperiksa manusia. Perlu contoh hitung yang disetujui Biro. | results.py / test_results.py |
| NFR-12 | Aturan penilaian dan indeks sumber chatbot dipisahkan dari tampilan, diberi versi/dokumentasi; perubahan dapat diuji tanpa mengubah sumber historis yang dipakai pada hasil lama. (Pemeliharaan) | Terimplementasi | Riwayat katalog publik berversi tersimpan per perubahan dan periode. Uji sumber lama setelah penarikan serta pergantian tahun simulasi lulus. | catalog_history.py / 002.sql / rules.json |
| NFR-13 | Statistik populer dihitung secara agregat; sistem tidak meminta atau menampilkan identitas maupun riwayat pencarian per orang. Masa simpan log teknis yang mungkin memuat data teknis harus ditetapkan sebelum implementasi. (Privasi pencarian publik) | Terimplementasi | Agregat per dokumen tanpa identitas atau teks. Retensi log akses publik lokal ditetapkan nol hari. Infrastruktur instansi perlu konfirmasi. | app.py / api.py / 002.sql |
| NFR-14 | Berkas draf/revisi hanya dapat diunggah oleh OPD pemilik pengajuan dan diakses Biro yang berwenang; tipe/ukuran berkas divalidasi dan berkas tidak tersedia melalui URL publik langsung. (Keamanan unggahan dokumen) | Terimplementasi | Akses langsung lintas pemilik dan berkas tidak valid ditolak. Pemeriksaan ekstensi, penanda PDF dan 10 MB bersifat dasar. | api.py · upload, pdf |
| NFR-15 | Setiap revisi tersimpan sebagai versi baru; versi/komentar lama tidak ditimpa. Hanya versi yang secara eksplisit disetujui Biro berstatus final dan dapat diunduh/dicetak sebagai final. (Integritas riwayat versi) | Terimplementasi | Versi lama tetap disimpan. Persetujuan final menunjuk satu file tertentu dan memerlukan konfirmasi Biro. | api.py · detail / events |

### Use case

| ID | Kebutuhan dan acuan | Status | Temuan | Kode |
|---|---|---|---|---|
| UC-01 | Masuk ke ruang kerja sesuai peran dan mengakhiri sesi saat keluar. (FR-01) | Terimplementasi | Login, penolakan akun nonaktif dan pencabutan sesi diuji melalui API. | api.py · sesi / main.tsx |
| UC-02 | Membuat register penataan dari bahan yang diterima atau disusun Biro. (FR-02) | Terimplementasi | Uji register internal dengan berkas sah, tidak valid, dan terlalu besar. | api.py · cases / Tracking.tsx |
| UC-03 | Mencatat hasil tahap dan posisi berkas yang diketahui Biro. (FR-03) | Terimplementasi | Uji urutan empat jalur, simpan tanpa maju, serta penghentian dengan riwayat. | api.py · detail / Tracking.tsx |
| UC-04 | Menemukan posisi terakhir dan bukti satu kasus tanpa menanyakan ulang catatan yang sudah tersedia. (FR-04) | Terimplementasi | Filter berada di Tracking.tsx. API detail, urutan event dan isolasi pemilik diuji. | Tracking.tsx · register |
| UC-05 | Menautkan salinan final dengan kasus asal dan menyimpannya pada koleksi internal sebelum publikasi. (FR-05) | Terimplementasi | Uji arsip kasus dan arsip manual, duplikasi dan perubahan publikasi. | api.py · laws / Catalog.tsx |
| UC-06 | Memutakhirkan informasi organisasi dan hubungan OPD dengan UPTD. (FR-06) | Terimplementasi | Uji hubungan induk UPTD, perubahan nama dan pembatasan publikasi. | api.py · profiles / Catalog.tsx |
| UC-07 | Menetapkan informasi mana yang boleh masuk koleksi publik dan pencarian chatbot. (FR-07) | Terimplementasi | Draf yang ditarik tidak muncul di permintaan publik berikutnya. | api.py · profile_rows, laws |
| UC-08 | Mencari profil serta salinan Perda/Pergub yang telah dipublikasikan. (FR-08) | Terimplementasi | Pencarian publik, detail profil yang diperbarui dan sumber PDF ditinjau. Pencabutan diuji melalui API. | Catalog.tsx / search.py |
| UC-09 | Mencari informasi publik menggunakan pertanyaan bahasa natural. (FR-09) | Terimplementasi | Uji 200 pertanyaan baru dan pengulangan setelah koreksi. Akses sumber publik dan penarikan diuji terpisah. | check19.py / audit19/hasil.csv |
| UC-10 | Mengisi pilihan tingkat dan tautan bukti dengan penyimpanan sementara. (FR-10, FR-11) | Terimplementasi | Draf tersimpan setelah muat ulang. Tautan tidak valid ditolak. | Evaluation.tsx · Editor |
| UC-11 | Menyerahkan isian lengkap kepada Biro dan mengunci penyuntingannya. (FR-12) | Terimplementasi | Uji 10 variabel belum bisa dikirim dan 11 lengkap dapat dikirim sekali. | api.py · assessment |
| UC-12 | Memeriksa bukti dan menetapkan setuju atau permintaan perbaikan. (FR-13, FR-14) | Terimplementasi | Simpan pemeriksaan, muat ulang, kembalikan, dan verifikasi diuji. | api.py · assessment / review_notes |
| UC-13 | Memperbaiki isian yang dikembalikan Biro dan menyerahkannya kembali. (FR-15) | Terimplementasi | Uji koreksi akses tautan dan pengiriman ulang tanpa membuka bagian lain. | Evaluation.tsx · riwayat |
| UC-14 | Menghasilkan nilai secara otomatis setelah pemeriksaan manusia, memakai aturan resmi yang telah disepakati. (FR-16, FR-17) | Perlu validasi | Pratinjau internal menampilkan kategori, level dan variabel pembatas. Tunggu pengesahan. | results.py · individual |
| UC-15 | Meninjau hasil satu periode sebelum pengumuman. (FR-18) | Perlu validasi | Peringkat dan hasil seri memakai aturan simulasi. Validasi kasus nyata diperlukan. | results.py · calculate |
| UC-16 | Membuka hasil yang siap diumumkan atau menutup kembali akses OPD. (FR-19) | Terimplementasi | Ditolak tanpa kebijakan, dibuka dan ditutup di pengujian dengan kebijakan simulasi. | api.py · results |
| UC-17 | Membaca pemeringkatan sesuai periode dan kebijakan Biro. (FR-20) | Terimplementasi | Pilihan periode dan pembatasan di server tersedia. Pengujian periode lampau menggunakan salinan simulasi. | Results.tsx / ranking_snapshots |
| UC-18 | Melihat kata kunci atau dokumen yang sering dicari, berdasarkan statistik agregat tanpa identitas pengunjung. (FR-21) | Terimplementasi | Pencarian publik dengan satu hasil peraturan dihitung per permintaan. Klik PDF, akses internal, hasil kosong dan ambigu dikecualikan. Urutan dan penarikan terbitan diuji. | api.py · search, popular / Catalog.tsx |
| UC-19 | Mengirim draf digital penataan kepada Biro untuk diperiksa sebelum dokumen dicetak. (FR-22) | Terimplementasi | Draf awal OPD dan nomor pengajuan diperiksa dalam alur demo. | api.py · cases |
| UC-20 | Memeriksa draf OPD dan memilih meminta perbaikan atau menyetujui sebagai final disertai catatan. (FR-23) | Terimplementasi | Keputusan revisi dan persetujuan versi baru diuji. Catatan kosong ditolak untuk revisi. | Tracking.tsx · Setujui draf |
| UC-21 | Memperbaiki draf berdasarkan catatan Biro dan mengajukan versi terbaru. (FR-24) | Terimplementasi | Uji unggah versi kedua, keputusan, dan riwayat sebelumnya. | api.py · Kirim revisi |
| UC-22 | Menelusuri versi, komentar dan keputusan; mengunduh atau mencetak dokumen setelah final disetujui. (FR-25) | Terimplementasi | Kontrol unduh final hanya setelah persetujuan. Isi PDF dibandingkan dengan berkas masukan dan akses OPD diperiksa. Pencatatan cetak diuji tanpa printer. | Tracking.tsx / api.py · detail, pdf |
