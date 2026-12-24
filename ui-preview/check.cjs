const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const fs=require('fs'),assert=require('assert');
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-background-networking']})
try{
let empty=true,role='',errors=[]
const page=await b.newPage({viewport:{width:1366,height:875}})
page.setDefaultTimeout(3500)
page.on("pageerror",e=>{console.log(e.message);errors.push(e.message)})
const profiles=['Dinas Kesehatan','Dinas Pendidikan','Balai Pengujian','Biro Organisasi','Dinas Perhubungan','Balai Pengawasan Mutu'].map((title,i)=>({id:3+i,title,kind:i%3===2?'UPTD':'Perangkat daerah',address:'Padang, Sumatera Barat',public:1}))
await page.route('**/*',route=>{
 const path=new URL(route.request().url()).pathname
 if(!path.startsWith('/api/'))return route.fulfill({path:'dist'+(path==='/'?'/index.html':path)})
 const data={session:{user:role?{org:role==='biro'?'Biro Organisasi':'Dinas Kesehatan',role,login:role}:null,today:'2026-12-18',csrf:'test'},profiles:empty?[]:profiles,arsip:[{id:4,kind:'Pergub',number:'36',year:2025,title:'Susunan organisasi dan tata kerja perangkat daerah',pdf:1,public:1}],penataan:{rows:[],orgs:[],flows:{}},evaluasi:[],chat:{message:'Contoh jawaban',items:[],engine:'Rasa NLU'}}
 return route.fulfill({json:data[path.slice(5)]||[]})})
async function snap(file,width=1366){
 await page.setViewportSize({width,height:width<640?850:875})
 await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(150)
 const extra=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth)
 console.log(file,extra)
 if(extra>0)errors.push(file)
 await page.screenshot({path:'../ui-preview/'+file+'.png',fullPage:true})
}
await page.goto('http://sitakel.test/')
await page.waitForSelector('.emptyArt')
await snap('direktori');await snap('ponsel',390);await snap('tablet',820);await snap('mini',320);await snap('laptop',1024)
await page.getByText('Masuk',{exact:true}).click()
await page.waitForSelector('[role=dialog]');await snap('masuk',1024);await page.keyboard.press('Escape')
empty=false
await page.reload();await page.waitForSelector('.tileList .item')
await snap('katalog')
await page.locator('.sortBtn').click();assert.equal(await page.locator('.tileList .item b').first().innerText(),'Balai Pengawasan Mutu')
await page.locator('.types button').last().click()
assert.equal(await page.locator('.tileList .item').count(),2)
await page.getByLabel('Tampilan daftar').click()
await page.locator('.directorySearch input').fill('Mutu')
assert.equal(await page.locator('.lineList .item').count(),1)
await page.getByText('Lihat profil').click()
await page.waitForSelector('[role=dialog]');await page.keyboard.press('Escape')
await page.locator('nav button').nth(1).click()
await page.waitForSelector('.lineList .item')
assert.equal(await page.getByText('Kelola',{exact:true}).count(),0)
await snap('peraturan')
await page.locator('nav button').last().click();await page.waitForSelector('.tanya')
await snap('asisten');await snap('asisten-ponsel',360)
await page.locator('.tanya input').fill('Halo');await page.locator('.tanya form button').click();await page.waitForSelector('.tanya-a')
for(role of ['biro','opd']){
 await page.goto('http://sitakel.test/?'+role)
 await page.waitForSelector('.statCard');await snap(role)
 await snap(role+'-ponsel',375)
 if(role==='opd')assert.equal(await page.locator('aside .nav').count(),3)
 await page.locator('aside .nav').nth(1).click();await snap('tracking-'+role,390)
 if(role==='biro'){await page.locator('aside .nav').nth(2).click();await snap('evaluasi');await page.locator('aside .nav').nth(3).click();await page.waitForSelector('.lineList .item');await snap('kelola')}
}
assert.deepEqual(errors,[])
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
