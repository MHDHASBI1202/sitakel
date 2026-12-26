"""Compare live NLU models with fixed data. Never replace the initial test results."""
import argparse,hashlib,json,os,socket,subprocess,sys,time
import check19 as suite
root=suite.root
out=root/'evaluation/audit20'

def run(model,phase):
    suite.out=out
    if phase=='validate':
        suite.validate()
        return
    dev=phase=='dev'
    data=out.parent
    if dev:
        jobs=[(data/'audit19/soal.csv','lama19'),(data/'audit18/final-baru.csv','lama18'),
              (data/'audit18/final-lama.csv','lama17')]
        suite.rows=json.loads((data/'audit19/katalog.json').read_text('utf8'))
    else:
        suite.validate()
        suite.rows=json.loads((out/'katalog.json').read_text('utf8'))
        jobs=[(out/'soal.csv',phase)]
    file=root/f'models/kandidat-{model}.tar.gz'
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    print(model,digest,flush=True)
    if phase=='awal' and (out/f'awal-{model}.csv').exists():
        raise SystemExit('Use --phase replay for subsequent testing.')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        os.environ['SITAKEL_TEST_PORT']=str(sock.getsockname()[1])
    os.environ['SITAKEL_CANDIDATE']=model
    with (root/f'worker-test20-{model}.log').open('w') as log:
        worker=subprocess.Popen([root/'.venv/Scripts/python.exe','worker.py'],cwd=root,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(180):
                if worker.poll()!=None:raise RuntimeError('Worker failed. See worker-test20 log.')
                with socket.socket() as probe:
                    probe.settimeout(.2)
                    if probe.connect_ex(('127.0.0.1',int(os.environ['SITAKEL_TEST_PORT'])))==0:break
                time.sleep(1)
            else:raise RuntimeError('Timeout')
            subprocess.run([sys.executable,'-X','utf8',root/'check.py'],check=True)
            for path,name in jobs:
                cases=suite.read(path)
                suite.run(cases,name+'-'+model)
                if phase=='replay':
                    suite.rows=json.loads((data/'audit19/katalog.json').read_text('utf8'))
                    for archive,source,output in [('audit19','soal','lama19'),('audit18','final-baru','lama18'),('audit18','final-lama','lama17')]:
                        suite.run(suite.read(data/archive/(source+'.csv')),output+'-'+model)
                if name=='lama19':
                    prev=suite.read(data/'audit19/hasil.csv')
                    current=suite.read(out/(name+'-'+model+'.csv'))
                    for before,after in zip(prev,current):
                        assert before['pertanyaan']==after['pertanyaan']
                        if after['nlu']=='0':print('still' if before['nlu']=='0' else 'drop',after['pertanyaan'],after['prediksi'],flush=True)
        finally:
            worker.terminate()
            worker.wait()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',choices=['v19','v20'],default='v20')
    parser.add_argument('--phase',choices=['dev','validate','awal','replay'],default='dev')
    args=parser.parse_args()
    run(args.model,args.phase)
