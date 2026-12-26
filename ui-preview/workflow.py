"""Disposable loopback PostgreSQL and Flask instance for workflow UI smoke tests."""
import os,sys,threading,socket,subprocess,tempfile,logging,secrets
from pathlib import Path
from io import BytesIO
here=Path(__file__).resolve().parent
root=here.parent
sys.path[:0]=[str(root),str(root/'.packages')]
from database import local
from werkzeug.serving import make_server
logging.getLogger('werkzeug').setLevel(logging.ERROR)
with tempfile.TemporaryDirectory(prefix='sitakel-check-') as temp:
    local.data=Path(temp)/'pg'
    local.password=Path(temp)/'key'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        local.port=sock.getsockname()[1]
    os.environ['DATABASE_URL']=local.local_url()
    try:
        from backend.api import app,engine,text,generate_password_hash,flows
        app.secret_key=secrets.token_bytes(32)
        pwd=secrets.token_hex(16)
        with engine.begin() as con:
            for name,org in [('opd','Dinas Kehutanan'),('biro','Biro Organisasi'),('lain','Dinas Pendidikan')]:
                con.execute(text('INSERT INTO users VALUES (:l,:p,:o,:r)'),dict(l=name,p=generate_password_hash(pwd),o=org,r='biro' if name=='biro' else 'opd'))
        import time
        @app.after_request
        def timings(response):
            from flask import request
            if response.status_code==200 and request.endpoint in ('search','assessment','results'):
                from flask import g
                g.timing_label=request.form.get('action') or request.path
            return response
        @app.teardown_request
        def report_time(exc):
            from flask import g
            if not exc and hasattr(g,'timing_label'):
                print('TIMING',g.timing_label,round((time.perf_counter()-g.started)*1000,2))
        def login(name):
            c=app.test_client()
            assert c.post('/api/masuk',data=dict(login=name,password=pwd,csrf=c.get('/api/session').json['csrf'])).status_code==200
            return c
        def post(c,url,**data):
            data['csrf']=c.get('/api/session').json['csrf']
            r=c.post('/api/'+url,data=data)
            assert r.status_code==200,(url,r.json)
            return r.json
        def pdf():return (BytesIO(b'%PDF-1.4\n%%EOF'),'contoh.pdf')
        o,b,other=map(login,['opd','biro','lain'])
        assert other.get('/api/evaluasi/opd').status_code==403
        for kind,options in flows.items():
            for flow,stages in options.items():
                cid=post(o,'penataan',kind=kind,title='Usulan '+flow,summary='Contoh uji',pdf=pdf())['id']
                path='penataan/'+str(cid)
                assert other.get('/api/'+path).status_code==403
                post(b,path,rev=0,action='Setujui draf',flow=flow,confirmed='yes')
                today=b.get('/api/session').json['today']
                post(b,path,rev=1,action='Catat pencetakan',day=today)
                for j,x in enumerate(stages):
                    data=dict(rev=2+j,action='Simpan perkembangan',stage=x,day=today,note='Uji '+x)
                    wrong=dict(data,stage=stages[(j+1)%len(stages)],csrf=b.get('/api/session').json['csrf'])
                    assert b.post('/api/'+path,data=wrong).status_code==409
                    if j==len(stages)-1:
                        assert b.post('/api/'+path,data={**data,'csrf':b.get('/api/session').json['csrf']}).status_code==400
                        data['pdf']=pdf()
                    post(b,path,**data)
                assert b.get('/api/'+path).json['c']['status']=='Selesai'
                d=o.get('/api/'+path).json
                assert not d['stages'] and not d['c']['flow'] and len(d['events'])==2 and d['c']['status']=='Draf disetujui'
        guest=app.test_client()
        assert guest.get('/api/penataan').status_code==403
        assert guest.get('/api/results').status_code==403
        def reject(c,path,code,**data):
            data['csrf']=c.get('/api/session').json['csrf']
            r=c.post('/api/'+path,data=data)
            assert r.status_code==code,(path,r.status_code,r.json)
        reject(o,'evaluasi/opd',400,action='Kirim penilaian',rev=0,level0='2')
        reject(o,'evaluasi/opd',400,action='Simpan draf',rev=0,level0='2',link0='https://bad url')
        assert o.get('/api/evaluasi/opd').json['rev']==0
        from unittest.mock import patch
        from sqlalchemy.exc import SQLAlchemyError
        csrf=o.get('/api/session').json['csrf']
        with patch('backend.api.Session.commit',side_effect=SQLAlchemyError('simulated')):
            failed=o.post('/api/evaluasi/opd',data={'csrf':csrf,'action':'Simpan draf','rev':0,'level0':'2'})
            assert failed.status_code==503 and 'Periksa' in failed.json['error']
        assert o.get('/api/evaluasi/opd').json['rev']==0
        print('API OK: simulated failed commit, no false success, previous revision preserved')
        case=dict(kind='Perangkat daerah',title='Internal',owner='opd',summary='Test')
        reject(b,'penataan',400,**case,pdf=(BytesIO(b'bad'),'bad.pdf'))
        reject(b,'penataan',400,**case,pdf=(BytesIO(b'%PDF-'+b'x'*(10*1024*1024)+b'%%EOF'),'large.pdf'))
        assert len(b.get('/api/penataan').json['rows'])==4
        internal=post(b,'penataan',**case,pdf=pdf(),extra=pdf())['id']
        detail='penataan/'+str(internal)
        ev=b.get('/api/'+detail).json['events'][0]
        assert ev['recorded'] and ev['sender']=='Biro Organisasi' and ev['extra']
        for f in (ev['pdf'],ev['extra']):
            assert guest.get('/pdf/'+str(f)).status_code==403 and other.get('/pdf/'+str(f)).status_code==403
        reject(b,detail,400,action='Setujui draf',flow='Penyusunan Perda/Pergub',rev=0)
        reject(b,detail,400,action='Minta perbaikan',rev=0,note='')
        assert o.get('/api/'+detail).status_code==403
        assert all(x['id']!=internal for x in o.get('/api/penataan').json['rows'])
        assert o.get('/pdf/'+str(ev['pdf'])).status_code==403
        post(b,detail,action='Minta perbaikan',rev=0,note='Lengkapi dasar')
        post(b,detail,action='Kirim revisi',rev=1,pdf=pdf())
        reject(b,detail,400,action='Tidak dilanjutkan',rev=2,confirmed='yes',note='')
        post(b,detail,action='Tidak dilanjutkan',rev=2,confirmed='yes',note='Permintaan ditarik')
        reject(b,detail,403,action='Setujui draf',confirmed='yes',rev=3,flow=flow)
        assert len(b.get('/api/'+detail).json['events'])==4
        print('API OK: internal register isolated, corrected internally, discontinued with history')
        temporary=login('lain')
        old=temporary.get_cookie('session').value
        post(temporary,'keluar')
        temporary.set_cookie('session',old)
        assert temporary.get('/api/evaluasi').status_code==403
        with engine.begin() as con:con.execute(text("UPDATE users SET active=false WHERE login='lain'"))
        assert other.get('/api/evaluasi').status_code==403
        reject(guest,'masuk',400,login='lain',password=pwd)
        with engine.begin() as con:con.execute(text("UPDATE users SET active=true WHERE login='lain'"))
        print('API OK: internal case, actor, PDF checks, rollback, approval, inactive account, revoked session')
        print('API OK: 4 routes, final PDF, OPD visibility, owner isolation',flush=True)
        server=make_server('127.0.0.1',0,app,threaded=True)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            subprocess.run(['node',here/'workflow.cjs'],cwd=here,env={**os.environ,'TEST_URL':f'http://127.0.0.1:{server.server_port}','TEST_PW':pwd},check=True,timeout=145)
            import json
            from backend import results
            from backend.api import instrument
            post(other,'evaluasi/lain',action='Kirim penilaian',rev=0,
                 **{f'level{i}':'5' for i in range(11)},**{f'link{i}':'https://example.org/a' for i in range(11)})
            reject(other,'evaluasi/lain',409,action='Kirim penilaian',rev=0)
            reject(other,'evaluasi/lain',403,action='Simpan draf',rev=1)
            reject(o,'evaluasi/lain',403,action='Simpan draf',rev=1)
            assert other.get('/api/evaluasi/lain').json['rev']==1
            post(b,'evaluasi/lain',action='Verifikasi',rev=1,**{f'checked{i}':'yes' for i in range(11)})
            report=b.get('/api/results').json
            assert report['aggregate']==dict(average='42.00',count=2,total=84),report
            assert not report['scores']
            assert b.post('/api/results',data=dict(action='open',csrf=b.get('/api/session').json['csrf'])).status_code==409
            with engine.begin() as con:
                assert con.execute(text("SELECT COUNT(*) FROM audit WHERE object_type='maturity'")).scalar()==2
            results.RULES=Path(temp)/'test-policy.json'
            results.RULES.write_text(json.dumps(dict(version=results.VERSION,year=report['year'],approval='TEST ONLY',ranking='score_desc',ties='competition',participants=['lain','opd'],instrument=results.digest(instrument))))
            post(b,'results',action='open')
            assert [x['score'] for x in o.get('/api/results').json['scores']]==[55,29]
            yr=report['year']
            with engine.begin() as con:
                con.execute(text("INSERT INTO ranking_snapshots SELECT year-1,signature,report,approval,published_at FROM ranking_snapshots WHERE year=:yr"),dict(yr=yr))
                con.execute(text("INSERT INTO announcements SELECT year-1,opened,signature FROM announcements WHERE year=:yr"),dict(yr=yr))
            previous='results?year='+str(yr-1)
            prior=o.get('/api/'+previous).json
            assert prior['opened'] and len(prior['scores'])==2 and not prior.get('progress')
            post(b,previous,action='close')
            assert not o.get('/api/'+previous).json['scores']
            assert o.get('/api/results').json['opened']
            post(b,'results',action='close')
            assert o.get('/api/results').json['scores']==[]
            reject(other,'evaluasi/lain',409,action='Kirim penilaian',rev=0)
            assert len(other.get('/api/evaluasi/lain').json['history'])==2
            base=dict(kind='Perangkat daerah',title='Dinas Kehutanan',address='Padang',visibility='Terbit')
            parent=post(b,'profiles',**base)['id']
            unit=dict(kind='UPTD',title='Balai Hutan',address='Padang',parent_id=parent,visibility='Terbit')
            child=post(b,'profiles',**unit)['id']
            reject(b,'profiles',409,**dict(base,title='dinas kehutanan'))
            reject(b,'profiles',400,**dict(base,id=parent,title='Dinas Baru'))
            reject(b,'profiles',409,**dict(base,id=parent,visibility='Draf'))
            post(b,'profiles',**dict(base,id=parent,title='Dinas Baru',basis='Perda contoh'))
            assert guest.get('/api/profiles').json[0]['parent']=='Dinas Baru'
            post(b,'profiles',**dict(unit,id=child,visibility='Draf'))
            assert len(guest.get('/api/profiles').json)==1
            assert not post(guest,'chat',q='Siapa induk UPTD Balai Hutan?')['items']
            law=dict(kind='Pergub',title='Susunan Organisasi',number='37',year=2025,visibility='Terbit')
            lid=post(b,'arsip',**law,pdf=pdf())['id']
            reject(b,'arsip',409,**law,pdf=pdf())
            q='Pergub Nomor 37 Tahun 2025'
            baseline=guest.get('/api/popular').json
            doc=post(guest,'search',q=q)[0]
            assert doc['id']==lid and guest.get('/pdf/'+str(doc['pdf'])).status_code==200
            assert post(guest,'chat',q=q)['items'][0]['id']==lid
            # Views, historical clicks, signed-in searches and ambiguous lists do not count.
            with engine.begin() as con:
                con.execute(text("INSERT INTO hits VALUES ('law',:id,900)"),dict(id=lid))
            post(b,'search',q=q)
            post(o,'chat',q=q)
            second=post(b,'arsip',**dict(law,number='38',title='Struktur Dinas'),pdf=pdf())['id']
            assert len(post(guest,'search',q='Pergub Tahun 2025'))>=2
            assert not post(guest,'search',q='Perda Nomor 999 Tahun 2025')
            guest.get('/pdf/'+str(doc['pdf']))
            assert guest.get('/api/popular').json[0]['total']==2
            post(guest,'search',q='Pergub Nomor 38 Tahun 2025')
            ranking=guest.get('/api/popular').json
            assert [(x['number'],x['total']) for x in ranking if x['year']==2025]==[('37',2),('38',1)],ranking
            post(b,'arsip',id=second,**dict(law,number='38',title='Struktur Dinas',visibility='Draf'))
            print('API OK: public unique search and chat, no PDF clicks, legacy/internal/ambiguous excluded, sorted totals')
            top=guest.get('/api/popular').json[0]
            assert top['total']==2 and set(top)=={'title','kind','number','year','pdf','total'}
            post(b,'arsip',id=lid,**dict(law,visibility='Draf'))
            assert guest.get('/api/popular').json==baseline and not post(guest,'search',q=q)
            assert not post(guest,'chat',q=q)['items'] and guest.get('/pdf/'+str(doc['pdf'])).status_code==403
            from backend.catalog_history import snapshot, public_rows
            from backend.search import find
            with engine.begin() as con:
                states=con.execute(text('SELECT items FROM catalog_history ORDER BY id')).scalars().all()
                assert any(any(x.get('parent')=='Dinas Kehutanan' for x in state) for state in states)
                assert any(any(x.get('parent')=='Dinas Baru' for x in state) for state in states)
                assert any(find(q,state) for state in states)
                latest=public_rows(con)
                assert not find(q,latest) and latest==states[-1]
                assert not any('Balai Hutan'==x['title'] for x in latest)
                assert len(states)==con.execute(text('SELECT COUNT(*) FROM catalog_history')).scalar()
                # Re-snapshot without a change, then test a simulated period rollover.
                snapshot(con,yr)
                assert len(states)==con.execute(text('SELECT COUNT(*) FROM catalog_history')).scalar()
                snapshot(con,yr+1)
                assert len(states)+1==con.execute(text('SELECT COUNT(*) FROM catalog_history')).scalar()
                assert set(con.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='hits'")).scalars())=={'category','object_id','total'}
                assert all(not set(x).intersection({'ip','login','query','user','session','csrf'}) for state in states for x in state)
            print('API OK: versioned public corpus, replay after withdrawal, rollover and anonymous counters')
            print('API OK: profile hierarchy, duplicate, legal basis, search, chat, popular, withdrawn PDF, prior year')
            print('API OK: KOD 84/2, audit, blocked publication, simulated approved ranking, close')
        finally:
            server.shutdown()
            engine.dispose()
    finally:
        subprocess.run([local.bin_dir/'pg_ctl.exe','-D',local.data,'stop','-m','fast','-w'],check=True)

