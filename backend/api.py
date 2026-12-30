import json
import time
import hashlib
from backend.results import calculate, individual, VERSION
from backend.search import find
from backend.chat import respond
from backend.catalog_history import public_rows, snapshot
import secrets
import os
from sqlalchemy import create_engine, text, Column, Integer, String, select
from sqlalchemy.orm import Session, DeclarativeBase
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from database.local import local_url
from datetime import date
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from flask import (Flask, abort, jsonify, g, send_from_directory, request,
                   send_file, session)
from werkzeug.security import generate_password_hash, check_password_hash

ROOT = Path(__file__).resolve().parents[1]
app = Flask(__name__, static_folder=None)
base = ROOT / 'instance'
base.mkdir(exist_ok=True)
key = base / 'secret'
if not key.exists():
    key.write_bytes(secrets.token_bytes(32))
app.config.update(SECRET_KEY=key.read_bytes(), MAX_CONTENT_LENGTH=22*1024**2,
                  SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_HTTPONLY=True)
instrument = json.loads((ROOT/'instrument.json').read_text(encoding='utf8'))
for variable in instrument:
    for entry in variable['levels']:
        entry['requires_link'] = not entry['evidence'].strip().casefold().startswith((
            'belum ada', 'tanpa dokumen yang dipersyaratkan', 'tanpa dukungan data / dokumen'
        ))

route = ['Biro Hukum · penyusunan rancangan', 'Kemenkumham · harmonisasi',
         'Kemendagri · fasilitasi', 'Penandatanganan Gubernur', 'Produk hukum ditetapkan']
flows = {
    'Perangkat daerah': {'Penyusunan Perda/Pergub': route,
        'Rekomendasi dan penyusunan Perda/Pergub': ['Rekomendasi Mendagri'] + route},
    'UPTD': {'Persetujuan Mendagri': ['Persetujuan Mendagri','Persetujuan diterima'],
        'Persetujuan dan penyusunan Perda/Pergub': ['Persetujuan Mendagri'] + route}}
pending, fix, ready, printed, active, done = ('Menunggu pemeriksaan','Perlu perbaikan',
    'Draf disetujui','Siap diteruskan','Dalam proses','Selesai')
draft, review, verified = 'Draf','Menunggu verifikasi','Terverifikasi'


engine=create_engine(os.getenv('DATABASE_URL') or local_url(),pool_pre_ping=True)

class Base(DeclarativeBase):
    pass

class Profile(Base):
    __tablename__='profiles'
    id=Column(Integer,primary_key=True)
    title=Column(String,nullable=False,unique=True)
    kind=Column(String,nullable=False)
    parent=Column(String)
    parent_id=Column(Integer)
    address=Column(String)
    duties=Column(String)
    basis=Column(String)
    public=Column(Integer,nullable=False)

with engine.begin() as conn:
    for statement in (ROOT/'database/001.sql').read_text().split(';'):
        if statement.strip():
            conn.execute(text(statement))
    Base.metadata.create_all(conn)
    conn.execute(text('ALTER TABLE profiles ADD COLUMN IF NOT EXISTS parent_id INTEGER'))
    conn.execute(text("""DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='profile_parent_fk' AND conrelid='profiles'::regclass) THEN
        ALTER TABLE profiles ADD CONSTRAINT profile_parent_fk FOREIGN KEY(parent_id) REFERENCES profiles(id) ON DELETE RESTRICT;
        UPDATE profiles u SET parent_id=p.id FROM profiles p WHERE u.kind='UPTD' AND p.kind='Perangkat daerah' AND u.parent=p.title;
        END IF;
        END $$"""))
    for statement in (ROOT/'database/002.sql').read_text().split(';'):
        if statement.strip():
            conn.execute(text(statement))
    conn.execute(text('SELECT pg_advisory_xact_lock(7241)'))
    snapshot(conn,date.today().year)
    if not os.getenv('DATABASE_URL'):
        for login, org in [('biro','Biro Organisasi'),('opd','Dinas Kehutanan'),
                           ('opd2','Badan Kesatuan Bangsa dan Politik')]:
            conn.execute(text('INSERT INTO users VALUES (:login,:pwd,:org,:role) ON CONFLICT DO NOTHING'),
                dict(login=login,pwd=generate_password_hash(login+'-lokal26'),org=org,
                     role='biro' if login=='biro' else 'opd'))


