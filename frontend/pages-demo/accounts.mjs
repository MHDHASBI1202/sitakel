import {preview} from 'vite'
import {createRequire} from 'node:module'
const {chromium}=createRequire(import.meta.url)('playwright')
const server=process.env.TEST_URL?null:await preview({configFile:'pages-demo/vite.config.mjs',preview:{host:'127.0.0.1',port:4495,strictPort:true}})
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']})
const ctx=await browser.newContext()
ctx.setDefaultTimeout(15000)
setTimeout(()=>{console.log("timeout");process.exit(1)},420000).unref()
const base=process.env.TEST_URL||'http://127.0.0.1:4495/sitakel/'
const p=await ctx.newPage(),b=await ctx.newPage(),v=await ctx.newPage()
const tabs=[p,b,v],errors=[]
tabs.forEach(t=>t.on('pageerror',e=>errors.push(e.message)))
const go=async(t,r,h)=>{await t.goto(base+'?peran='+r+'#'+h);await t.waitForTimeout(400)}
const btn=(t,s)=>t.getByRole('button',{name:s,exact:true}).first()
const click=async(t,s)=>{console.log(s);await btn(t,s).click()}
const pdf='pages-demo/contoh.pdf'
const wait=(t,s)=>t.getByText(s,{exact:true}).first().waitFor()
const sample=base+'contoh.pdf'
const account='uji.opd · Dinas Pendidikan'
const row=b.locator('.accountLine').filter({hasText:'uji.opd'})
const manage=async label=>{
 await row.getByRole('button',{name:label,exact:true}).click()
 await click(b,label)
 await row.waitFor()
}
try{
 await go(b,'biro','tracking')
 await click(b,'Akun')
 await click(b,'Tambah akun')
 await b.fill('[name=login]','uji.opd')
 await b.selectOption('[name=profile_id]',{label:'Dinas Pendidikan'})
 await click(b,'Tambah akun')
 await row.waitFor()
 await go(p,'publik','')
 await click(p,'Masuk');await click(p,account)
 await click(p,'Simulasikan ganti sandi')
 await click(p,'Masuk');await click(p,account)
 await btn(p,'Akun').waitFor()
 await p.goto(base+'#tracking')
 await click(p,'Buat pengajuan')
 await p.fill('[name=title]','Usulan Pendidikan')
 await p.fill('[name=summary]','Contoh pengajuan')
 await p.setInputFiles('[name=pdf]',pdf)
 await click(p,'Kirim pengajuan')
 await p.getByText('Usulan Pendidikan').first().waitFor()
 await go(v,'opd','tracking')
 await btn(v,'Buat pengajuan').waitFor()
 if(await v.getByText('Usulan Pendidikan').count())throw Error('Cross OPD')
 await go(v,'biro','tracking')
 await v.getByText('Usulan Pendidikan').first().waitFor()
 const c=await p.evaluate(()=>JSON.parse(localStorage.getItem('sitakel-demo-1')).cases[0])
 if(c.created_by!=='uji.opd'||c.org!=='Dinas Pendidikan'||c.profile_id!==c.applicant_profile_id)throw Error('Identitas tidak sesuai')
 await manage('Nonaktifkan')
 await btn(p,'Masuk').waitFor()
 await click(p,'Masuk')
 await btn(p,'Biro Organisasi').waitFor()
 if(await btn(p,account).count())throw Error('Akun nonaktif')
 await manage('Aktifkan')
 await manage('Atur ulang sandi')
 await click(p,account)
 await btn(p,'Simulasikan ganti sandi').waitFor()
 if(errors.length)throw Error(errors.join())
 console.log('OK accounts, submission identity, isolation, revocation, reset')
}catch(e){
 for(const t of tabs)console.log((await t.innerText('body')).slice(-520))
 throw e
}finally{await browser.close();await server?.close()}
