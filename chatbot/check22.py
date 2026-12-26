"""Compare live NLU models with fixed data. Never replace the initial test results."""
import argparse,hashlib,json,os,socket,subprocess,sys,time
import check19 as suite
root=suite.root
out=root/'evaluation/audit22'

def run(model,phase):
    out.mkdir(exist_ok=True)
    suite.out=out
    if phase=='validate':
        suite.validate()
        return
    dev=phase=='dev'
    data=out.parent
    jobs=[]
    if not dev:
        suite.validate()
        jobs.append((out/'soal.csv','uji' if phase=='awal' else phase,out))
    if dev or phase=='replay':
        for archive,source,output in [('audit21','soal','lama21'),('audit20','soal','lama20'),('audit19','soal','lama19'),('audit18','final-baru','lama18'),('audit18','final-lama','lama17')]:
            jobs.append((data/archive/(source+'.csv'),output,data/('audit19' if archive=='audit18' else archive)))
    file=root/f'models/kandidat-{model}.tar.gz'
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    print(model,digest,flush=True)
    if phase=='awal' and (out/f'uji-{model}.csv').exists():
        raise SystemExit('Use --phase replay for subsequent testing.')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        os.environ['SITAKEL_TEST_PORT']=str(sock.getsockname()[1])
    os.environ['SITAKEL_CANDIDATE']=model
    with (root/f'worker-test22-{model}.log').open('w') as log:
        worker=subprocess.Popen([root/'.venv/Scripts/python.exe','worker.py'],cwd=root,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(180):
                if worker.poll()!=None:raise RuntimeError('Worker failed. See worker-test22 log.')
                with socket.socket() as probe:
                    probe.settimeout(.2)
                    if probe.connect_ex(('127.0.0.1',int(os.environ['SITAKEL_TEST_PORT'])))==0:break
                time.sleep(1)
            else:raise RuntimeError('Timeout')
            subprocess.run([sys.executable,'-X','utf8',root/'check.py'],check=True)
            for path,name,catalog in jobs:
                suite.rows=json.loads((catalog/'katalog.json').read_text('utf8'))
                agencies={r['title'] for r in suite.rows if r['kind']=='Perangkat daerah'}
                assert all(r.get('parent') in agencies for r in suite.rows if r['kind']=='UPTD')
                cases=suite.read(path)
                suite.run(cases,name+'-'+model)
                if dev:
                    previous='replay-v21.csv' if name=='lama21' else name+'-v21.csv'
                    prev=suite.read(data/'audit21'/previous)
                    current=suite.read(out/(name+'-'+model+'.csv'))
                    assert len(prev)==len(current)
                    for before,after in zip(prev,current):
                        assert before['pertanyaan']==after['pertanyaan']
                        if after['nlu']=='0' and before['nlu']=='1' or after['benar']=='0' or name=='lama21' and after['nlu']=='0':
                            print('check',after['pertanyaan'],after['prediksi'],after['hasil'],flush=True)
        finally:
            worker.terminate()
            worker.wait()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',choices=['v21','v22'],default='v22')
    parser.add_argument('--phase',choices=['dev','validate','awal','replay'],default='dev')
    args=parser.parse_args()
    run(args.model,args.phase)
