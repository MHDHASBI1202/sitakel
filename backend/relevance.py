"""Rank only public candidates. Never approximate identifiers."""
import re
from difflib import SequenceMatcher
from functools import lru_cache
from backend.search import words, IGNORE

ALIASES = {
    'disdik':'dinas pendidikan', 'dinkes':'dinas kesehatan',
    'dishut':'dinas kehutanan', 'kesbangpol':'kesatuan bangsa politik',
    'tupoksi':'tugas fungsi', 'sotk':'susunan organisasi tata kerja',
    'tupoksinya':'tugas fungsi', 'opdnya':'opd', 'letaknya':'letak',
    'alamatnya':'alamat', 'profilnya':'profil', 'kantornya':'kantor',
    'induknya':'induk', 'disnaker':'dinas tenaga kerja',
    'dishub':'dinas perhubungan', 'bkd':'badan kepegawaian daerah',
}
FILLER = IGNORE | set("""
minta ingin butuh perlu bisakah bisa berikan tunjukkan dapatkah mendapatkan temukan
pdf salinan kantor lokasi siapa induk instansi perangkat daerah opd daftar dasar hukum nya sebutkan
mau mohon kak min admin ya dong sih deh aja boleh bolehkah bantu bantuan dibantu dibaca baca membaca
semua tersedia lengkap publik akses dibuka buka arsip katalog koleksi dapat dapatkan punya bagi
bagikan unduhkan unduhin unduhan link tautan softcopy file berkas download kirim kasih judul kumpulan
soal membahas urusan terbit diterbitkan terbitan keluaran berkaitan th thn ttg prov pemprov bernomor
cariin dicari dicariin disini sini nggak gak ga regulasi aturan produk serta maupun nama naungan
membawahi menaungi direktori pokok bawah berada dinaungi rujukan dikasih berkasnya dilihat dengan
kalau ke ikut penasaran kira plus yg sudah dipublikasikan nyari namanya kah mendapat untuknya
tersebut gubernur maksud lengkapnya dokumennya filenya caranya saja tolonglah kirimkan lampirkan
unduhannya diminta bantuin buat ingin pengen pingin kepingin lagi sedang aku kami punya apakah
mengenal oleh dari tentang mencari macam daftar seluruh lihatkan apakah tampil namanya tersedia
berjudul perihal mengenai tersedia tercatat menampilkan berbentuk bentuk mengunduh salinannya berupa
silakan dapatkan terbitnya tahunannya dibagikan terima kasih halo permisi hai terimakasih
sekaligus diunduh ditampilkan diberikan dilampirkan dikirimkan kirimkan dicantumkan
tahu mengetahui menanyakan menelusuri melihat mengecek cek perlihatkan tampilkan tunjukin nampilin
berapa kapan diatur tercantum terdapat terdaftar tersedia memperlihatkan
coba cobain bandingkan membandingkan sandingkan bandingin bandingkanlah
pengin dulu dahulu dicarikan dicantumkan disebut disebutkan dimuat termuat
tertuang tercatat mengacu merujuk dimaksud dimintakan dibantuin
silahkan sekiranya barangkali tolonglah mohonkan
tolongin carilah carikanlah perlihatkanlah temukanlah sekalian kepingin
bacakan bukakan bantuannya tunjukkanlah sekedar sekadar bolehkan
""".split())

# Restrict corrections to query operators, never numeric identifiers.
LAW_TERMS = {
    'apbd': 'anggaran pendapatan dan belanja daerah',
    'rtrw': 'rencana tata ruang wilayah',
    'rpjmd': 'rencana pembangunan jangka menengah daerah',
    'rkpd': 'rencana kerja pemerintah daerah',
    'asn': 'aparatur sipil negara',
    'umkm': 'usaha mikro kecil dan menengah',
    'uptd': 'unit pelaksana teknis daerah',
}

def document_terms(parts):
    # Expand both indexed titles and query terms. Never expand identifiers.
    return [term for part in parts for term in LAW_TERMS.get(part,part).split()]