def sql(query,*args):
    for i in range(len(args)):
        query=query.replace('?',f':v{i}',1)
    return g.db.execute(text(query),{f'v{i}':v for i,v in enumerate(args)}).mappings()


def one(query,*args):
    row=sql(query,*args).first()
    return dict(row) if row else None


def audit(kind, key, old, new):
    sql('INSERT INTO audit(actor,object_type,object_id,before_data,after_data) VALUES(?,?,?,CAST(? AS jsonb),CAST(? AS jsonb))',
        g.login,kind,str(key),json.dumps(old),json.dumps(new))


@app.get('/api/popular')
def popular():
    return jsonify([dict(r) for r in sql("""SELECT l.title,l.kind,l.number,l.year,l.pdf,h.total
        FROM hits h JOIN laws l ON h.object_id=l.id
        WHERE h.category='search_unique_v1' AND l.public=1 ORDER BY h.total DESC,l.id DESC LIMIT 5""")])


@app.post('/api/chat')
@app.post('/api/search')
def search():
    rows=public_rows(g.db)
    q=field('q')
    require(len(q)<=350,400,'Gunakan pertanyaan maksimal 350 karakter.')
    chat=request.path=='/api/chat'
    payload=respond(q,rows) if chat else find(q,rows)
    matches=payload['items'] if chat else payload
    # One unambiguous public search, never a click or a stored query.
    # The former 'law' category contains historical PDF clicks only.
    if not g.user and len(matches)==1 and matches[0].get('pdf'):
        sql("""INSERT INTO hits(category,object_id,total)
            SELECT 'search_unique_v1',id,1 FROM laws WHERE public=1 AND id=?
            ON CONFLICT(category,object_id) DO UPDATE SET total=hits.total+1""",
            matches[0]['id'])
    return jsonify(payload)


@app.route('/api/results',methods=['GET','POST'])
def results():
    require(g.user)
    periods=[g.today.year]+[r['year'] for r in sql('SELECT year FROM ranking_snapshots WHERE year<? ORDER BY year DESC',g.today.year)]
    year=request.args.get('year',str(g.today.year))
    require(year in map(str,periods),400,'Pilih periode yang tersedia.')
    year=int(year)
    if year!=g.today.year:
        past=one("""SELECT r.report, a.opened AND r.signature=a.signature AS opened
                    FROM ranking_snapshots r JOIN announcements a USING(year) WHERE r.year=?""",year)
        require(past,404,'Rekap tidak tersedia.')
        if request.method=='POST':
            require(g.biro and field('action')=='close')
            sql('UPDATE announcements SET opened=false WHERE year=?',year)
            audit('ranking',year,dict(opened=past['opened']),dict(opened=False))
            past['opened']=False
        archived=past['report']
        if not g.biro:
            archived=dict(scores=archived['scores'] if past['opened'] else [])
        return jsonify(year=year,periods=periods,opened=past['opened'],**archived)
    rows=[dict(r) for r in sql("""SELECT u.login,u.org,COALESCE(a.status,'Belum mengirim') AS status,
        a.rev,a.answers FROM users u LEFT JOIN assessments a ON a.owner=u.login AND a.year=?
        WHERE u.role='opd' ORDER BY u.login""",year)]
    report=calculate(rows,year,instrument)
    approval=report.pop('approval',None)
    scores,reason,signature=report['scores'],report['reason'],report['signature']
    policy=one('SELECT * FROM announcements WHERE year=?',year)
    opened=bool(signature and policy and policy['opened'] and policy['signature']==signature)
    if request.method=='POST':
        require(g.biro)
        action=field('action')
        require(action in ('open','close'))
        opened=action=='open'
        require(not opened or signature,409,reason)
        sql("""INSERT INTO announcements VALUES(?,?,?) ON CONFLICT(year)
            DO UPDATE SET opened=excluded.opened,signature=excluded.signature""",year,opened,signature)
        if opened:
            sql("""INSERT INTO ranking_snapshots(year,signature,report,approval)
                VALUES(?,?,CAST(? AS jsonb),CAST(? AS jsonb)) ON CONFLICT(year) DO UPDATE
                SET signature=excluded.signature,report=excluded.report,approval=excluded.approval,
                published_at=clock_timestamp()""",year,signature,
                json.dumps({k:v for k,v in report.items() if k!='signature'}),json.dumps(approval))
        audit('ranking',year,policy,dict(opened=opened,signature=signature,reason=reason,scores=scores,approval=approval))
    if not g.biro and not opened:
        return jsonify(opened=False,scores=[],year=year,periods=periods)
    if not g.biro:
        return jsonify(opened=True,year=year,scores=scores,periods=periods)
    report.pop('signature')
    return jsonify(opened=opened,year=year,periods=periods,**report)


