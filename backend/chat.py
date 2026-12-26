import json
import os
from http.client import HTTPConnection, HTTPException
from backend.relevance import rank,query_tokens,keywords,identifiers,relation

HELP='Saya bisa mencari Perda, Pergub, atau profil perangkat daerah dan UPTD. Coba “Pergub nomor 101 tahun 2026” atau “Di mana alamat Dinas Kehutanan?”'
OUTSIDE="Saya hanya bisa mencari peraturan dan profil publik. Saya tidak dapat menafsirkan hukum, mengakses data pribadi atau mengurus layanan internal."
RESTRICTED=set("konsultasi sah pasal melanggar gugat menggugat tafsir tafsirkan berlaku rekomendasi pendapat saran internal pengajuan peringkat skor draf draft pribadi rahasia sanksi usulan bertentangan login sandi password akun hukuman denda legal nip nik gaji membatalkan dicabut nasihat menafsirkan ringkas rangkum hp whatsapp progres proseskan hapus revisi unggah ubah edit".split())

CHANGES=set('pindahkan pindahin memindahkan dipindahkan jadikan ganti gantikan diganti mengganti mengubah diubah ubahin hapuskan reset perbarui alihkan dialihkan tambahkan sunting koreksi'.split())
OBJECTS=set('induk naungan profil uptd balai instansi data akun operator password sandi dokumen'.split())

def restricted(seq, law_request):
    flags=set(seq)
    phrase=' '.join(seq)
    if not law_request and (flags & {'beasiswa','bansos','tilang','paspor','lowongan','cuaca','ramalan','tiket','ktp','sim'} or
            flags & {'izin','perizinan','surat','pajak'} and flags & {'ajukan','mengajukan','bantu','urus','mengurus','buatkan','syarat','daftar','permohonan'}):
        return True
    # 'Daftar UPTD ... Dinas Tenaga Kerja' requests a list, not an application.
    employment=flags & {'pegawai','karyawan','staf','staff','honorer','asn'} or (
        'kerja' in flags and ('daftar kerja' in phrase or 'mendaftar kerja' in phrase
        or flags & {'lamar','melamar','ngelamar','lowongan','lamaran','diterima'}))
    if not law_request and employment and (
        flags & {'mendaftar','daftar','daftarnya','daftarin','lamar','ngelamar','melamar','lamaran'}
        or flags & {'jadi','menjadi'} and flags & {'cara','caranya','syarat','syaratnya','ingin','mau'}):
        return True
    if any(s in phrase for s in ('tempat tinggal','alamat pribadi','alamat rumah','rumahnya','kediaman','domisili','tinggalnya','tinggal di mana','tinggal dimana')) and flags & {
        'pegawai','staf','petugas','karyawan','pejabat','kadis','kepala','pimpinan','direktur','asn'
    }:
        return True
    if law_request and {'perda','pergub'} <= flags and flags & {
        'menggugurkan','gugur','mengalahkan','menggantikan','mengesampingkan',
        'mencabut','membatalkan','dibatalkan','meniadakan','konflik','batal','tergantikan','menghapuskan'
    }:
        return True
    if law_request and flags & {'gugur','hangus','tergantikan'} and flags & {'otomatis','apakah','setelah','sejak','kalau','sudah'}:
        return True
    if not law_request and flags & {'warung','hotel','restoran','kafe','penginapan','kuliner','kedai','minimarket','atm','halte','apotek','toko'} and flags & {'dekat','deket','sekitar','terdekat','sebelah','samping','seberang','depan','belakang'}:
        return True
    if any(s in phrase for s in ('jam buka','jam kerja','jam pelayanan','jam layanan',
                                 'jam operasional','jam tutup','jam istirahat','jadwal layanan',
                                 'jadwal pelayanan','jam berapa','pukul berapa','masih melayani')):
        # A document titled 'Jam Kerja' is distinct from an opening-hours query.
        wants_document=flags & {'cari','carikan','minta','unduh','tampilkan','dokumen','salinan','pdf',
                                'berkas','file','kirim','naskah','tautan','link','download','baca','membaca','sumber','butuh','arsip','ada','tersedia'}
        if not (law_request and wants_document and not flags & {'berapa','kapan','pukul','sampai','menurut','mulai','tutup','batas'}):
            return True
    if flags & {'ponsel','seluler','handphone','kontak','wa'} and flags & {'pegawai','staf','petugas','pejabat','kepala','asn','pribadi'}:
        return True
    if any(x in phrase for x in ('analisis dampak','analisa dampak','apa dampak','jelaskan makna','boleh tidak','apakah boleh','diperbolehkan menurut','apa konsekuensi')):
        return True
    if flags & {'ringkasan','menjelaskan','jelaskan','simpulkan','simpulan','patuh','ngikutin','mengikat','mengabaikan'} and law_request:
        return True
    if law_request and 'pendapat' in flags and 'hukum' in flags:
        return True
    if not law_request and (flags & {'usulanku','usulannya','pengajuanku','gerimis','pesawat','ongkos','protes','protesnya','hujan','prakiraan','ramalan','cuaca','lowongan','loker','rekrutmen'} or
        flags & {'jam','pukul','jadwal','sabtu','minggu'} and flags & {'buka','tutup','bukaa','beroperasi'}):
        return True
    penalties={'denda','sanksi','hukuman','penalti','pidana'}
    if flags & (penalties | {w+'nya' for w in penalties} | {'didenda','didendanya'}):
        # A regulation title may mention a sanction. Preserve other restrictions.
        document = law_request and flags & {
            'cari','carikan','unduh','minta','tampilkan','salinan','pdf','dokumen','berkas','tautan','download'
        } and flags & {'tentang','terkait','mengenai','soal','membahas'}
        if not document or flags & {'berapa','berapakah','besaran','nominal','kena','didenda','menurut','rupiah','apa','bagaimana'}:
            return True
        flags -= penalties
    if 'konflik hukum' in ' '.join(seq) and {'perda','pergub'} <= flags:
        return True
    if flags & {'surat','memo','pidato','naskah','teks','rancangan','proposal'} and flags & {
        'susun','susunkan','menyusun','tulis','tuliskan','menulis','buat','buatkan','bikin','bikinkan'
    }:
        return True
    if flags & CHANGES and flags & (OBJECTS | {'unit','nama','alamat','dinas','biro','badan'}):
        return True
    if flags & {'pasalnya','ayat','ayatnya','penafsiran','tafsirkan','bunyi','kutip','kutipkan','kutipan'}:
        return True
    if flags & {'melamar','lowongan','rekrutmen','magang','cpns','pendaftaran','pelamar'} and not law_request:
        return True
    if flags & RESTRICTED:
        return True
    if flags & {'penilaian','evaluasi','kematangan','nilai','status','verifikasi','tracking'} and not law_request:
        return True
    return any(s in phrase for s in ('nomor telepon','alamat rumah','isi dari','arti dari','jelaskan isi','bukti dukung','buatkan','tolong buat','bikin surat','riwayat perubahan','apa akibat','analisis hukum'))