def request_context(phrase):
    '''Normalize surrounding request text without dropping unseen subject words.'''
    phrase=re.sub(r'\b(?:kebetulan|sebetulnya|sebenarnya|ceritanya)\s+(?=(?:sedang |lagi )?(?:butuh|ingin|mau|cari|nyari|perlu))','',phrase)
    phrase=re.sub(r'\b(?:buat|untuk|sebagai)\s+(?:bahan\s+)?(?:seminar|sosialisasi|seminar proposal|kuliah|bimbingan|rapat|penulisan|penelitian|belajar|perbandingan|kegiatan|presentasi|bacaan|tugas|rujukan|arsip pribadi)(?:\s+(?:saya|kami|besok|nanti|kampus|kuliah|kantor))*(?=\s*(?:$|boleh minta\b|bisa minta\b|bisa dibantu\b))','',phrase)
    phrase=re.sub(r'\b(?:tolong|mohon|bisa|boleh)?\s*(?:kasih|kirim|berikan|minta)\s+(?:saya|aku|kami)\s+(?=file|link|pdf|berkas|salinan|tautan|perda|pergub)',' ',phrase)
    phrase=re.sub(r'\b(?:yang )?(?:bisa|dapat|boleh) (?:saya |kami )?(?:baca|unduh|download|lihat|akses|diakses|dibagikan|dikirim|diunduh)\s*$','',phrase)
    return ' '.join(phrase.split())

QUERY_ALIASES = {
    'kirimin':'kirim','kirimkanlah':'kirim','mintain':'minta','carikanin':'carikan',
    'tunjukin':'tunjukkan','nyariin':'cari','gimana':'bagaimana','spt':'seperti',
    'nmr':'nomor','nomer':'nomor','thun':'tahun',

    'disdag':'dinas perdagangan','bwh':'bawah','dmn':'dimana','mna':'mana',
    'utk':'untuk','mhn':'mohon','info':'informasi','gk':'tidak','brp':'berapa',
    'naungin':'menaungi','ngikut':'ikut','nginduk':'menginduk','masuknya':'masuk',
    'ngga':'nggak','udah':'sudah','liat':'lihat','liatin':'lihat','liatkan':'lihat','ngeliat':'lihat','lihatin':'lihat','bagiin':'bagikan','share':'bagikan','list':'daftar',
    'tuh':'itu','pgn':'ingin','jelasin':'jelaskan','indkunya':'induk',
}
OPERATORS = set("""perda pergub regulasi aturan peraturan dokumen tahun
alamat kantor lokasi dimana mana bawah induk dasar fungsi tampilkan
ringkasan berlaku pendapat denda ubah lowongan harga berapa""".split())

@lru_cache(maxsize=512)
def operator_word(word):
    if word in QUERY_ALIASES:
        return QUERY_ALIASES[word]
    if not word.isalpha() or word in OPERATORS or word in FILLER or word in {'tahu','masa','nama','dana','data','akan','tata'}:
        return word
    stem=word.removesuffix('nya')
    if stem in OPERATORS:
        return stem
    candidates=[target for target in OPERATORS if len(stem)>=4 and (
        len(stem)>len(target) and any(stem[:i]+stem[i+1:]==target for i in range(len(stem)))
        or len(stem)<len(target) and any(target[:i]+target[i+1:]==stem for i in range(len(target)))
        or len(stem)==len(target) and any(stem[:i]+stem[i:i+2][::-1]+stem[i+2:]==target for i in range(len(stem)-1)))]
    return candidates[0] if len(candidates)==1 else word

