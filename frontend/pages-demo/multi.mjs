import {preview} from 'vite'
import {createRequire} from 'node:module'
const {chromium}=createRequire(import.meta.url)('playwright')
const server=process.env.TEST_URL?null:await preview({configFile:'pages-demo/vite.config.mjs',preview:{host:'127.0.0.1',port:4492,strictPort:true}})
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']})
const ctx=await browser.newContext()
ctx.setDefaultTimeout(15000)
setTimeout(()=>{console.log("timeout");process.exit(1)},420000).unref()
const base=process.env.TEST_URL||'http://127.0.0.1:4492/sitakel/'
const p=await ctx.newPage(),b=await ctx.newPage(),v=await ctx.newPage()
const tabs=[p,b,v],errors=[]
tabs.forEach(t=>t.on('pageerror',e=>errors.push(e.message)))
const go=async(t,r,h)=>{await t.goto(base+'?peran='+r+'#'+h);await t.waitForTimeout(400)}
const btn=(t,s)=>t.getByRole('button',{name:s,exact:true}).first()
const click=async(t,s)=>{console.log(s);await btn(t,s).click()}
const pdf='pages-demo/contoh.pdf'
const wait=(t,s)=>t.getByText(s,{exact:true}).first().waitFor()
const sample=base+'contoh.pdf'
try{
if(!process.env.EVAL_ONLY){
await Promise.all([go(p,'opd','tracking'),go(b,'biro','tracking'),go(v,'publik','laws')])
await b.locator('aside .longLabel').first().waitFor({state:'attached'})
const nav = await b.locator('aside .longLabel').allTextContents()
if(nav.join('|')!=='Dashboard|Data kelembagaan|Penataan kelembagaan|Evaluasi kelembagaan')throw Error('Menu Biro '+nav)
await b.locator('aside button').filter({hasText:'Dashboard'}).click()
await wait(b,'Dashboard Biro Organisasi')
await wait(b,'2 OPD · 1 UPTD')
await wait(b,'1 Perda · 1 Pergub')
await click(b,'Perbarui data')
await wait(b,'2 OPD · 1 UPTD')
await b.locator('aside button').filter({hasText:'Data kelembagaan'}).click()
for(const label of ['Perda & Pergub','Tanya SITAKEL','Daftar instansi']){
 await b.locator('.bureauData').getByRole('button',{name:label}).click()
 await b.locator('.bureauData button[aria-current]').filter({hasText:label}).waitFor()
}
await click(b,'Penataan kelembagaan')
await click(p,'Buat pengajuan')
await p.fill('[name=title]','Demo A');await p.fill('[name=summary]','Demo tugas');await p.setInputFiles('[name=pdf]',pdf)
await click(p,'Kirim pengajuan')
await btn(b,'Minta perbaikan').waitFor()
const href=await b.getByRole('link',{name:/Periksa draf/}).first().getAttribute('href')
if(!href?.startsWith('blob:'))throw Error('PDF not synced '+href)
await click(b,'Minta perbaikan');await b.fill('[name=note]','Koreksi');await click(b,'Kirim catatan')
await click(p,'Kirim versi perbaikan');await p.setInputFiles('[name=pdf]',pdf);await click(p,'Kirim versi perbaikan')
await click(b,'Setujui draf');await b.check('[name=confirmed]');await click(b,'Setujui draf')
await click(b,'Catat pencetakan');await click(b,'Catat pencetakan')
await click(b,'Catat perkembangan');await b.fill('[name=note]','Masih diperiksa');await click(b,'Simpan catatan')
for(let i=0;i<5;i++){
 await click(b,'Catat perkembangan')
 await b.fill('[name=note]','Tahap '+(i+1))
 await b.getByText('Tahap ini sudah selesai').click()
 if(i===4)await b.setInputFiles('[name=pdf]',pdf)
 await click(b,'Selesaikan tahap')
}
await click(b,'Arsipkan ke Perda/Pergub')
await b.selectOption('[name=kind]','Pergub');await b.fill('[name=number]','101');await b.fill('[name=year]','2026');await b.fill('[name=title]','Demo Publik');await b.selectOption('[name=visibility]','Draf');await click(b,'Simpan')
await b.getByText(/Demo Publik/).first().waitFor()
if(await v.getByText(/Demo Publik/).count())throw Error('Draft public')
await click(b,'Kelola');await b.selectOption('[name=visibility]','Terbit');await click(b,'Simpan')
await v.getByText(/101 Tahun 2026 · Demo Publik/).first().waitFor()
await v.reload();await v.getByText(/101 Tahun 2026 · Demo Publik/).first().waitFor()
console.log('OK: PDF, OPD/Biro revisi, cetak, lima tahap, arsip draf, publikasi dan reload')
}
await Promise.all([go(b,'biro','eval'),go(p,'opd','eval')])
await p.locator('input[name=level][value="3"]').check({force:true}).catch(()=>p.locator('label:has(input[name=level])').nth(2).click())
await p.fill('input[type=url]',sample)
await click(p,'Simpan draf');await p.waitForTimeout(500);await p.reload()
await click(p,'Kirim penilaian');await click(p,'Konfirmasi kirim penilaian')
await click(b,'Mulai verifikasi');await click(b,'Catat perbaikan variabel');await click(b,'Tautan bermasalah');await click(b,'Simpan catatan');await click(b,'Simpan pemeriksaan');await b.waitForTimeout(450)
await click(b,'← Daftar penilaian')
await wait(b,'0 sesuai · 1 perlu perbaikan · 10 belum diperiksa')
await click(b,'Lanjutkan verifikasi')
await click(b,'Kembalikan ke OPD');await click(b,'Konfirmasi minta perbaikan')
await p.fill('input[type=url]',sample+'#page=1');await click(p,'Kirim ulang');await click(p,'Konfirmasi kirim ulang')
await btn(b,'Catat perbaikan variabel').waitFor()
await click(b,'Putuskan verifikasi')
await wait(b,'Periksa bukti dan tandai variabel ini terlebih dahulu.')
for(let i=0;i<11;i++){
 console.log('Variabel',i+1); await b.locator('.stepsNav button').nth(i).click()
 await b.locator('.checkEvidence input').check()
 if(!i){
  await click(b,'Simpan pemeriksaan')
  await wait(b,'Pemeriksaan tim tersimpan · keputusan belum dikirim')
  await click(b,'← Daftar penilaian')
  await wait(b,'1 sesuai · 0 perlu perbaikan · 10 belum diperiksa')
  await click(b,'Dashboard')
  await b.locator('.bureauPending').getByText('1 sesuai · 0 perlu perbaikan · 10 belum diperiksa').waitFor()
  for(const width of [390,820,1440]){
   await b.setViewportSize({width,height:1000})
   await b.waitForTimeout(450)
   if(await b.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error('Dashboard overflow '+width)
   if(process.env.DASHBOARD_PREVIEW)await b.screenshot({path:process.env.DASHBOARD_PREVIEW+'/biro-'+width+'.png',fullPage:true})
  }
  await b.locator('.pendingOrg').first().click()
  await b.locator('.stepsNav button').first().click()
  await b.locator('.checkEvidence input:checked').first().waitFor()
 }
}
await click(b,'Putuskan verifikasi');await click(b,'Konfirmasi verifikasi')
await wait(p,'Penilaian telah diverifikasi.')
await wait(b,'Penilaian telah diverifikasi.')
await click(b,'Rekap penilaian')
await btn(b,'Kembali ke penilaian').waitFor()
console.log('OK: menu, koreksi, progres tim, validasi 11 variabel, keputusan dan rekap')
console.log('OK: draft, evaluasi OPD, simpan pemeriksaan, koreksi, kirim ulang, Biro menerima')
}catch(e){console.log(e.message);for(let t of tabs)console.log((await t.innerText('body',{timeout:1500})).slice(-300));process.exitCode=1}
finally{console.log(errors);await browser.close();server?.httpServer.close();process.exit(process.exitCode||errors.length?1:0)}
