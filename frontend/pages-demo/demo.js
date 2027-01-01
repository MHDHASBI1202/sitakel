import items from '../../instrument.json'
const key='sitakel-demo-1'
const org='Dinas Kehutanan', day=new Date().toLocaleDateString('sv-SE'),year=+day.slice(0,4)
const route=['Biro Hukum · penyusunan rancangan','Kemenkumham · harmonisasi','Kemendagri · fasilitasi','Penandatanganan Gubernur','Produk hukum ditetapkan']
const flows={'Perangkat daerah':{'Penyusunan Perda/Pergub':route,'Rekomendasi dan penyusunan Perda/Pergub':['Rekomendasi Mendagri',...route]},UPTD:{'Persetujuan Mendagri':['Persetujuan Mendagri','Persetujuan diterima'],'Persetujuan dan penyusunan Perda/Pergub':['Persetujuan Mendagri',...route]}}
const demoPdf=new URL('contoh.pdf',document.baseURI).href
items.forEach(i=>i.levels.forEach(l=>l.requires_link=!/^(belum ada|tanpa dokumen yang dipersyaratkan|tanpa dukungan data \/ dokumen)/i.test(l.evidence.trim())))
function seed(){
 return {next:20,profiles:[{id:1,title:org,kind:'Perangkat daerah',address:'Padang (simulasi)',duties:'Pengelolaan kehutanan',basis:'Dokumen contoh',public:1},{id:2,title:'Balai Bibit Rimba',kind:'UPTD',address:'Agam (simulasi)',duties:'Pembibitan tanaman',basis:'Dokumen contoh',parent_id:1,parent:org,public:1}],
 arsip:[{id:3,title:'Contoh Penataan Organisasi',kind:'Pergub',number:'37',year:2025,pdf:1,public:1},{id:4,title:'Contoh Pembentukan Perangkat Daerah',kind:'Perda',number:'12',year:2024,pdf:1,public:1}],cases:[],
 evaluation:{org,rev:1,status:'Draf',history:[],answers:items.map((_,i)=>({level:i?i%2?'3':'2':'',link:i?demoPdf:'',correction:'',checked:'',note:''}))}}
}
const urls=new Map([[1,demoPdf]])
export const pdfUrl=id=>urls.get(id)
const db=new Promise((resolve,reject)=>{
 const req=indexedDB.open(key,1)
 req.onupgradeneeded=()=>req.result.createObjectStore('files')
 req.onsuccess=()=>resolve(req.result)
 req.onerror=()=>reject(req.error)
})
async function files(fn){
 const tx=(await db).transaction('files','readwrite')
 fn(tx.objectStore('files'))
 return new Promise((resolve,reject)=>{tx.oncomplete=resolve;tx.onabort=()=>reject(Error('Penyimpanan browser penuh.'))})
}