def query_tokens(text):
    """Normalize request phrases only. Never rewrite indexed titles."""
    # Join a separated agency abbreviation only when the full alias is known.
    text=re.sub(r'\bdis\s+([a-z]+)\b',lambda m: 'dis'+m[1] if 'dis'+m[1] in ALIASES else m[0],text.casefold())
    # Collapse an accidental repeated final letter only in known agency aliases.
    seq=tokens(text)
    phrase=' '.join(ALIASES[t[:-1]] if len(t)>4 and t[-1]==t[-2] and t[:-1] in ALIASES
                    else operator_word(t) for t in seq)
    # Strip discourse and document-request wording, never alter numeric identifiers.
    phrase=re.sub(r'\b(?:tu|nih|sih|dong|deh|donk|kak|min|ya|dongg)\b',' ',phrase)
    phrase=re.sub(r'\b(?:untuk|buat|sebagai) (?:bahan )?(?:rapat|seminar|referensi|kajian|rujukan|diskusi|presentasi|tugas kuliah|tugas kampus|tugas sekolah|tugas|penelitian|skripsi|bacaan|belajar)(?: saya| kami)?(?=\s*(?:$|bisa\b|boleh\b|ada\b|soal\b|tentang\b|mengenai\b|terkait\b))','',phrase.strip())
    # Keep the object of a drafting command visible to the service boundary.
    if not re.search(r'\b(?:susun|susunkan|menyusun|tulis|tuliskan|buat|buatkan|bikin|bikinkan|menulis)\s+(?:naskah|teks|rancangan|draf)\b',phrase):
        phrase=re.sub(r'\b(?:versi lengkap|teks lengkap|naskah lengkap|dalam format pdf|format pdf|versi digital)\b','berkas',phrase)
        phrase=re.sub(r'\b(?:sumber|jenis|naskah|nomor seri) (?=perda\b|pergub\b|peraturan\b|regulasi\b)','',phrase)
    phrase=re.sub(r'\b(?:yang )?bahas\b','membahas',phrase)
    phrase=re.sub(r'\b(?:tempatnya|posisi kantor|letak kantor|lokasinya)\b','lokasi',phrase)
    phrase=re.sub(r'\b(?:di bawah naungan|di bawah binaan|di bawah koordinasi|bernaung pada|berinduk pada)\b','bawah',phrase)
    phrase=' '.join(phrase.split())
    if re.search(r'\b(?:regulasi|peraturan|aturan|produk hukum|perda|pergub)\b',phrase):
        phrase=re.sub(r'\b(?:dari |untuk )?(?:dua|kedua|semua) jenis(?:nya)?\s*$','',phrase)
    phrase=re.sub(r'\b(?:bang|pak|mas|mbak)\s+(?=bisa\b|boleh\b|minta\b|tolong\b|bantu\b)','',phrase)
    phrase=re.sub(r'\bberi (?=daftar|salinan|info|alamat)','',phrase)
    phrase=re.sub(r'\b(?:dikirim|dibagi)\s*$','',phrase.strip())
    phrase=re.sub(r'\bjenis apa (?=peraturan|regulasi|aturan|produk hukum)','',phrase)
    phrase=request_context(phrase)
    phrase=re.sub(r'\bpernah (?=terbit\b|diterbitkan\b|dipublikasikan\b)','',phrase)
    # Source wording belongs to the request, but preserve titles like "Sumber Daya Air".
    phrase=re.sub(r'\bsumber(?:nya)?\s+(?=aturan\b|peraturan\b|regulasi\b|produk hukum\b|perda\b|pergub\b|di mana\b|dimana\b)','',phrase)
    phrase=re.sub(r'\b(?:kasih|beri|beritahu)\s+tau\b','',phrase)
    phrase=re.sub(r'\b(?:mau|ingin|pengen|hendak)\s+ke sana\s*$','',phrase.strip())
    # Keep titles such as "Kesehatan Ibu dan Anak" and internal negations intact.
    phrase=re.sub(r'^(?:bu|pak|ibu|bapak|bang|mbak|mas)\s+','',phrase)
    phrase=re.sub(r'\b(?:bu|pak|bang|mbak|mas|ya ibu|ya bapak)$','',phrase).strip()
    phrase=re.sub(r'\b(?:boleh|mau|bisa|ingin|pengen|pingin|pengin) (?:tau|tahu)\b',' ',phrase)
    phrase=re.sub(r'\b(?:tu|tuh)\b(?= (?:dinas|badan|biro|masuk|di|induk|bawah|opd)\b)','itu',phrase)
    if re.search(r'\b(?:punya|tersedia|ada|dapat|bisa)\b',phrase):
        phrase=re.sub(r'\btidak(?= (?:ya|kak|min|dong)\b|$)','',phrase).strip()
    phrase=re.sub(r'\buntuk (?:ta|skripsi|referensi|dibaca|tugas kuliah)\b',' ',phrase)
    phrase=re.sub(r'\b(?:versi pdf|lagi butuh banget|ngapain|banget|pls|plis)\b',' ',phrase)
    phrase=re.sub(r'\bperda sama pergub\b','perda dan pergub',phrase)
    phrase=re.sub(r'\buptd punya (?=dinas|badan|biro)','uptd bawah ',phrase)
    phrase=re.sub(r'\bada tidak\b','ada',phrase)
    # Remove request wording at the edges, preserving terms inside actual titles.
    phrase=re.sub(r'\b(?:induk organisasi|induk kelembagaan) (?=(?:dari |untuk )?(?:uptd|balai|unit)\b)','induk ',phrase)
    phrase=re.sub(r'\b(?:memperoleh|memerlukan|mengakses|membutuhkan|mendownload|mencarikan|menampilkan|meminta|nitip|minta tolong|temuin|dapetin|ngunduh|ngebuka|nyariin|bukain)\b(?=.*\b(?:perda|pergub|dokumen|dinas|uptd|profil|salinan|balai|peraturan)\b)',' ',phrase)
    phrase=re.sub(r'\b(?:nih|dong|ya|deh|sih|kak|min|nggak|gak|ga|enggak|kah|ndak|gitu|aja|tolong|makasih|pls|please|plis|loh|donk)(?:\s+(?:nih|dong|ya|deh|sih|kak|min|makasih|aja|gitu|ga|gak|nggak))*$','',phrase)
    # Preserve explicit document numbers when only the regulation type is unknown.
    phrase=re.sub(r'\b(?:saya |aku )?(?:lupa|tidak ingat) (?:jenis|jenisnya|tipe|tipenya)$','',phrase)
    # Strip only question particles, not a negation inside the search topic.
    phrase=re.sub(r'\b(ada|tersedia|bisa diunduh) (?:atau )?tidak\b',r'\1',phrase)
    phrase=re.sub(r'\b(salinan|dokumen|file|berkas|pdf) resmi\b',r'\1',phrase)
    phrase=re.sub(r'\b(siapa|mana|apa|kapan|dimana|berapa)kah\b',r'\1',phrase)
    phrase=re.sub(r'\b(?:bertanya|menanyakan|tanya|nanya|periksa|memeriksa|cekkan|mengecek|mohonkan|munculkan|tunjukin|tampilin)\b',' ',phrase)
    phrase=' '.join(phrase.split())
    # Only a quantity before a document noun is disposable. Keep ordinals
    # inside the subject, e.g. "Perubahan Kedua atas Perda".
    noun=r'(?:perda|pergub|peraturan|regulasi|aturan|dokumen|produk hukum|berkas|salinan)'
    if not re.search(r'\b'+noun+r'\b',phrase):
        # A profile's legal basis is a field, not part of the agency name.
        phrase=re.sub(r'\b(?:dasar|landasan|payung) hukum(?: pembentukan)?\b','dasar',phrase)
    quantity=r'(?:kedua(?:nya)?|ke dua|dua(?: duanya)?|kedua duanya|2|ke 2)'
    if re.search(r'\b'+noun+r'\b',phrase):
        phrase=re.sub(r'\b(?:secara bersamaan|dalam satu pencarian|sekaligus)\b','',phrase)
        phrase=' '.join(phrase.split())
    def remove_quantity(match):
        before=match.string[:match.start()]
        if re.search(r'\b(?:nomor|no|pasal|perubahan|tahap|bagian|bab|lampiran|perda|pergub)\s+$',before):
            return match.group()
        return ''
    phrase=re.sub(r'\b'+quantity+r'\s+(?:(?:jenis|macam|kategori|bentuk)\s+)?(?='+noun+r'\b)',
                  remove_quantity,phrase)
    if 'perda' in phrase.split() and 'pergub' in phrase.split():
        phrase=re.sub(r'\b(?:dalam|jadi|menjadi) satu (?:daftar|pencarian|tampilan)\b',' ',phrase)
        phrase=re.sub(r'\b(?:baik|antara|beserta|berikut|serta|maupun|sekaligus|keduanya|dua duanya|masing masing|gabungan|(?:secara )?bersamaan|sama sama)\b',' ',phrase)
    phrase=re.sub(r'\b(?:masuk|termasuk|dimuat|tercantum|disebutkan) (?:ke )?(?:dalam )?(?='+noun+r'\b)','',phrase)
    phrase=re.sub(r'\bpada (?=(?:tahun |thn? )?(?:19|20)\d{2}\b)','',phrase)
    if not re.search(r'\b'+noun+r'\b',phrase) and re.search(
            r'\b(?:atasan|induk|membawahi|menaungi|bernaung|dibawahi|dinaungi|bawah|naungan|menginduk|berinduk|atasnya|diatasnya|ikut|pembina|membina)\b',phrase):
        phrase=re.sub(r'\b(?:secara|dalam|dari segi|menurut|berdasarkan|sesuai)\s+(?:(?:struktur|hierarki|hirarki)\s+)?(?:keorganisasian|organisasi|kelembagaan|struktural|administratif|hierarki|hirarki|struktur)\b','',phrase)
        # "organisasi induk" is a role. In "Balai Organisasi", it is a name.
        phrase=re.sub(r'(?<!balai )(?<!biro )\borganisasi (?=induk\b|atasan\b)','',phrase)
        phrase=re.sub(r'\b(?:menjadi|selaku|sebagai|merupakan|bertindak sebagai)\b',' ',phrase)
    if re.search(r'\b'+noun+r'\b',phrase):
        phrase=re.sub(r'\bjenis (?:apa|mana)\s*$','',phrase)
    else:
        phrase=re.sub(r'\b(?:di kota|sebelah|di daerah) mana\b','di mana',phrase)
        phrase=re.sub(r'\b(?:dasar|landasan) pembentukan (?:kantor )?(?=dinas|badan|biro|uptd|balai)','dasar ',phrase)
        phrase=re.sub(r'\b(?:jelaskan|uraikan|jelasin) (?=(?:tugas|fungsi|alamat|profil|lokasi)\b)','',phrase)
    return phrase.split()

