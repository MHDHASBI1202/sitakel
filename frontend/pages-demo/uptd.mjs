import {preview} from 'vite'
import {createRequire} from 'node:module'
const {chromium}=createRequire(import.meta.url)('playwright')
const server=process.env.TEST_URL?null:await preview({configFile:'pages-demo/vite.config.mjs',preview:{host:'127.0.0.1',port:4496,strictPort:true}})
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']})
const ctx=await browser.newContext()
ctx.setDefaultTimeout(15000)
setTimeout(()=>{console.log("timeout");process.exit(1)},420000).unref()
const base=process.env.TEST_URL||'http://127.0.0.1:4496/sitakel/'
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
 await Promise.all([go(p,'opd','tracking'),go(b,'biro','tracking')])
 await click(p,'Buat pengajuan')
 await p.selectOption('[name=kind]','UPTD')
 await p.fill('[name=subject_name]','Usulan Balai Bibit')
 await p.fill('[name=title]','Pembentukan UPTD')
 await p.fill('[name=summary]','Pengajuan contoh')
 await p.setInputFiles('[name=pdf]',pdf)
 await click(p,'Kirim pengajuan')
 await click(b,'Setujui draf');await b.check('[name=confirmed]')
 await b.selectOption('[name=flow]',{label:'Persetujuan Mendagri'})
 await click(b,'Setujui draf')
 await click(b,'Catat pencetakan');await click(b,'Catat pencetakan')
 for(let i=0;i<2;i++){
  await click(b,'Catat perkembangan')
  await b.fill('[name=note]','Tahap '+(i+1))
  await b.getByText('Tahap ini sudah selesai').click()
  if(i===1)await b.setInputFiles('[name=pdf]',pdf)
  await click(b,'Selesaikan tahap')
 }
 await b.getByText('Tautkan profil UPTD',{exact:true}).click()
 await b.selectOption('#caseDetail [name=profile_id]',{label:'Balai Bibit Rimba · Dinas Kehutanan'})
 await click(b,'Tautkan UPTD')
 await wait(b,'Profil tertaut · Balai Bibit Rimba')
 await b.reload()
 await wait(b,'Profil tertaut · Balai Bibit Rimba')
 const c=await b.evaluate(()=>JSON.parse(localStorage.getItem('sitakel-demo-1')).cases[0])
 if(c.status!=='Selesai'||c.subject_name!=='Usulan Balai Bibit'||c.profile_id!==2||c.events[0].actor!=='biro')throw Error('Incorrect link')
 if(await p.getByText('Tautkan profil UPTD').count())throw Error('Private link action')
 console.log('OK UPTD, original name, profile and reload')
 if(errors.length)throw Error(errors.join())
}catch(e){
 for(const t of tabs)console.log((await t.innerText('body')).slice(-520))
 throw e
}finally{await browser.close();await server?.close()}