// One shared database per browser profile. Keep each role in its own tab.
let ready=syncFiles()
function syncFiles(){
 return files(s=>{const q=s.openCursor();q.onsuccess=()=>{
  const c=q.result
  if(!c)return
  if(!urls.has(c.key))urls.set(c.key,URL.createObjectURL(c.value))
  c.continue()
 }})
}
function data(raw){
 const d=JSON.parse(raw||'null')||seed()
 if(!d.accounts){
  d.profiles.push({id:d.next++,title:'Dinas Pendidikan',kind:'Perangkat daerah',public:0,address:'Padang (simulasi)',duties:'Pendidikan',basis:'Dokumen contoh'})
  d.accounts=[{login:'biro',role:'biro',manage_accounts:true},{login:'opd',role:'opd',profile_id:1}]
    .map(x=>({...x,account_rev:1,active:true,must_change:false}))
  d.evaluations=[{...d.evaluation,owner:'opd'}]
  delete d.evaluation
 }
 if(!d.teamVersion){
  if(!d.accounts.some(u=>u.login==='tim.biro'))
   d.accounts.push({login:'tim.biro',role:'biro',active:true,account_rev:1,must_change:false,manage_accounts:false})
  d.teamVersion=1
 }
 for(const u of d.accounts)u.org=d.profiles.find(x=>x.id===u.profile_id)?.title||'Biro Organisasi'
 // Existing demo records used an operator login. Resolve the OPD before changing accounts.
 for(const a of d.evaluations){
  a.profile_id??=d.accounts.find(x=>x.login===a.owner)?.profile_id
  a.owner='@'+a.profile_id
  a.org=d.profiles.find(x=>x.id===a.profile_id)?.title||a.org
 }
 for(const c of d.cases)if(!c.internal)c.applicant_profile_id??=1
 return d
}
export const available=()=>data(localStorage.getItem(key)).accounts.filter(x=>x.active)
function enter(login){
 const u=available().find(x=>x.login===login)
 if(u){
  sessionStorage.setItem(key,login)
  sessionStorage.setItem(key+'-rev',u.account_rev)
 }else{
  sessionStorage.removeItem(key)
  sessionStorage.removeItem(key+'-rev')
 }
}
function current(d){
 const login=sessionStorage.getItem(key)
 const u=d.accounts.find(x=>x.login===login&&x.active)
 if(login&&(!u||u.account_rev!==Number(sessionStorage.getItem(key+'-rev')||1))){
  enter(null);location.replace(location.pathname);return null
 }
 return u||null
}
const listeners=new Set()
export function subscribe(path,fn){
 const section=path.split(/[?\/]/)[0]
 const run=changed=>{
 if(changed.has(section)||section==='results'&&changed.has('evaluasi')||
 section==='popular'&&changed.has('arsip')||section==='penataan'&&changed.has('arsip'))fn()
 }
 listeners.add(run)
 return ()=>listeners.delete(run)
}
let seen=localStorage.getItem(key)
function receive(){
 const raw=localStorage.getItem(key)
 if(raw===seen)return
 const before=JSON.parse(seen||'null')||seed()
 seen=raw
 if(!raw){location.reload();return}
 const now=data(raw);current(now)
 const changed=new Set()
 for(const [field,group] of Object.entries({profiles:'profiles',arsip:'arsip',cases:'penataan',evaluations:'evaluasi',accounts:'accounts'})){
 if(JSON.stringify(before[field])!==JSON.stringify(now[field]))changed.add(group)
 }
 if(changed.has('profiles')){changed.add('accounts');changed.add('penataan')}
 if(changed.has('accounts'))changed.add('evaluasi')
 if(!changed.size)return
 ready=ready.then(syncFiles)
 ready.then(()=>{
 for(const fn of listeners)fn(changed)
 const status=document.getElementById('sync-info')
 if(status)status.textContent='Tersinkron • '+new Date().toLocaleTimeString('id-ID')
 })
}
window.addEventListener('storage',e=>{if(!e.key||e.key===key)receive()})
window.addEventListener('pageshow',receive)
window.addEventListener('focus',receive)
document.addEventListener('visibilitychange',()=>{if(!document.hidden)receive()})
const roleParam=new URL(location.href).searchParams.get('peran')
if(['biro','opd','publik'].includes(roleParam)){
 enter(roleParam==='opd'?available().find(u=>u.profile_id===1)?.login:roleParam)
 history.replaceState(null,'',location.pathname+location.hash)
}
function exclusive(fn){
 if(navigator.locks)return navigator.locks.request(key,fn)
 return fn()
}
export async function api(url,body){
 const task=async()=>{
 receive()
 await ready
 try{return await request(url,body)}
 catch(e){if(e.name==='QuotaExceededError')throw Error('Penyimpanan penuh. Perkecil PDF dan coba lagi.');throw e}
 }
 return body?exclusive(task):task()
}
export function choose(role){
 enter(role)
 history.replaceState(null,'',location.pathname);location.reload()
}
export async function reset(){
 if(confirm('Hapus semua data dan PDF demo SITAKEL di browser ini?')){
 await exclusive(async()=>{await files(s=>s.clear());localStorage.removeItem(key)});choose('')
 }
}
const check=(ok,msg='Periksa kembali isian.')=>{if(!ok)throw Error(msg)}
async function request(url,body){
 const u=new URL(url,'https://demo.invalid/'),[,path,part]=u.pathname.split('/')
 const original=localStorage.getItem(key)
 const d=data(original),user=current(d),b=user?.role==='biro'
 const f=Object.fromEntries(body||[]), action=f.action
 function save(result){
 check(localStorage.getItem(key)===original,'Data berubah di tab lain. Periksa dan simpan ulang.')
 const raw=JSON.stringify(d)
 localStorage.setItem(key,raw);seen=raw
 return result
 }
 async function upload(file){
 if(!file?.size)return undefined
 check(file.size<=10485760 && (await file.slice(0,5).text())==='%PDF-','Pilih PDF contoh maksimal 10 MB.')
 const id=Date.now()*1000+Math.floor(Math.random()*1000)
 await files(s=>s.put(file,id));urls.set(id,URL.createObjectURL(file));return id
 }
 if(path==='session')return {user,today:day,csrf:'demo'}
 if(path==='keluar'){enter(null);return {}}
 if(path==='password'&&body&&user){
  user.must_change=false;user.account_rev++
  const result=save({});enter(null);return result
 }
 check(!user?.must_change,'Simulasikan penggantian sandi dahulu.')
 if(path==='accounts'){
  check(user?.manage_accounts,'Hanya administrator.')
  const profiles=d.profiles.filter(x=>x.kind==='Perangkat daerah'&&!d.accounts.some(y=>y.active&&y.profile_id===x.id))
  if(!body)return {rows:d.accounts,profiles}
  const login=f.login.trim()
  const target=d.accounts.find(x=>x.login===login)
  if(action==='create'){
   check(!target&&/^[a-z][a-z0-9._-]{2,39}$/.test(login),'Nama akun tidak valid atau sudah terpakai.')
   check(['opd','biro'].includes(f.role))
   const profile_id=f.role==='opd'?+f.profile_id:null
   if(f.role==='opd'){
    check(profiles.some(x=>x.id===profile_id),'Pilih OPD yang belum memiliki akun.')
    if(!d.evaluations.some(a=>a.profile_id===profile_id))
     d.evaluations.push({...seed().evaluation,profile_id,owner:'@'+profile_id,answers:items.map(()=>({level:'',link:'',note:'',checked:'',correction:''}))})
   }
   d.accounts.push({login,role:f.role,profile_id,account_rev:1,active:true,must_change:true,manage_accounts:false})
  }else{
   check(target&&!target.manage_accounts&&target.account_rev===+f.rev,'Data berubah. Buka ulang daftar akun.')
   check(['activate','deactivate','reset'].includes(action))
   if(action==='activate'&&target.role==='opd')
    check(!d.accounts.some(u=>u!==target&&u.active&&u.profile_id===target.profile_id),'OPD ini sudah memiliki operator aktif.')
   if(action==='reset')target.must_change=true
   else target.active=action==='activate'
   target.account_rev++
  }
  return save({})
 }
 if(path==='arsip'||path==='profiles'){
 const rows=d[path]
 if(!body){
 const internal=b&&!u.searchParams.has('public')
 const visible=rows.filter(x=>internal||x.public)
 if(path!=='profiles'||internal)return visible
 return visible.map(x=>({...x,law_ids:(x.law_ids||[]).filter(id=>d.arsip.some(l=>l.id===id&&l.public))}))
 }
 check(b)
 const old=rows.find(x=>x.id===+f.id)
 check(!f.id||old&&old.rev===Number(f.version||0) || old && !old.rev && !Number(f.version),'Arsip atau profil sudah berubah. Buka kembali sebelum menyimpan.')
 const x={...old,rev:(old?.rev||0)+1,id:old?.id||d.next++,title:f.title,kind:f.kind,public:+(f.visibility==='Terbit')}
 if(path==='arsip'){
 const c=d.cases.find(c=>c.id===+f.cid)
 check(!c||!rows.some(y=>y.cid===c.id),'Kasus ini sudah diarsipkan.')
 Object.assign(x,{cid:c?.id||old?.cid,number:f.number,year:+f.year,pdf:c?.result||await upload(f.pdf)||old?.pdf})
 check(x.pdf && !rows.some(y=>y.id!==x.id&&y.kind===x.kind&&y.number===x.number&&y.year===x.year),'PDF belum tersedia atau nomor peraturan sudah ada.')
 }else{
 check(x.kind!=='UPTD'||!d.accounts.some(y=>y.profile_id===x.id),'OPD masih memiliki akun.')
 if(f.sync_laws==='1'){
 x.law_ids=[...new Set(body.getAll('law_ids').map(Number))]
 check(x.law_ids.every(id=>d.arsip.some(l=>l.id===id)),'Regulasi tidak ditemukan.')
 }
 check(!old||old.title===x.title||f.basis?.trim()||x.law_ids?.length,'Lengkapi dasar Perda atau Pergub untuk perubahan nama.')
 const parent=rows.find(x=>x.id===+f.parent_id)
 check(!old||old.kind===x.kind||!d.cases.some(c=>c.profile_id===x.id),'Jenis profil sudah terikat pengajuan.')
 if(x.kind==='UPTD'){
  check(parent?.kind==='Perangkat daerah'&&parent.id!==x.id,'Pilih induk OPD.')
  check(!d.cases.some(c=>c.profile_id===x.id&&!c.internal&&c.applicant_profile_id!==parent.id),'Induk berbeda dari pengajuan yang tertaut.')
 }
 check(x.public||!rows.some(y=>y.parent_id===x.id&&y.public),'Induk masih memiliki UPTD yang terbit.')
 check(!x.public||x.kind!=='UPTD'||parent?.public,'Terbitkan induk terlebih dahulu.')
 Object.assign(x,{address:f.address,duties:f.duties,basis:f.basis,parent_id:parent?.id,parent:parent?.title})
 for(const child of rows.filter(y=>y.parent_id===x.id))child.parent=x.title
 }
 if(old)Object.assign(old,x);else rows.unshift(x)
 return save({id:x.id})
 }
 if(['search','popular','chat'].includes(path)){
 if(path==='popular')return d.arsip.filter(x=>x.public&&x.total).sort((a,b)=>b.total-a.total)
 const q=f.q.toLowerCase(),nums=q.match(/\d+/g)||[],outside=/denda|gugat|sanksi|cuaca|password|pribadi|tafsir/.test(q)
 const tokens=q.match(/[a-z]{4,}/g)||[]
 const found=outside?[]:[...d.arsip,...d.profiles].filter(x=>x.public&&
 (!q.includes('pergub')||x.kind==='Pergub')&&(!q.includes('perda')||x.kind==='Perda')&&
 (!q.includes('induk')||x.parent)&&nums.every(n=>+n===x.year||+n===+x.number)&&
 (nums.length||tokens.some(t=>(x.title+' '+x.kind).toLowerCase().includes(t))||x.title.toLowerCase().includes(q)))
 for(const x of found)if(x.pdf)x.total=(x.total||0)+1
 return save(path==='search'?found:{items:found,engine:'Simulasi lokal • tanpa Rasa',message:outside?'Demo hanya mencari peraturan dan profil publik.':found[0]?.parent?'Induk: '+found[0].parent:found.length?'Ditemukan '+found.length+' sumber.':'Coba nomor peraturan atau nama instansi.'})
 }
 check(user,'Pilih peran demo dahulu.')
 const visible=c=>b||(!c.internal&&(c.applicant_profile_id??1)===user.profile_id)
 function view({events,...c}){return b?c:{...c,status:c.approved?'Draf disetujui':c.status,flow:null,step:0,result:null}}
 if(path==='penataan'){
 if(!part&&!body)return {rows:d.cases.filter(visible).map(view),flows,targets:d.profiles.filter(x=>b||x.id===user.profile_id||x.parent_id===user.profile_id)}
 const event={actor:user.login,sender:user.org,day:f.day||day,note:f.note||'',id:d.next++,action:action||'Draf awal'}
 if(!part){
 event.pdf=await upload(f.pdf);event.extra=await upload(f.extra);check(event.pdf)
 const target=d.profiles.find(x=>x.id===+f.profile_id)
 check(!target||target.kind===f.kind&&(b||target.id===user.profile_id||target.parent_id===user.profile_id))
 const subject_name=target?.title||f.subject_name?.trim()
 check(subject_name,'Pilih objek atau isi nama unit.')
 const c={id:d.next++,internal:b,org:b?'Register internal Biro':user.org,subject_name,created_by:user.login,applicant_profile_id:user.profile_id,profile_id:target?.id,source:b?'BIRO':'OPD',title:f.title,kind:f.kind,summary:f.summary,status:'Menunggu pemeriksaan',step:0,rev:1,created:day,events:[event]}
 d.cases.unshift(c);return save({id:c.id})
 }
 const c=d.cases.find(x=>x.id===+part&&visible(x));check(c)
 const choices=flows[c.kind],stages=choices[c.flow]||[]
 const links=b&&c.status==='Selesai'&&c.kind==='UPTD'&&!c.profile_id?
  d.profiles.filter(t=>t.kind==='UPTD'&&t.parent_id&&(c.internal||t.parent_id===c.applicant_profile_id)):[]
 if(!body)return {links,linked:b&&d.profiles.find(t=>t.id===c.profile_id)?.title,c:view(c),choices:b?choices:{},stages:b?stages:[],law:b?d.arsip.find(x=>x.cid===c.id):null,events:c.events.filter(e=>b||['Draf awal','Minta perbaikan','Kirim revisi','Setujui draf'].includes(e.action)||!c.approved&&e.action==='Tidak dilanjutkan')}
 check(c.rev===+f.rev,'Muat ulang kasus ini.')
 check(b||action==='Kirim revisi','Hanya Biro dapat memproses usulan.')
 check(!['Selesai','Tidak dilanjutkan'].includes(c.status)||action==='Tautkan UPTD')
 event.pdf=await upload(f.pdf)
 if(action==='Tautkan UPTD'){
  const profile=links.find(t=>t.id===+f.profile_id)
  check(profile,'Profil UPTD atau induknya tidak sesuai.')
  c.profile_id=profile.id
  event.note=profile.title
 }else if(action==='Kirim revisi'){check(b===!!c.internal&&c.status==='Perlu perbaikan'&&event.pdf);c.status='Menunggu pemeriksaan'}
 else if(action==='Minta perbaikan')c.status='Perlu perbaikan'
 else if(action==='Setujui draf'){c.flow=f.flow;c.approved=c.events.find(e=>['Draf awal','Kirim revisi'].includes(e.action)).pdf;c.status='Draf disetujui'}
 else if(action==='Catat pencetakan')c.status='Siap diteruskan'
 else if(action==='Tidak dilanjutkan')c.status=action
 else {
 check(stages[c.step]===f.stage)
 c.status='Dalam proses'
 if(action==='Simpan catatan tahap')event.action='Proses · '+f.stage
 else {event.action=f.stage;if(++c.step===stages.length){check(event.pdf);c.result=event.pdf;c.status='Selesai'}}
 }
 c.events.unshift(event);c.rev++;return save({id:c.id})
 }
 if(path==='evaluasi'){
 if(!part){
 return d.evaluations.filter(a=>b?a.status!=='Draf':a.profile_id===user.profile_id).map(a=>{
 const progress=b&&a.status==='Menunggu verifikasi'?{
 accepted:a.answers.filter(x=>x.checked==='yes'&&!x.correction).length,
 flagged:a.answers.filter(x=>x.correction).length,total:items.length}:undefined
 return {org:a.org,owner:a.owner,status:a.status,progress}
 })
 }
 const a=d.evaluations.find(x=>b?x.owner===part:x.profile_id===user.profile_id)
 check(a&&(b?a.status!=='Draf':part===user.login))
 if(!body){
 if(!b)return {...a,reviewLog:undefined,items,reviewSaved:false,answers:a.answers.map(({reviewer,reviewed_at,...x})=>
  a.status==='Menunggu verifikasi'?{...x,checked:'',correction:''}:x)}
 return {...a,items}
 }
 check(b?a.status==='Menunggu verifikasi':['Draf','Perlu perbaikan'].includes(a.status),'Status sudah berubah. Muat ulang penilaian.')
 check(a.rev===+f.rev,'Muat ulang evaluasi.')
 a.answers.forEach((x,i)=>{
 if(b){
  const correction=f['correction'+i]||'',checked=correction?'':f['checked'+i]||''
  if((x.checked||'')!==checked||(x.correction||'')!==correction){
   const reviewed_at=new Date().toLocaleString('id-ID',{timeZone:'Asia/Jakarta',dateStyle:'short',timeStyle:'short'})
   Object.assign(x,{checked,correction,reviewer:user.login,reviewed_at})
   a.reviewLog??=[]
   a.reviewLog.push({variable:i+1,checked,correction,actor:user.login,reviewed_at,rev:a.rev+1})
  }
 }
 else if(a.status==='Draf'||x.correction){
 for(const k of ['level','link','note'])x[k]=f[k+i]||''
 if(x.link)check(/^https?:\/\//i.test(x.link),'Gunakan tautan http atau https.')
 if(action!=='Simpan draf'){
  x.correction=''
  delete x.reviewer
  delete x.reviewed_at
 }
 x.checked=''
 }
 })
 if(action==='Verifikasi')check(a.answers.every(x=>x.checked==='yes'&&!x.correction),'Periksa semua variabel terlebih dahulu.')
 if(action==='Minta perbaikan')check(a.answers.some(x=>x.correction),'Tandai variabel terlebih dahulu.')
 a.reviewSaved=action==='Simpan pemeriksaan'
 if(!a.reviewSaved&&action!=='Simpan draf'){
 a.status=b?(action==='Verifikasi'?'Terverifikasi':'Perlu perbaikan'):'Menunggu verifikasi'
 a.history.unshift({actor:user.login,day,status:a.status,corrections:a.answers.flatMap((x,index)=>x.correction?[{index,note:x.correction}]:[])})
 }
 return save({rev:++a.rev,answers:b?a.answers:undefined})
 }
 if(path==='results'){
 check(!body,'Publikasi tidak tersedia di demo.')
 const progress=d.evaluations.filter(a=>a.status!=='Draf'||d.accounts.some(u=>u.active&&u.profile_id===a.profile_id)).map(a=>{
 const levels=a.answers.map(x=>+x.level),score=levels.reduce((s,x)=>s+x,0),stage=Math.min(...levels),labels=['Sangat rendah','Rendah','Sedang','Tinggi','Sangat tinggi'],band=1+[19,28,37,46].filter(x=>score>x).length
 const result=a.status==='Terverifikasi'?{score,category:labels[band-1],stage,level:labels[stage-1],limited:stage<band,lowest:levels.flatMap((x,i)=>x===stage?[i+1]:[])}:null
 return {org:a.org,status:a.status,result}
 })
 const done=progress.filter(x=>x.result),count=done.length,total=done.reduce((sum,x)=>sum+x.result.score,0)
 return {year,periods:[year],opened:false,scores:[],...(b?{version:'Simulasi',progress,aggregate:count&&count===progress.length?{count,total,average:(total/count).toFixed(2)}:null,reason:'Peringkat belum dibuka dalam demo.'}:{})}
 }
 throw Error('Fitur ini belum tersedia di demo.')
}
