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
 const now=JSON.parse(raw)
 const changed=new Set()
 for(const [field,group] of Object.entries({profiles:'profiles',arsip:'arsip',cases:'penataan',evaluation:'evaluasi'})){
 if(JSON.stringify(before[field])!==JSON.stringify(now[field]))changed.add(group)
 }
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
 if(roleParam==='publik')sessionStorage.removeItem(key)
 else sessionStorage.setItem(key,roleParam)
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
 if(role)sessionStorage.setItem(key,role)
 else sessionStorage.removeItem(key)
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
 const d=JSON.parse(original||'null')||seed()
 const role=sessionStorage.getItem(key),b=role==='biro',user=role?{role,login:role,org:b?'Biro Organisasi':org}:null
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
 if(path==='keluar'){sessionStorage.removeItem(key);return {}}
 if(path==='arsip'||path==='profiles'){
 const rows=d[path]
 if(!body)return rows.filter(x=>b&&!u.searchParams.has('public')||x.public)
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
 const parent=rows.find(x=>x.id===+f.parent_id)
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
 const visible=c=>b||!c.internal
 function view({events,...c}){return b?c:{...c,status:c.approved?'Draf disetujui':c.status,flow:null,step:0,result:null}}
 if(path==='penataan'){
 if(!part&&!body)return {rows:d.cases.filter(visible).map(view),flows,orgs:[{login:'opd',org}]}
 const event={sender:user.org,day:f.day||day,note:f.note||'',id:d.next++,action:action||'Draf awal'}
 if(!part){
 event.pdf=await upload(f.pdf);event.extra=await upload(f.extra);check(event.pdf)
 const c={id:d.next++,internal:b,org,title:f.title,kind:f.kind,summary:f.summary,status:'Menunggu pemeriksaan',step:0,rev:1,created:day,events:[event]}
 d.cases.unshift(c);return save({id:c.id})
 }
 const c=d.cases.find(x=>x.id===+part&&visible(x));check(c)
 const choices=flows[c.kind],stages=choices[c.flow]||[]
 if(!body)return {c:view(c),choices,stages:b?stages:[],law:b?d.arsip.find(x=>x.cid===c.id):null,events:c.events.filter(e=>b||['Draf awal','Minta perbaikan','Kirim revisi','Setujui draf'].includes(e.action)||!c.approved&&e.action==='Tidak dilanjutkan')}
 check(c.rev===+f.rev,'Muat ulang kasus ini.')
 event.pdf=await upload(f.pdf)
 if(action==='Kirim revisi'){check(event.pdf);c.status='Menunggu pemeriksaan'}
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
const a=d.evaluation
 if(path==='evaluasi'){
 if(!part){
 if(b&&a.status==='Draf')return []
 const progress=b&&a.status==='Menunggu verifikasi'?{
 accepted:a.answers.filter(x=>x.checked==='yes'&&!x.correction).length,
 flagged:a.answers.filter(x=>x.correction).length,total:items.length}:undefined
 return [{org,owner:'opd',status:a.status,progress}]
 }
 if(!body){
 if(!b && a.status==='Menunggu verifikasi')return {...a,items,reviewSaved:false,answers:a.answers.map(x=>({...x,checked:'',correction:''}))}
 return {...a,items}
 }
 check(b?a.status==='Menunggu verifikasi':['Draf','Perlu perbaikan'].includes(a.status),'Status sudah berubah. Muat ulang penilaian.')
 check(a.rev===+f.rev,'Muat ulang evaluasi.')
 a.answers.forEach((x,i)=>{
 if(b){x.correction=f['correction'+i]||'';x.checked=x.correction?'':f['checked'+i]||''}
 else if(a.status==='Draf'||x.correction){
 for(const k of ['level','link','note'])x[k]=f[k+i]||''
 if(x.link)check(/^https?:\/\//i.test(x.link),'Gunakan tautan http atau https.')
 if(action!=='Simpan draf')x.correction=''
 x.checked=''
 }
 })
 if(action==='Verifikasi')check(a.answers.every(x=>x.checked==='yes'&&!x.correction),'Periksa semua variabel terlebih dahulu.')
 if(action==='Minta perbaikan')check(a.answers.some(x=>x.correction),'Tandai variabel terlebih dahulu.')
 a.reviewSaved=action==='Simpan pemeriksaan'
 if(!a.reviewSaved&&action!=='Simpan draf'){
 a.status=b?(action==='Verifikasi'?'Terverifikasi':'Perlu perbaikan'):'Menunggu verifikasi'
 a.history.unshift({actor:user.org,day,status:a.status,corrections:a.answers.flatMap((x,index)=>x.correction?[{index,note:x.correction}]:[])})
 }
 return save({rev:++a.rev})
 }
 if(path==='results'){
 const levels=a.answers.map(x=>+x.level),score=levels.reduce((s,x)=>s+x,0),stage=Math.min(...levels),labels=['Sangat rendah','Rendah','Sedang','Tinggi','Sangat tinggi'],band=1+[19,28,37,46].filter(x=>score>x).length
 const result=a.status==='Terverifikasi'?{score,category:labels[band-1],stage,level:labels[stage-1],limited:stage<band,lowest:levels.flatMap((x,i)=>x===stage?[i+1]:[])}:null
 return {year,periods:[year],opened:false,scores:[],...(b?{version:'Simulasi',progress:[{org,status:a.status,result}],aggregate:result?{count:1,total:score,average:score.toFixed(2)}:null,reason:'Peringkat belum dibuka dalam demo.'}:{})}
 }
 throw Error('Fitur ini belum tersedia di demo.')
}
