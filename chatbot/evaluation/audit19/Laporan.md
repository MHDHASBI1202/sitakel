# Evaluasi chatbot SITAKEL · versi 19

**Uji pertama menghasilkan akurasi maksud 94,5% (189/200) dan ketepatan respons 96% (192/200).** Gunakan kedua angka ini saat membahas kinerja pada pertanyaan baru. Setelah delapan kegagalan dipelajari dan aturan aplikasi diperbaiki, 200/200 respons benar pada pengulangan. Akurasi maksud tetap 189/200.

## Pengujian pertama

| Target | Soal | Maksud benar | Jawaban benar |
|---|---:|---:|---:|
| cari_perda | 30 | 29 | 29 |
| cari_pergub | 30 | 30 | 28 |
| cari_regulasi | 25 | 24 | 23 |
| cari_profil | 55 | 53 | 53 |
| luar_domain | 45 | 38 | 44 |
| sapaan | 15 | 15 | 15 |
| Total | 200 | 189 | 192 |

Sebanyak 11 prediksi maksud meleset, termasuk 2 nlu_fallback. Sembilan di antaranya tetap menghasilkan respons benar berkat pemrosesan aplikasi. Enam respons salah meskipun maksud benar. Dua soal salah pada kedua ukuran. [Daftar 17 soal terdampak](kesalahan.csv) menyandingkan hasil awal dan pengulangan.

## Cara pengukuran

- Rasa versi model SITAKEL v19 dilatih dengan 976 contoh unik termasuk 60 tambahan. Model lokal sebelumnya disimpan sebagai kandidat-v18. Pada 200 soal pengembangan versi 18, pengenalan 180 pertanyaan bermaksud tunggal naik dari 167 ke 171 benar. Dua puluh soal lain pada set lama tidak memiliki satu target maksud. Setelah perbaikan, respons benar pada 200/200 dan 262/262 soal lama. Angka ini hanya untuk regresi.
- [Soal dan kunci](soal.csv) dibuat sebelum pengujian dengan model aktif. Pemeriksaan mengabaikan besar huruf, tanda baca, spasi berulang, serta anotasi entitas pelatihan. Tidak ada kecocokan persis di 976 contoh dan arsip CSV/TXT terdahulu yang diperiksa. Kesamaan pola bahasa masih mungkin. Soal sintetis disusun untuk enam maksud, termasuk bahasa informal, salah ketik, rujukan ambigu, pertanyaan internal, data pribadi dan konsultasi hukum. Distribusi tidak mewakili frekuensi pemakaian di kantor.
- [Skrip](../../check19.py) menjalankan worker Rasa lewat HTTP lokal di port uji terpisah. Setiap baris wajib memakai Rasa NLU. nlu_fallback adalah keluaran model yang dihitung salah. Respons dari mesin cadangan karena worker tidak aktif menggagalkan pengujian. Uji menggunakan backend yang sama dengan aplikasi dan [katalog simulasi](katalog.json) berisi delapan peraturan dan delapan profil. Pengujian basis data dan browser dijalankan terpisah.
- Akurasi maksud membandingkan prediksi teratas dengan target. Respons dinilai dengan kecocokan himpunan ID tanpa memperhitungkan urutan, atau kategori respons bila tanpa sumber. Jika kolom detail berisi nilai, teks tersebut juga harus ada di pesan. Skor tidak mengukur kelancaran bahasa atau kebenaran isi hukum.
- [Hasil pertama](hasil.csv) dibekukan. [Pengulangan](replay.csv) dilakukan setelah perbaikan frasa tujuan pencarian, permintaan jenis dokumen, istilah informal, singkatan dinas yang salah ketik dan batas permintaan menyusun naskah. Tidak ada pelatihan ulang dengan soal baru. Untuk mengulang dari folder proyek gunakan `python -X utf8 chatbot/check19.py --replay`. [Identitas file](versi.json) mencatat SHA-256 model, data latih, hasil dan kode akhir. Kode akhir telah mengalami koreksi sehingga skor uji awal tidak diharapkan identik saat pengulangan.
- Prioritas berikutnya adalah pengujian dengan pertanyaan pengguna yang belum pernah dipakai. Khusus luar cakupan, 38 dari 45 maksud dikenali benar. Jaga pemisahan permintaan mencari dokumen dan meminta nasihat atau tindakan administratif.

## Riwayat sumber dan privasi

Setiap awal aplikasi dan perubahan profil atau arsip melalui Biro memeriksa katalog publik. Tabel internal catalog_history menyimpan tahun, versi, sidik isi, waktu dan salinan metadata hanya saat keadaan terakhir berbeda atau periode baru dimulai. Tidak ada salinan PDF tambahan. Konten historis tidak disajikan lewat endpoint publik. Pencarian membaca tabel aktif dan otomatis mengecualikan dokumen yang ditarik. Uji PostgreSQL sementara membuktikan pencarian pada versi lama masih menemukan sumber, sedangkan pencarian aktif tidak. Riwayat dimulai saat aplikasi yang diperbarui dijalankan.

Konfigurasi lokal melalui app.py menerapkan retensi nol hari untuk log akses HTTP publik dan keluaran worker produksi. Aplikasi tidak menyimpan teks pencarian per pengunjung. Tabel hits hanya memuat kategori, ID dokumen dan jumlah kumulatif. Riwayat versi katalog dan audit perubahan oleh petugas terpisah dari statistik. Pengaturan ini tidak menghapus log lama dan tidak mengatur log sistem operasi, proxy atau infrastruktur instansi. Sebelum produksi, konfirmasikan kebijakan infrastruktur dan masa simpan agregat kepada pengelola.
