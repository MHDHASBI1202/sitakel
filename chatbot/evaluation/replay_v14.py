"""Replay V14 via the same Rasa Agent as worker.py, without HTTP."""
from pathlib import Path
import sys,runpy,csv
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base.parent),str(base.parents[1])]
import worker
from backend import chat
from unittest.mock import patch

def run(script,tag):
    with patch.object(sys,'argv',[script,tag]):
        runpy.run_path(str(base/script),run_name='__main__')

for v in ('v14',):
    model=base.parent/'models'/f'kandidat-{v}.tar.gz'
    agent=worker.Agent.load(str(model))
    def parse(q):
        result=worker.loop.run_until_complete(agent.parse_message(q))
        return result['intent']['name'],result['entities']
    with patch.object(chat,'parse',parse):
        for q in ['Di mana alamat rumah kepala Dinas Pariwisata?', 'Pukul berapa jam buka kantor Dinas Perumahan?', 'Kak apa fungsi Dinkes?']:
            print(v,q,parse(q)[0])
        run('compare.py','layanan_'+v)
        if v=='v14':
            for tag in ('cek_v14','lokasi_v14','ulang_uji_v14','ulang_final_v14','kontras_v14','regresi_general_v14'):
                run('compare.py',tag)
            run('riwayat_intent.py',v)


