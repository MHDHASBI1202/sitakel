# Rancangan basis data SITAKEL untuk Iterasi 2

Aplikasi Flask memakai PostgreSQL. GitHub Pages menjalankan simulasi lokal dengan localStorage dan IndexedDB. Data simulasi tidak dikirim ke PostgreSQL. Jangan memasukkan dokumen instansi asli ke demo.

## Relasi operasional

Diagram memperlihatkan relasi utama. FK berarti kunci asing yang sudah diterapkan. Dua tabel terakhir pada diagram kedua masih berupa usulan. Definisi aktif ada di 001.sql, 002.sql dan backend/api.py.

```mermaid
erDiagram
    users ||--o{ sessions : login
    users ||--o{ cases : mengajukan
    cases ||--o{ events : perkembangan
    users ||--o{ events : mencatat
    files o|--o{ events : draf_dan_lampiran
    files o|--o{ cases : draf_disetujui_dan_hasil
    cases o|--o| laws : diarsipkan
    files o|--o{ laws : dokumen
    profiles o|--o{ profiles : induk_UPTD
    users {
      text login PK
      text org
      text role
      boolean active
    }
    cases {
      int id PK
      text owner FK
      text status
      text flow
      int step
      int rev
      int approved FK
      int result FK
    }
    events {
      int id PK
      int cid FK
      text actor FK
      text action
      timestamptz recorded_at
    }
    laws {
      int id PK
      int cid FK
      text kind
      text number
      int year
      int public
    }
    profiles {
      int id PK
      int parent_id FK
      text title
      text kind
      int public
    }
```

- Penataan menyimpan satu pengajuan di cases. events merekam urutan tindakan. Tahap instansi eksternal dicatat Biro. Dokumen hasil dan draf disetujui memiliki rujukan terpisah.
- Arsip manual dapat memiliki cid kosong. Satu pengajuan hanya dapat mempunyai satu arsip dengan cid yang sama. Kombinasi jenis, nomor dan tahun unik.
- Menu Data Kelembagaan menyatukan akses. Profil dan peraturan tetap terpisah karena identitas, versi, dan aturan publikasinya berbeda. Aplikasi memvalidasi jenis induk dan publikasi UPTD.
- catalog_history menyimpan versi katalog. hits mencatat frekuensi akses. audit memuat jejak perubahan. announcements dan ranking_snapshots mengatur akses hasil per tahun.

## Evaluasi dan verifikasi tim

```mermaid
erDiagram
    users ||--o{ assessments : mengisi
    assessments ||..o| review_notes : draf_aktif
    users ||--o{ review_notes : menyimpan
    assessments ||..o{ decisions : riwayat
    assessments ||--o{ team_assignments : usulan_penugasan
    users ||--o{ team_assignments : pemeriksa
    team_assignments ||--o{ variable_reviews : pemeriksaan
    decisions ||--o{ variable_reviews : pengiriman
    assessments {
      text owner PK,FK
      int year PK
      int rev
      text status
      text answers
    }
    review_notes {
      text owner PK,FK
      int year PK
      int rev
      text reviewer FK
      jsonb notes
    }
    decisions {
      int id PK
      text owner
      int year
      text status
      text answers
    }
    team_assignments {
      text owner PK,FK
      int year PK,FK
      text reviewer PK,FK
      text assigned_by FK
      timestamptz ended_at
    }
    variable_reviews {
      bigint id PK
      int submission_id FK
      smallint variable_no
      int assessment_rev
      text reviewer FK
      text outcome
      text note
    }
```

### Kondisi saat ini

Satu akun OPD memiliki satu asesmen per tahun. answers menyimpan larik JSON dalam kolom teks untuk 11 variabel. Bukti evaluasi berupa tautan. Relasi logis ke review_notes dan decisions memakai owner dan year. Draf tim hanya digunakan jika rev cocok. OPD menerima catatan koreksi setelah Biro mengembalikan penilaian. Seluruh variabel harus diperiksa sebelum verifikasi akhir.

### Rancangan lanjutan

[SQL rancangan](iterasi2-draft.sql) belum dijalankan saat aplikasi mulai. Gunakan hanya pada salinan pengujian dengan skema aktif lengkap. Dua tabel tambahan memisahkan penugasan dari riwayat tindakan. latest_variable_reviews memilih tindakan terakhir per pengiriman, variabel, dan pemeriksa. Tanpa catatan atau bila tindakan terakhir dibatalkan, variabel belum diperiksa.

1. Sebelum menulis, layanan harus memeriksa akun Biro aktif, penugasan belum berakhir, status pengiriman Menunggu verifikasi dan rev saat ini. Kunci baris asesmen selama transaksi. FK saja tidak memeriksa seluruh aturan ini.
2. Hubungkan pemeriksaan ke decisions.id saat OPD mengirim atau mengirim ulang. Jangan mengaitkan pemeriksaan lama dengan bukti yang berubah. Simpan koreksi dengan alasan dan pertahankan catatan sebelumnya.
3. Tampilkan draf hanya kepada tim yang berwenang. OPD melihat keputusan yang telah dikirim. Pengunjung tidak memiliki akses evaluasi internal.
4. Sebelum migrasi, konfirmasikan apakah pemeriksa memakai akun individual, pembagian tugas per OPD atau per variabel, dan siapa yang menetapkan keputusan akhir saat hasil berbeda. Hindari menentukan kuorum tanpa kesepakatan.
5. Uji migrasi pada salinan cadangan. Cocokkan jumlah asesmen, keputusan, dan status sebelum dan sesudah. Jangan mengarang identitas pemeriksa untuk data lama. Pertahankan review_notes selama transisi.

Akun saat ini terkait instansi melalui nama organisasi. Bila beberapa operator mewakili OPD yang sama, pertimbangkan identitas OPD berbasis profiles.id setelah memeriksa duplikasi dan kecocokan data lama.