@app.get('/')
def index():
    return send_from_directory(ROOT/'frontend/dist','index.html')


@app.get('/assets/<path:name>')
def assets(name):
    return send_from_directory(ROOT/'frontend/dist/assets',name)


@app.get('/api/session')
def identity():
    return jsonify(user=g.user,csrf=g.token,today=g.today.isoformat())


def profile_rows(public):
    return [dict(r) for r in sql("""SELECT u.id,u.title,u.kind,u.address,u.duties,u.basis,u.public,
          p.title AS parent,p.id AS parent_id FROM profiles u
          LEFT JOIN profiles p ON p.id=u.parent_id AND p.kind='Perangkat daerah'
          WHERE NOT ? OR (u.public=1 AND (u.kind='Perangkat daerah' OR p.public=1))
          ORDER BY u.id DESC""",bool(public))]


@app.route('/api/profiles',methods=['GET','POST'])
def profiles():
    if request.method=='GET':
        return jsonify(profile_rows(not g.biro or request.args.get('public')))
    require(g.biro)
    obj=g.db.get(Profile,int(field('id'))) if request.form.get('id') else Profile()
    require(obj)
    before={c.name:getattr(obj,c.name) for c in Profile.__table__.columns}
    obj.kind=field('kind')
    require(obj.kind in flows)
    obj.title=field('title')
    obj.parent=None
    obj.parent_id=None
    obj.address=field('address')
    obj.basis=field('basis',False)
    if obj.id and before['title']!=obj.title:
        require(obj.basis,400,'Lengkapi dasar Perda atau Pergub untuk perubahan nama.')
    with g.db.no_autoflush:
        duplicate=one("SELECT id FROM profiles WHERE lower(trim(title))=lower(?) AND id<>?",obj.title,obj.id or 0)
    require(not duplicate,409,'Profil dengan nama ini sudah tersedia.')
    obj.duties=field('duties',False)
    require(field('visibility') in ('Draf','Terbit'),400,'Pilih Draf atau Terbit.')
    obj.public=int(field('visibility')=='Terbit')
    if obj.id:
        with g.db.no_autoflush:
            children=one('SELECT count(*) AS n,max(public) AS published FROM profiles WHERE parent_id=?',obj.id)
        require(not children['n'] or obj.kind=='Perangkat daerah',409,'Pindahkan seluruh UPTD ke induk lain dahulu.')
        require(not children['published'] or obj.public,409,'Ubah UPTD yang masih terbit menjadi draf atau pindahkan ke induk lain dahulu.')
    if obj.kind=='UPTD':
        raw=field('parent_id',False)
        require(raw.isascii() and raw.isdigit() and len(raw)<=9,400,'Pilih perangkat daerah induk.')
        with g.db.no_autoflush:
            parent=one("SELECT id,public FROM profiles WHERE kind='Perangkat daerah' AND id=?",int(raw))
        require(parent and parent['id']!=obj.id,400,'Induk harus berupa perangkat daerah lain.')
        require(not obj.public or parent['public'],409,'Terbitkan perangkat daerah induk terlebih dahulu.')
        obj.parent_id=parent['id']
    g.db.add(obj)
    try:
        g.db.flush()
    except IntegrityError:
        abort(409,'Profil dengan nama ini sudah tersedia.')
    audit('profile',obj.id,before,{c.name:getattr(obj,c.name) for c in Profile.__table__.columns})
    snapshot(g.db,g.today.year)
    return jsonify(id=obj.id)


@app.before_request
def start():
    g.started=time.perf_counter()
    if request.endpoint in (None,'index','assets'):
        return
    g.db = Session(engine)
    g.today = date.today()
    g.token = session.setdefault('csrf',secrets.token_urlsafe())
    if request.method == 'POST':
        if request.form.get('csrf') != g.token:
            abort(400,'Sesi berubah. Muat ulang halaman.')
        if request.endpoint != 'search':
            g.db.execute(text('SELECT pg_advisory_xact_lock(7241)'))
    g.sid=hashlib.sha256(session.get('sid','').encode()).hexdigest()
    g.user=one('SELECT login,org,role FROM users JOIN sessions USING(login) WHERE sid=? AND expires>now() AND users.active',g.sid)
    g.login=g.user['login'] if g.user else None
    g.biro=bool(g.user and g.user['role']=='biro')


