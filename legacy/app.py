import json
import secrets
import sqlite3
from datetime import date
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   send_file, session)
from werkzeug.security import generate_password_hash, check_password_hash

ROOT = Path(__file__).resolve().parent
app = Flask(__name__)
base = ROOT / 'instance'
base.mkdir(exist_ok=True)
key = base / 'secret'
if not key.exists():
    key.write_bytes(secrets.token_bytes(32))
app.config.update(SECRET_KEY=key.read_bytes(), MAX_CONTENT_LENGTH=22*1024**2,
                  SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_HTTPONLY=True)
instrument = json.loads((ROOT/'instrument.json').read_text(encoding='utf8'))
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


def connect():
    db = sqlite3.connect(base/'sitakel.db')
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


with connect() as db:
    db.executescript((ROOT/'schema.sql').read_text())
    if not db.execute('SELECT 1 FROM users').fetchone():
        for login, org in [('biro','Biro Organisasi'),('opd','Dinas Kehutanan'),
                           ('opd2','Badan Kesatuan Bangsa dan Politik')]:
            db.execute('INSERT INTO users VALUES (?,?,?,?)',
                       (login,generate_password_hash(login+'-lokal26'),org,
                        'biro' if login=='biro' else 'opd'))
db.close()


def sql(query,*args):
    return g.db.execute(query,args)


def one(query,*args):
    return sql(query,*args).fetchone()


@app.before_request
def start():
    if request.endpoint == 'static':
        return
    g.db = connect()
    g.login = session.get('user')
    g.user = one('SELECT login,org,role FROM users WHERE login=?',g.login)
    g.biro = bool(g.user and g.user['role']=='biro')
    g.today = date.today()
    g.token = session.setdefault('csrf',secrets.token_urlsafe())
    if request.method == 'POST':
        if request.form.get('csrf') != g.token:
            abort(400,'Sesi berubah. Muat ulang halaman.')
        g.db.execute('BEGIN IMMEDIATE')


@app.after_request
def finish(response):
    if 'db' in g and response.status_code < 400:
        g.db.commit()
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
    return render_template('error.html',message=e.description),e.code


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
    return sql('INSERT INTO files(content) VALUES (?)',data).lastrowid


def check_rev(row):
    require(str(row['rev'])==field('rev'),409,'Data sudah berubah. Buka ulang halaman sebelum menyimpan.')


@app.route('/masuk',methods=['GET','POST'])
def login():
    if request.method=='POST':
        user=one('SELECT * FROM users WHERE login=?',field('login'))
        if user and check_password_hash(user['password'],request.form.get('password','')):
            session.clear()
            session['user']=user['login']
            return redirect('/penataan')
        flash('Nama akun atau kata sandi salah.')
    return render_template('login.html')


@app.post('/keluar')
def logout():
    session.clear()
    return redirect('/')


@app.get('/')
def public():
    return catalog(False)


def catalog(manage):
    q=request.args.get('q','').strip()
    query='SELECT * FROM laws WHERE (public=1 OR ?) AND (kind||" "||number||" "||year||" "||title) LIKE ? ORDER BY id DESC'
    return render_template('laws.html',manage=manage,q=q,laws=sql(query,int(manage),'%'+q+'%').fetchall())


@app.route('/arsip',methods=['GET','POST'])
def laws():
    require(g.biro)
    if request.method=='GET':
        return catalog(True)
    public=int(field('visibility')=='Terbit')
    if request.form.get('id'):
        sql('UPDATE laws SET public=? WHERE id=?',public,field('id'))
    else:
        cid=field('cid',False) or None
        if cid:
            row=case_for(cid)
            require(row['status']==done and row['flow']!='Persetujuan Mendagri')
            pdf=row['result']
        else:
            pdf=upload()
        kind,year,num=field('kind'),field('year'),field('number')
        require(kind in ['Perda','Pergub'] and year.isascii() and year.isdigit() and len(year)==4
                and 1900<=int(year)<=g.today.year,400,'Jenis atau tahun tidak sesuai.')
        try:
            sql('INSERT INTO laws(cid,kind,number,year,title,pdf,public) VALUES(?,?,?,?,?,?,?)',
                cid,kind,num,year,field('title'),pdf,public)
        except sqlite3.IntegrityError:
            abort(409,'Nomor peraturan atau pengajuan ini sudah diarsipkan.')
    flash('Peraturan tersimpan.' if not public else 'Peraturan terbit di halaman publik.')
    return redirect('/arsip')


def case_for(cid):
    row=one('SELECT cases.*,org FROM cases JOIN users ON owner=login WHERE id=?',cid)
    require(row,404,'Pengajuan tidak ditemukan.')
    require(g.biro or row['owner']==g.login)
    return row


@app.get('/pdf/<int:fid>')
def pdf(fid):
    if not one('SELECT 1 FROM laws WHERE pdf=? AND public=1',fid) and not g.biro:
        require(g.user and one('SELECT 1 FROM events JOIN cases ON cid=cases.id WHERE owner=? AND (pdf=? OR extra=?)',g.login,fid,fid))
    row=one('SELECT content FROM files WHERE id=?',fid)
    require(row,404,'Dokumen tidak ditemukan.')
    return send_file(BytesIO(row[0]),mimetype='application/pdf',download_name=f'SITAKEL-{fid}.pdf')


