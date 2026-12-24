"""Public catalogue search v3. Index only the live public rows passed by the API."""
import re

IGNORE=set('cari carikan saya tolong apa adakah apakah saja mana di dimana letak bagaimana tentang terkait mengenai yang mengatur ada dan atau untuk dari itu ini nomor no tahun sumbar sumatera barat provinsi informasi berikan tampilkan lihat unduh dokumen peraturan profil alamat tugas fungsi'.split())

def words(value):
    return re.findall(r'[a-z0-9]+',value.casefold())

def find(query,rows):
    from backend.relevance import query_tokens,rank,keywords
    seq=query_tokens(query)
    flags=set(seq)
    kinds=flags & {'perda','pergub'}
    if not kinds and flags & {'regulasi','peraturan','aturan','produk'}:
        kinds={'perda','pergub'}
    if not kinds and not keywords(seq,False) and not flags & {'opd','perangkat','profil'}:
        return []
    profiles=not kinds and bool(flags & {'alamat','profil','tugas','fungsi','induk','opd','perangkat'})
    return rank(rows,seq,kinds,profile_only=profiles,manual=True)