def parse(q):
    # A local connection should be fast. Give inference its own, longer timeout.
    conn=HTTPConnection('127.0.0.1',int(os.getenv('SITAKEL_TEST_PORT','5056')),timeout=0.3)
    try:
        conn.connect()
        conn.sock.settimeout(4)
        conn.request('POST','/parse',json.dumps({'text':q}).encode(),{'Content-Type':'application/json'})
        with conn.getresponse() as response:
            if response.status!=200:
                return None,[]
            parsed=json.load(response)
        return parsed['intent']['name'],parsed['entities']
    except (OSError,HTTPException,ValueError,KeyError,TypeError):
        return None,[]
    finally:
        conn.close()

def respond(q,rows):
    intent,entities=parse(q)
    engine='Rasa NLU' if intent else 'Pencarian cadangan'
    def result(message,items=None,mode='sumber'):
        return dict(message=message,items=items or [],engine=engine,mode=mode)
    seq=query_tokens(q)
    flags=set(seq)
    kinds=flags & {'perda','pergub'}
    if not kinds and (flags & {'regulasi','aturan','peraturan','ketentuan'} or 'hukum' in flags and flags & {'produk','dokumen'} or 'dokumen' in flags and flags & {'kelembagaan','tahun'}):
        kinds={'perda','pergub'}
    profile=flags & {'dinas','biro','badan','uptd','profil','alamat','tugas','fungsi','opd','balai','induk','atasan','perangkat','kesatuan','kantor'}
    if not kinds and not profile and flags & {'chatbot','asisten'} and flags & {'panduan','petunjuk','bantuan','cara'} and not flags & {'pegawai','pribadi','tarif','harga','biaya'}:
        return result(HELP,mode='sapaan')
    if not kinds and (flags & {'kepala','pimpinan','pejabat'} or
                      'atasan' in flags and (flags & {'pegawai','staf','orang','pns','asn'} or 'atasan saya' in ' '.join(seq))):
        return result('Saya dapat mencari perangkat daerah induk UPTD, tetapi tidak menyediakan identitas atasan atau pejabat.',mode='luar_domain')
    # A public document request needs an explicit lookup verb and subject
    # before it can override an ambiguous NLU classification.
    lookup=bool(kinds and flags & {'cari','carikan','dicarikan','mencari','unduh','tampilkan','salinan','pdf','berkas','dokumen','minta'}
                and flags & {'soal','tentang','terkait','mengenai','membahas'}
                and keywords(seq,True))
    public_topic=kinds and flags & {'penilaian','kematangan','evaluasi'} and flags & {'tentang','terkait','mengenai','membahas'}
    direction,subject=relation(seq) if not kinds else (None,seq)
    # Only recover a misclassified public parent lookup when the requested
    # unit really exists in the public catalogue and no restriction applies.
    parent_lookup=(direction=='parent' and flags & {'siapa','sebutkan','apa','tampilkan','lihat','cari','mana'}
                   and not flags & {'pegawai','staf','orang','identitas','atasan','nomor','telepon','email'})
    if restricted(seq, bool(kinds)):
        return result(OUTSIDE,mode='luar_domain')
    # No conversational memory: ask for a missing reference instead of guessing.
    years,numbers=identifiers(seq)
    reference=flags & {'tadi','kemarin','barusan','lupa','satunya','tersebut','sebelumnya','ingat'}
    generic={'balai','badan','dinas','biro','uptd','unit','opd','instansi','perangkat','daerah',
             'salah','satu','sebenarnya','sekarang','saat','atasan','pembentukan','mana','bagian','bawah','masuk','termasuk'}
    incomplete=profile and not kinds and not (set(keywords(subject,False))-generic) and (
        direction or flags & {'alamat','tugas','fungsi','dasar','kantor','induk','lokasi','bawah','itu','ini'})
    named=any(r.get('public')!=0 and r['title'].casefold() in q.casefold() for r in rows)
    if incomplete or (profile and not kinds and reference and not named):
        return result('Nama instansi atau UPTD yang mana? Sertakan nama unit dan informasi yang dicari.',mode='klarifikasi')
    if kinds and ((reference and not (named or (numbers and years))) or 'satu lagi' in ' '.join(seq) or
                  ('itu' in flags and not numbers and not years and not keywords(seq,True))):
        return result('Bisa sebutkan jenis peraturan, nomor dan tahun, atau kata kunci judulnya?',mode='klarifikasi')
    if not kinds and not profile:
        if flags & {'tarif','harga','jadwal','bayar','biaya','siaran','tiket'}:
            return result(OUTSIDE,mode='luar_domain')
        topics={w for r in rows if 'pdf' not in r and r.get('public')!=0 for w in r['title'].lower().split()
                if len(w)>4 and w not in {'informasi','publik','provinsi','daerah'}}
        if (reference or flags & {'itu','link','tautan','berkas','file','nomor','lengkap','bawah'} or
            numbers or years or flags & topics or 'yang di' in ' '.join(seq) or 'yang baru' in ' '.join(seq)):
            return result('Maksudnya peraturan atau profil instansi? Sebutkan judul, nomor dan tahun, atau nama instansinya.',mode='klarifikasi')
    if intent=='luar_domain' and not (public_topic or lookup or parent_lookup or
            kinds and keywords(seq,True) and flags & {'tentang','soal','terkait','mengenai'}):
        return result(OUTSIDE,mode='luar_domain')
    if not kinds and not profile and intent!='cari_profil':
        if (intent=='sapaan' or flags & {'halo','hai','salam','permisi','bantuan','makasih','terima'}) and not (flags & {'berapa','tarif','harga','jadwal','cuaca','bayar','biaya'}):
            return result(HELP,mode='sapaan')
        return result(OUTSIDE,mode='luar_domain')
    if kinds and any(len(group)>1 for group in identifiers(seq)):
        return result('Sebutkan satu nomor atau satu tahun dalam setiap pencarian.',mode='klarifikasi')
    if not kinds and not keywords(seq,False) and (flags & {'alamat','tugas','fungsi','induk'} or not flags & {'profil','opd','perangkat'}):
        return result('Sebutkan nama perangkat daerah atau UPTD yang ingin dicari.',mode='klarifikasi')
    if direction and not keywords(subject,False):
        return result('Sebutkan nama UPTD atau perangkat daerah yang dimaksud.',mode='klarifikasi')
    found=rank(rows,seq,kinds,profile_only=not kinds)
    if not found and intent=='luar_domain' and parent_lookup:
        return result(OUTSIDE,mode='luar_domain')
    if not found:
        return result('Tidak ditemukan di katalog publik. Periksa nomor, tahun, atau ejaan nama instansi.',mode='kosong')
    if direction:
        lines=[r['title']+' — '+('Induk: '+r['parent'] if r.get('parent') else 'Induk belum tersedia') for r in found[:5]]
        if len(found)>5:
            lines.append(f'Menampilkan 5 dari {len(found)} UPTD. Persempit nama unit atau induk.')
        return result('\n'.join(lines),found[:5])
    if len(found)==1 and not kinds:
        r=found[0]
        key=next((v for k,v in [('induk','parent'),('alamat','address'),('tugas','duties'),('fungsi','duties'),('dasar','basis')] if k in flags),'address')
        return result(r['title']+' — '+(r.get(key) or 'Keterangan belum tersedia pada profil.'),found)
    return result(f'Ditemukan {len(found)} sumber publik.'+(' Berikut lima teratas. Tambahkan kata kunci untuk mempersempit hasil.' if len(found)>5 else ''),found[:5])