@app.after_request
def finish(response):
    if 'db' in g and response.status_code < 400:
        try:
            g.db.commit()
        except SQLAlchemyError:
            g.db.rollback()
            response=jsonify(error='Transaksi belum terkonfirmasi. Periksa data terakhir sebelum mencoba lagi.')
            response.status_code=503
    response.headers['Server-Timing']=f"app;dur={(time.perf_counter()-g.started)*1000:.2f}"
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='SAMEORIGIN'
    return response


@app.teardown_request
def close(error):
    if 'db' in g:
        g.db.close()


@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(413)
def error(e):
    return jsonify(error=e.description),e.code


def require(ok,code=403,msg='Akses tidak tersedia untuk akun ini.'):
    if not ok:
        abort(code,msg)


def field(name,required=True):
    value=request.form.get(name,'').strip()
    require((value or not required) and len(value)<=3000,400,'Lengkapi isian dengan maksimal 3.000 karakter.')
    return value


def upload(name='pdf',required=True):
    f=request.files.get(name)
    if not f:
        require(not required,400,'Pilih dokumen PDF.')
        return None
    data=f.read()
    require(f.filename.lower().endswith('.pdf') and data.startswith(b'%PDF-')
            and b'%%EOF' in data[-2048:] and len(data)<=10*1024**2,400,'Gunakan PDF valid maksimal 10 MB.')
    return one('INSERT INTO files(content) VALUES (?) RETURNING id',data)['id']


def check_rev(row):
    require(str(row['rev'])==field('rev'),409,'Data sudah berubah. Buka ulang halaman sebelum menyimpan.')


@app.post('/api/masuk')
def login():
    user=one('SELECT * FROM users WHERE login=? AND active',field('login'))
    if not user or not check_password_hash(user['password'],request.form.get('password','')):
        abort(400,'Nama akun atau kata sandi salah.')
    sql('DELETE FROM sessions WHERE sid=? OR expires<=now()',g.sid)
    session.clear()
    session['sid']=secrets.token_urlsafe(32)
    session['csrf']=secrets.token_urlsafe(32)
    sql("INSERT INTO sessions VALUES(?,?,now()+interval '8 hours')",hashlib.sha256(session['sid'].encode()).hexdigest(),user['login'])
    return jsonify(ok=True)


@app.post('/api/keluar')
def logout():
    sql('DELETE FROM sessions WHERE sid=?',g.sid)
    session.clear()
    return jsonify(ok=True)


@app.route('/api/arsip',methods=['GET','POST'])
def laws():
    if request.method=='GET':
        internal=g.biro and not request.args.get('public')
        rows=sql('SELECT * FROM laws WHERE public=1 OR ? ORDER BY id DESC',internal)
        return jsonify([dict(r) if internal else {k:v for k,v in r.items() if k!='cid'} for r in rows])
    require(g.biro)
    require(field('visibility') in ('Draf','Terbit'),400,'Pilih Draf atau Terbit.')
    public=int(field('visibility')=='Terbit')
    old=one('SELECT * FROM laws WHERE id=?',field('id')) if request.form.get('id') else None
    require(old or not request.form.get('id'),404,'Dokumen tidak ditemukan. Muat ulang daftar.')
    cid=old['cid'] if old else field('cid',False) or None
    if cid:
        row=case_for(cid)
        require(row['status']==done and row['flow']!='Persetujuan Mendagri')
        pdf=row['result']
    else:
        pdf=upload(required=not old) or old['pdf']
    kind,year,num=field('kind'),field('year'),field('number')
    require(kind in ['Perda','Pergub'] and year.isascii() and year.isdigit() and len(year)==4
            and 1900<=int(year)<=g.today.year,400,'Jenis atau tahun tidak sesuai.')
    values=(kind,num,int(year),field('title'),pdf,public)
    try:
        if old:
            sql('UPDATE laws SET kind=?,number=?,year=?,title=?,pdf=?,public=? WHERE id=?',*values,old['id'])
            lid=old['id']
        else:
            lid=one('INSERT INTO laws(cid,kind,number,year,title,pdf,public) VALUES(?,?,?,?,?,?,?) RETURNING id',cid,*values)['id']
        audit('law',lid,old,one('SELECT * FROM laws WHERE id=?',lid))
        snapshot(g.db,g.today.year)
        return jsonify(id=lid)
    except IntegrityError:
        abort(409,'Nomor peraturan atau pengajuan ini sudah diarsipkan.')


