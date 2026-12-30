import {preview} from 'vite'
import {createRequire} from 'node:module'
const {chromium}=createRequire(import.meta.url)('playwright')
const server=await preview({configFile:'pages-demo/vite.config.mjs',preview:{host:'127.0.0.1',port:4437,strictPort:true}})
const browser=await chromium.launch({channel:'chrome',headless:true})
const ctx=await browser.newContext()
const p=await ctx.newPage()
p.setDefaultTimeout(3800)
let errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('requestfailed',r=>errors.push(r.url()))
const go=async(hash='')=>{await p.goto('http://127.0.0.1:4437/sitakel/'+hash);await p.reload();await p.waitForTimeout(470)}
const click=async s=>p.getByRole('button',{name:s,exact:true}).first().click()
const choose=async s=>{await go();await click('Masuk');await click(s);await p.waitForTimeout(600)}
try{
await go()
console.log((await p.innerText('body')).slice(0,200))
await choose('OPD · Dinas Kehutanan')
await go('#tracking');await click('Buat pengajuan')
await p.fill('[name=title]','Demo A');await p.fill('[name=summary]','Demo tugas');await p.setInputFiles('[name=pdf]','pages-demo/dist/contoh.pdf')
await click('Kirim pengajuan');await p.waitForTimeout(500)
await p.getByText('Demo A',{exact:true}).first().waitFor()
await go('#eval');await p.getByText(/Lengkapi 1 variabel/).first().waitFor()
await p.locator('input[name=level][value="3"]').check({force:true}).catch(()=>p.locator('label:has(input[name=level])').nth(2).click())
await p.fill('input[type=url]','https://mhdhasbi1202.github.io/sitakel/contoh.pdf')
await click('Kirim penilaian');await click('Konfirmasi kirim penilaian');await p.waitForTimeout(600)
await click('Keluar');await p.waitForTimeout(600)
await choose('Biro Organisasi')
await go('#tracking');await click('Minta perbaikan')
await p.fill('[name=note]','Perbaiki');await click('Kirim catatan');await p.waitForTimeout(450)
await go('#eval');await click('Mulai verifikasi');await click('Catat perbaikan variabel');await click('Tautan bermasalah');await click('Simpan catatan');await click('Kembalikan ke OPD');await click('Konfirmasi minta perbaikan');await p.waitForTimeout(600)
await go('#laws');await click('Tambah dokumen')
await p.selectOption('[name=kind]','Pergub');await p.fill('[name=number]','101');await p.fill('[name=year]','2026');await p.fill('[name=title]','Demo Publik');await p.setInputFiles('[name=pdf]','pages-demo/dist/contoh.pdf');await p.selectOption('[name=visibility]','Terbit');await click('Simpan');await p.waitForTimeout(600)
await click('Keluar');await p.waitForTimeout(500);await go('#laws');await p.getByText(/101 Tahun 2026 · Demo Publik/).first().waitFor()
await choose('OPD · Dinas Kehutanan');await go('#eval');await p.fill('input[type=url]','https://mhdhasbi1202.github.io/sitakel/contoh.pdf#page=1');await click('Kirim ulang');await click('Konfirmasi kirim ulang');await p.waitForTimeout(500)
console.log('Roles, PDF, evaluation revision, case review and publication OK')
} catch(e){console.log(e.message,(await p.innerText('body')).slice(-630));process.exitCode=1}
finally{console.log(errors);await browser.close();server.httpServer.close();process.exit(process.exitCode||errors.length?1:0)}
