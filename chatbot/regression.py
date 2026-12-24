from pathlib import Path
import sys,csv,collections,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend import chat
p=Path(__file__).resolve().parent/'evaluation'/'independen_v15_200'
rows=[]
for i,(n,y,title) in enumerate([(14,2021,'Perlindungan Konsumen'),(56,2022,'Pasar Rakyat'),(36,2024,'Pengelolaan Sampah'),(75,2023,'Penyelenggaraan Perpustakaan Daerah'),(14,2021,'Organisasi Dinas Perdagangan'),(56,2022,'Perjalanan Dinas'),(38,2025,'Susunan Organisasi dan Tata Kerja Balai Kalibrasi'),(69,2024,'Pelayanan Informasi Publik')],1):
    rows.append(dict(id=i,kind='Perda' if i<5 else 'Pergub',number=str(n),year=y,title=title,pdf=100+i))
for i,(name,address,duty) in enumerate([('Perdagangan','Padang','Pembinaan perdagangan'),('Pendidikan','Padang','Pendidikan menengah'),('Kesehatan','Pariaman','Kesehatan masyarakat'),('Perhubungan','Solok','Transportasi')],11):
    rows.append(dict(id=i,title='Dinas '+name,address=address,duties=duty,basis='Dasar '+chr(i+54),kind='Perangkat daerah'))
for i,(name,address,parent) in enumerate([('Kalibrasi','Agam','Perdagangan'),('Pengawasan Mutu','Solok','Perdagangan'),('Bahasa','Padang','Pendidikan'),('Gizi','Padang','Kesehatan')],15):
    rows.append(dict(id=i,title='Balai '+name,address=address,parent='Dinas '+parent,kind='UPTD'))

if __name__=='__main__':
    with (p/'hasil.csv').open(encoding='utf-8-sig') as f:
        cases=list(csv.DictReader(f,delimiter=';'))
    assert len(cases)==200
    before=after=drop=0
    for case in cases:
        z=chat.respond(case['pertanyaan'],rows)
        assert z['engine']=='Rasa NLU'
        got=','.join(map(str,sorted(i['id'] for i in z['items']))) or z['mode']
        ok=got in case['harapan'].split(';') and case['detail'] in z['message']
        was=int(case['benar_respons'])
        before+=was
        after+=ok
        if was and not ok:
            drop+=1
            print('Regression',case['id'],case['pertanyaan'],got)
        case.update(current=got,ok=int(ok))
    with (p.parent/'regression-audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=cases[0],delimiter=';')
        writer.writeheader()
        writer.writerows(cases)
    print('Regression 200: before',before,'after',after,'drop',drop)