def tokens(text):
    text = re.sub(r'\bperaturan\s+gubernur\b','pergub',text.casefold())
    text = re.sub(r'\bperaturan\s+daerah\b','perda',text)
    text = re.sub(r'\bunit pelaksana teknis daerah\b','uptd',text)
    text = re.sub(r'\b(perda|pergub|prda|prgub)(?=\d)', r'\1 ',text)
    text = re.sub(r'\b(no|nomor|th|thn)(?=\d)',r'\1 ',text)
    result=[]
    for term in words(text):
        # Only remove possessive endings from known request/metadata words.
        base=term.removesuffix('nya')
        if base in FILLER or base in {'perda','pergub','induk','profil','tupoksi','bawahan','atasan','dinas','jenis'}:
            term=base
        result.extend(ALIASES.get(term,term).split())
    return result

def identifiers(seq):
    years, numbers = set(), set()
    for t in seq:
        if t.isdigit():
            if len(t)==4 and t.startswith(('19','20')):
                years.add(t)
            else:
                numbers.add(t.lstrip('0') or '0')
    return years,numbers

def keywords(seq, law):
    keep = {'tugas','fungsi','pelayanan','perangkat'} if law else set()
    if not law:
        seq=[w for i,w in enumerate(seq) if not (
            w=='utama' and i and seq[i-1] in {'fungsi','tugas'})]
        # Address wording is not part of an agency name. Keep these words
        # when matching legal titles, e.g. "Kedudukan dan Tata Kerja".
        location = {'berlokasi','beralamat','berkantor','berkedudukan','terletak',
                    'lokasinya','letaknya','letak','alamat','lokasi','kantor'}
        if location.intersection(seq):
            seq=[w for w in seq if w not in location | {'sekarang','saat','ini','kedudukan'}]
    # Preserve substantive phrases such as "Dalam Negeri" and "uji coba".
    if 'coba' in seq and 'uji' in seq:
        keep.add('coba')
    if law:
        seq=document_terms(seq)
        # Verbs introducing a topic are not normally part of the title.
        seq=[w for w in seq if w not in {'memuat','mencakup','menyebut','menyebutkan','berisikan','berisi'}]
        seq=[w for i,w in enumerate(seq) if w!='dalam' or seq[i+1:i+2]==['negeri']]
        # "bidang kehutanan" introduces a topic, "pembentukan bidang"
        # can itself be the subject.
        seq=[w for i,w in enumerate(seq) if not (
            w=='bidang' and i+1<len(seq) and seq[i+1] not in FILLER
            and not (i and seq[i-1]=='pembentukan'))]
    if law and 'dokumen' in seq and 'kelembagaan' in seq and not {'evaluasi','penataan','tentang','mengenai'} & set(seq):
        seq=[word for word in seq if word!='kelembagaan']
    if 'biro' in seq:
        keep.add('hukum')
    if law and 'informasi' in seq and 'publik' in seq:
        keep.update({'informasi','publik'})
    if 'pelayanan' in seq:
        keep.add('publik')
    return list(dict.fromkeys(w for w in seq if w not in {'perda','pergub'}
                and (w not in FILLER or w in keep) and not (law and w.isdigit())))