@app.route('/penataan',methods=['GET','POST'])
def cases():
    require(g.user)
    if request.method=='POST':
        owner=field('owner') if g.biro else g.login
        kind=field('kind')
        require(kind in flows and one("SELECT 1 FROM users WHERE login=? AND role='opd'",owner))
        cid=sql('INSERT INTO cases(owner,kind,title,summary,status) VALUES(?,?,?,?,?)',
                owner,kind,field('title'),field('summary'),pending).lastrowid
        sql('INSERT INTO events(cid,actor,day,action,pdf,extra) VALUES(?,?,?,?,?,?)',
            cid,g.login,g.today.isoformat(),'Draf awal',upload(),upload('extra',False))
        return redirect(f'/penataan/{cid}')
    q=request.args.get('q','').strip()
    rows=sql("""SELECT cases.*,org FROM cases JOIN users ON owner=login
        WHERE (? OR owner=?) AND (title||' '||org||' '||status||' '||id) LIKE ? ORDER BY id DESC""",
        int(g.biro),g.login,'%'+q+'%').fetchall()
    return render_template('cases.html',rows=rows,q=q,flows=flows,
        orgs=sql("SELECT login,org FROM users WHERE role='opd'").fetchall())


@app.route('/penataan/<int:cid>',methods=['GET','POST'])
def detail(cid):
    row=case_for(cid)
    status,flow,step,result=[row[k] for k in ('status','flow','step','result')]
    choices=flows[row['kind']]
    stages=choices.get(flow,[])
    events=sql('SELECT * FROM events WHERE cid=? ORDER BY id DESC',cid).fetchall()
    if request.method=='GET':
        return render_template('detail.html',c=row,choices=choices,stages=stages,events=events,
            law=one('SELECT * FROM laws WHERE cid=?',cid))
    check_rev(row)
    action=field('action')
    note=field('note',False)
    day=g.today.isoformat()
    file=None
    if status==fix and not g.biro and action=='Kirim revisi':
        file=upload()
        status=pending
    elif g.biro and status==pending and action=='Minta perbaikan':
        note=field('note')
        status=fix
    elif g.biro and status==pending and action=='Setujui draf':
        flow=field('flow')
        require(flow in choices)
        status=ready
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
            require(action=='Simpan perkembangan')
            action=stages[step]
            step+=1
            note=field('note')
            file=upload(required=step==len(stages))
            status=active
            if step==len(stages):
                status,result=done,file
    else:
        abort(403)
    sql('UPDATE cases SET status=?,flow=?,step=?,result=?,rev=rev+1 WHERE id=?',status,flow,step,result,cid)
    sql('INSERT INTO events(cid,actor,day,action,note,pdf) VALUES(?,?,?,?,?,?)',cid,g.login,day,action,note,file)
    flash('Riwayat diperbarui.')
    return redirect(request.path)


@app.get('/evaluasi')
def evaluations():
    require(g.user)
    if not g.biro:
        return redirect('/evaluasi/'+g.login)
    rows=sql("""SELECT assessments.*,org FROM assessments JOIN users ON login=owner
                WHERE status!=? AND year=? ORDER BY org""",draft,g.today.year).fetchall()
    return render_template('queue.html',rows=rows)


@app.route('/evaluasi/<owner>',methods=['GET','POST'])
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
        history=sql('SELECT day,status,actor FROM decisions WHERE owner=? AND year=? ORDER BY id DESC',owner,year).fetchall()
        return render_template('eval.html',org=user['org'],answers=answers,items=instrument,
                               status=status,rev=rev,history=history)
    check_rev({'rev':rev})
    action=field('action')
    if g.biro:
        require(status==review and action in ('Minta perbaikan','Verifikasi'))
        for i,a in enumerate(answers):
            a['correction']=field(f'correction{i}',False)
        marked=any(a['correction'] for a in answers)
        require(marked==(action=='Minta perbaikan'),400,'Isi catatan pada variabel yang perlu diperbaiki. Kosongkan semua catatan untuk verifikasi.')
        status=fix if marked else verified
    else:
        require(status in (draft,fix) and action in ('Simpan draf','Kirim penilaian','Kirim ulang'))
        for i,a in enumerate(answers):
            if status==fix and not a['correction']:
                continue
            level=field(f'level{i}',False)
            link=field(f'link{i}',False)
            require(level in ('','1','2','3','4','5'))
            if link:
                try:
                    url=urlsplit(link)
                    valid=url.scheme in ('http','https') and url.hostname
                except ValueError:
                    valid=False
                require(valid,400,f'Tautan variabel {i+1} tidak valid.')
            a.update(level=level,link=link,note=field(f'note{i}',False))
            if action!='Simpan draf':
                require(level and (link or instrument[i]['levels'][int(level)-1]['evidence'].lower().startswith('belum ada')),
                        400,f'Lengkapi tingkat dan bukti variabel {i+1}. Kembali untuk melengkapi isian.')
                a['correction']=''
        if action!='Simpan draf':
            status=review
    data=json.dumps(answers,ensure_ascii=False)
    sql('INSERT OR REPLACE INTO assessments VALUES(?,?,?,?,?)',owner,year,status,data,rev+1)
    if action!='Simpan draf':
        sql('INSERT INTO decisions(owner,year,day,actor,status,answers) VALUES(?,?,?,?,?,?)',
            owner,year,g.today.isoformat(),g.login,status,data)
    flash('Penilaian tersimpan · '+status)
    return redirect(request.path)


if __name__=='__main__':
    app.run(host='127.0.0.1',port=5050)