# An internal register belongs to the Biro, even if it references an OPD.
case_query="""SELECT cases.*,org,
        NOT EXISTS (SELECT 1 FROM events e WHERE e.cid=cases.id AND e.action='Draf awal'
                     AND e.actor=cases.owner) AS internal,
        (SELECT min(day) FROM events WHERE cid=cases.id) AS created
        FROM cases JOIN users ON owner=login"""
stopped='Tidak dilanjutkan'


def case_for(cid):
    row=one(case_query+' WHERE id=?',cid)
    require(row,404,'Pengajuan tidak ditemukan.')
    require(g.biro or (row['owner']==g.login and not row['internal']))
    return row


@app.get('/pdf/<int:fid>')
def pdf(fid):
    if not one('SELECT 1 FROM laws WHERE pdf=? AND public=1',fid) and not g.biro:
        require(g.user and one("SELECT 1 FROM events JOIN cases ON cid=cases.id WHERE owner=? AND actor=owner AND action IN ('Draf awal','Kirim revisi') AND (pdf=? OR extra=?)",g.login,fid,fid))
    row=one('SELECT content FROM files WHERE id=?',fid)
    require(row,404,'Dokumen tidak ditemukan.')
    return send_file(BytesIO(row['content']),mimetype='application/pdf',download_name=f'SITAKEL-{fid}.pdf')


@app.route('/api/penataan',methods=['GET','POST'])
def cases():
    require(g.user)
    if request.method=='POST':
        owner=field('owner') if g.biro else g.login
        kind=field('kind')
        require(kind in flows and one("SELECT 1 FROM users WHERE login=? AND role='opd'",owner))
        cid=one('INSERT INTO cases(owner,kind,title,summary,status) VALUES(?,?,?,?,?) RETURNING id',
                owner,kind,field('title'),field('summary'),pending)['id']
        sql('INSERT INTO events(cid,actor,day,action,pdf,extra) VALUES(?,?,?,?,?,?)',
            cid,g.login,g.today.isoformat(),'Draf awal',upload(),upload('extra',False))
        audit('case',cid,None,case_for(cid))
        return jsonify(id=cid)
    rows=sql('SELECT * FROM ('+case_query+') q WHERE ? OR (owner=? AND NOT internal) ORDER BY id DESC',g.biro,g.login)
    orgs=sql("SELECT login,org FROM users WHERE role='opd'") if g.biro else []
    def visible(r):
        if g.biro:
            return dict(r)
        return dict(r,status=ready if r['approved'] else r['status'],step=0,flow=None,result=None)
    return jsonify(rows=[visible(r) for r in rows],orgs=[dict(r) for r in orgs],flows=flows if g.biro else {k:{} for k in flows})