def relation(seq):
    """Return the lookup direction and the name tokens to match."""
    flags=set(seq)
    if not flags & {'uptd','balai','unit','induk','atasan','menaungi','membawahi','dinaungi','dibawahi','bernaung','naungan','menginduk','berinduk'}:
        return None,seq
    phrase=' '.join(seq)
    markers={'induk','menaungi','membawahi','naungan','dinaungi','dibawahi','bawah',
             'bernaung','berinduk','ikut','membawahkan','naungi','bawahan','atasan',
             'membina','pembina','menginduk','bagian','tergabung','milik','miliknya','masuk','termasuk','atasnya','diatasnya'}
    if 'uptd' in flags and re.search(r'\b(?:di|dalam) (?:lingkungan|lingkup)\b',phrase):
        markers.update({'lingkungan','lingkup'})
    if re.search(r'\b(?:semua|seluruh|daftar) uptd (?:dinas|biro|badan) \w+',phrase):
        markers.update({'semua','seluruh','daftar'})
    if not flags & markers and not re.search(r'\b(dinas|opd|instansi) (mana|apa)\b',phrase):
        return None,seq
    # "Dinas apa yang menaungi X" names a unit. "UPTD apa di bawah
    # Dinas X" names its parent. Do not match a unit title as its parent.
    named_office=re.search(r'\b(?:dinas|badan|biro)\s+(?!mana\b|apa\b|yang\b|siapa\b|induk\b)[a-z]+',phrase)
    wants_parent=(flags & {'induk','atasan','pembina','atasnya','diatasnya'} or
                  re.search(r'\b(?:dinas|opd|instansi|perangkat daerah|badan) (?:mana|apa|siapa|yang)\b',phrase)
                  or not named_office and ('balai' in flags or 'uptd' in flags and
                     not flags & {'daftar','semua','seluruh'}))
    direction='parent' if wants_parent else 'children'
    skip=markers | {'ke','pada','termasuk','unit','masuk','lingkup','lingkungan','sekarang','saat','terkini',
                    'uptd','langsung','berikut','berada','secara','dalam','struktural','administratif','setingkat','satu','tingkat'}
    if direction=='parent':
        skip.update({'dinas','badan','biro'})
    elif named_office:
        skip.add('balai')
    return direction,[w for w in seq if w not in skip]

