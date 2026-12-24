"""Replay pre-v7 questions against the running parser, without application rules."""
import csv
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[1]))
from backend.chat import parse

if sys.argv[1:] not in (['v6'], ['v7'], ['v8'], ['v9'], ['v10'], ['v11'], ['v12'], ['v13'], ['v14'], ['v15']):
    raise SystemExit('Pilih v6, v7, v8, v9, v10, v11, v12, v13, v14 atau v15 sesuai model aktif.')
rows = []
for name in ('holdout','challenge','baru-v3','akhir','validasi','relasi','cek_baru',
             'konteks','bahasa','maksud','validasi_nlu','cakupan','uji_akhir',
             'maksud_v6','konfirmasi_v6'):
    for line in (root / (name+'.txt')).read_text(encoding='utf8').splitlines():
        if not line.strip():
            continue
        if '|' not in line:
            target = line.strip()
            continue
        question = line.split('|')[1]
        intent, _ = parse(question)
        if not intent:
            raise SystemExit('Layanan belum siap')
        rows.append((name,question,target,intent,int(intent==target)))
assert len(rows)==724
with (root / ('riwayat-'+sys.argv[1]+'.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
    output=csv.writer(stream,delimiter=';')
    output.writerow(['paket','pertanyaan','target','prediksi','tepat'])
    output.writerows(rows)
for label in sorted(set(r[2] for r in rows)) + ['total']:
    group = [r for r in rows if label in (r[2],'total')]
    print(label,sum(r[4] for r in group),len(group))