@app.route('/api/penataan/<int:cid>',methods=['GET','POST'])
def detail(cid):
    row=case_for(cid)
    status,flow,step,result=[row[k] for k in ('status','flow','step','result')]
    choices=flows[row['kind']]
    stages=choices.get(flow,[])
    events=sql("""SELECT e.id,e.action,e.day,e.pdf,e.note,e.extra,e.actor,u.org AS sender,
        to_char(e.recorded_at AT TIME ZONE 'Asia/Jakarta','DD/MM/YYYY HH24:MI') AS recorded
        FROM events e JOIN users u ON u.login=e.actor WHERE cid=? ORDER BY e.id DESC""",cid).fetchall()
    if request.method=='GET':
        row['created']=min(e['day'] for e in events)
        if not g.biro:
            row.update(status=ready if row['approved'] else status,flow=None,step=0,result=None)
            events=[dict(e,note=e['note'].partition(' · ')[2] if e['action']=='Setujui draf' else e['note'])
                    for e in events if e['action'] in ('Draf awal','Kirim revisi','Minta perbaikan','Setujui draf') or (not row['approved'] and e['action']==stopped)]
            stages,choices=[],{}
        return jsonify(c=row,choices=choices,stages=stages,events=[dict(e) for e in events],
                       law=one('SELECT id FROM laws WHERE cid=?',cid) if g.biro else None)

    check_rev(row)
    action=field('action')
    note=field('note',False)
    day=g.today.isoformat()
    file=None
    if g.biro and action==stopped and status in (pending,fix,ready,printed,active):
        require(field('confirmed',False)=='yes',400,'Konfirmasikan penghentian usulan.')
        note=field('note')
        status=stopped
    elif status==fix and g.biro==row['internal'] and action=='Kirim revisi':
        file=upload()
        status=pending
    elif g.biro and status==pending and action=='Minta perbaikan':
        note=field('note')
        status=fix
    elif g.biro and status==pending and action=='Setujui draf':
        require(field('confirmed',False)=='yes',400,'Konfirmasikan persetujuan draf final terlebih dahulu.')
        flow=field('flow')
        require(flow in choices)
        status=ready
        sql('UPDATE cases SET approved=? WHERE id=?',next(e['pdf'] for e in events if e['action'] in ('Draf awal','Kirim revisi')),cid)
        note=flow+' · '+note
    elif g.biro and status in [ready,printed,active]:
        day=field('day')
        try:
            parsed=date.fromisoformat(day)
        except ValueError:
            abort(400,'Tanggal tidak valid.')
        require(events[0]['day']<=day<=g.today.isoformat() and parsed.isoformat()==day,400,'Periksa urutan tanggal.')
        if status==ready:
            require(action=='Catat pencetakan')
            status=printed
        else:
            require(action in ('Simpan catatan tahap','Simpan perkembangan'))
            require(step < len(stages) and field('stage') == stages[step], 409,
                    'Tahap tidak sesuai urutan. Muat ulang pengajuan untuk melihat tahap aktif.')
            note=field('note')
            complete=action=='Simpan perkembangan'
            file=upload(required=complete and step+1==len(stages))
            status=active
            if complete:
                action=stages[step]
                step+=1
                if step==len(stages):
                    status,result=done,file
            else:
                action='Proses · '+stages[step]
    else:
        abort(403)
    sql('UPDATE cases SET status=?,flow=?,step=?,result=?,rev=rev+1 WHERE id=?',status,flow,step,result,cid)
    sql('INSERT INTO events(cid,actor,day,action,note,pdf) VALUES(?,?,?,?,?,?)',cid,g.login,day,action,note,file)
    audit('case',cid,row,case_for(cid))
    return jsonify(id=cid)


@app.get('/api/evaluasi')
def evaluations():
    require(g.user)
    rows=sql("""SELECT a.owner,u.org,a.status,a.year,a.answers,r.notes
                FROM assessments a JOIN users u ON u.login=a.owner
                LEFT JOIN review_notes r ON r.owner=a.owner AND r.year=a.year AND r.rev=a.rev
                WHERE ((? AND a.status!=?) OR a.owner=?) AND a.year=? ORDER BY u.org""",
             g.biro,draft,g.login,g.today.year)
    result=[]
    for row in rows:
        entry={k: row[k] for k in ('owner','org','status','year')}
        if g.biro and row['status']==review:
            answers=row['notes'] or json.loads(row['answers'])
            entry['progress']=dict(
                accepted=sum(x.get('checked')=='yes' and not x.get('correction') for x in answers),
                flagged=sum(bool(x.get('correction')) for x in answers),
                total=len(instrument))
        result.append(entry)
    return jsonify(result)