@lru_cache(maxsize=4096)
def similarity(a,b):
    if a==b:
        return 1.0
    if len(a)==4 and len(b)==5 and a[0]==b[0] and a[-1]==b[-1] and any(b[:i]+b[i+1:]==a for i in range(1,4)):
        return .76
    if len(a)>=6 and b==a+'an':
        return .82
    if min(len(a),len(b))<5 or abs(len(a)-len(b))>1 or not a.isalpha() or not b.isalpha():
        return 0
    if len(a)==len(b):
        diff=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
        if len(diff)==2 and diff[1]==diff[0]+1 and a[diff[0]:diff[1]+1]==b[diff[0]:diff[1]+1][::-1]:
            return .78
    return .78 if SequenceMatcher(None,a,b).ratio()>=.83 else 0

def rank(rows,seq,kinds,profile_only=False,manual=False):
    direction,seq=relation(seq) if not kinds else (None,seq)
    if direction:
        profile_only=True
        if not keywords(seq,False):
            return []
    flags=set(seq)
    years,numbers=identifiers(seq)
    if len(years)>1 or len(numbers)>1:
        return []
    ranked=[]
    queries={True: keywords(seq,True), False:keywords(seq,False)}
    for r in rows:
        law='pdf' in r
        if r.get('public')==0 or (law and profile_only) or (not law and kinds):
            continue
        if law:
            if kinds and r['kind'].casefold() not in kinds:
                continue
            if years and str(r['year']) not in years:
                continue
            if numbers and (str(r['number']).lstrip('0') or '0') not in numbers:
                continue
        elif direction:
            if r['kind']!='UPTD':
                continue
        else:
            if 'uptd' in flags and r['kind']!='UPTD':
                continue
            if flags & {'opd','perangkat'} and not flags & {'induk','uptd','balai'} and r['kind']=='UPTD':
                continue
        query=queries[law]
        title=tokens(r['title'])
        if law:
            title=document_terms(title)
        fields=[(title,1.0),(tokens(r['kind']),.85)]
        if direction:
            title=tokens(r.get('parent') or '') if direction=='children' else title
            fields=[(title,1.0)]
        elif not law and ('uptd' in flags or manual and not profile_only):
            fields.append((tokens(r.get('parent') or ''),.86))
        if not law and manual:
            fields.extend((tokens(r.get(k) or ''),.5) for k in ('address','duties','basis'))
        matches=[max((weight*similarity(term,w) for field,weight in fields for w in field),default=0)
                 for term in query]
        # A nonmatching subject must never collapse to an unrelated document.
        if any(not score for score in matches):
            continue
        score=sum(matches)/max(len(query),1)
        if query and ' '.join(query) in ' '.join(title):
            score+=.2
        if query and set(query)==set(title):
            score+=.3
        ranked.append((score,int(r.get('year') or 0),r['id'],r))
    return [entry[-1] for entry in sorted(ranked,key=lambda x:x[:3],reverse=True)]