@app.route('/api/evaluasi/<owner>',methods=['GET','POST'])
def assessment(owner):
    require(g.user and (g.biro or owner==g.login))
    user=one("SELECT org FROM users WHERE login=? AND role='opd'",owner)
    require(user)
    year=g.today.year
    row=one('SELECT * FROM assessments WHERE owner=? AND year=?',owner,year)
    status=row['status'] if row else draft
    require(not g.biro or status!=draft)
    answers=json.loads(row['answers']) if row else [dict(level='',link='',note='',correction='') for _ in instrument]
    rev=row['rev'] if row else 0
    if request.method=='GET':
        pending_review=None
        if g.biro and status==review:
            pending_review=one('SELECT notes FROM review_notes WHERE owner=? AND year=? AND rev=?',owner,year,rev)
            if pending_review:
                for a,n in zip(answers,pending_review['notes']):
                    a.update(n)
        history=sql('SELECT day,status,actor,answers FROM decisions WHERE owner=? AND year=? ORDER BY id DESC',owner,year).fetchall()
        records=[]
        for h in history:
            corrections=[dict(index=i,note=a['correction']) for i,a in enumerate(json.loads(h['answers']))
                         if a.get('correction')] if h['status']==fix else []
            records.append(dict(day=h['day'],status=h['status'],actor=h['actor'],corrections=corrections))
        return jsonify(org=user['org'],answers=answers,items=instrument,status=status,rev=rev,
                       history=records,reviewSaved=bool(pending_review))

    check_rev({'rev':rev})
    action=field('action')
    if g.biro:
        require(status==review and action in ('Minta perbaikan','Verifikasi','Simpan pemeriksaan'))
        for i,a in enumerate(answers):
            a['correction']=field(f'correction{i}',False)
            a['checked']='no' if a['correction'] else field(f'checked{i}',False)
            require(a['checked'] in ('yes','no',''),400,'Status pemeriksaan tidak valid.')
        if action=='Simpan pemeriksaan':
            notes=[dict(checked=a['checked'],correction=a['correction']) for a in answers]
            sql('UPDATE assessments SET rev=rev+1 WHERE owner=? AND year=?',owner,year)
            sql("""INSERT INTO review_notes VALUES(?,?,?,CAST(? AS jsonb),?)
                ON CONFLICT(owner,year) DO UPDATE SET rev=excluded.rev,notes=excluded.notes,
                reviewer=excluded.reviewer""",owner,year,rev+1,json.dumps(notes),g.login)
            audit('review',f'{year}/{owner}',dict(rev=rev),dict(rev=rev+1,status=status))
            return jsonify(status=status,rev=rev+1)
        sql('DELETE FROM review_notes WHERE owner=? AND year=?',owner,year)
        if action=='Verifikasi':
            require(all(a['checked']=='yes' for a in answers),400,'Periksa dan tandai semua variabel sebelum verifikasi.')
        marked=any(a['correction'] for a in answers)
        require(marked==(action=='Minta perbaikan'),400,'Isi catatan pada variabel yang perlu diperbaiki. Kosongkan semua catatan untuk verifikasi.')
        status=fix if marked else verified
    else:
        require(status in (draft,fix) and action in ('Simpan draf','Kirim ulang' if status==fix else 'Kirim penilaian'))
        for i,a in enumerate(answers):
            if status==fix and not a['correction']:
                continue
            level=field(f'level{i}',False)
            link=field(f'link{i}',False)
            require(level in ('','1','2','3','4','5'))
            if link:
                try:
                    url=urlsplit(link)
                    valid=(url.scheme in ('http','https') and url.hostname and not any(ch.isspace() for ch in link)
                           and (url.port is None or 0 < url.port <= 65535))
                except ValueError:
                    valid=False
                require(valid,400,f'Tautan variabel {i+1} tidak valid.')
            a.update(level=level,link=link,note=field(f'note{i}',False),checked='')
            if action!='Simpan draf':
                require(level and (link or not instrument[i]['levels'][int(level)-1]['requires_link']),
                        400,f'Lengkapi tingkat dan bukti variabel {i+1}. Kembali untuk melengkapi isian.')
                a['correction']=''
        if action!='Simpan draf':
            status=review
    data=json.dumps(answers,ensure_ascii=False)
    sql('INSERT INTO assessments VALUES(?,?,?,?,?) ON CONFLICT(owner,year) DO UPDATE SET status=excluded.status,answers=excluded.answers,rev=excluded.rev',owner,year,status,data,rev+1)
    if action!='Simpan draf':
        sql('INSERT INTO decisions(owner,year,day,actor,status,answers) VALUES(?,?,?,?,?,?)',
            owner,year,g.today.isoformat(),g.login,status,data)
    audit('assessment',f'{year}/{owner}',dict(status=row['status'] if row else None,rev=rev),
          dict(status=status,rev=rev+1,action=action))
    if status==verified:
        result=individual(dict(org=user['org'],status=status,answers=data),instrument)
        require(result is not None,400,'Penilaian belum lengkap untuk dihitung.')
        audit('maturity',f'{year}/{owner}',None,dict(version=VERSION,rev=rev+1,result=result))
    return jsonify(status=status,rev=rev+1)
