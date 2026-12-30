import {defineConfig} from 'vite'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'
export default defineConfig({
 base:'/sitakel/', build:{outDir:'pages-demo/dist',emptyOutDir:true},
 plugins:[{
 name:'sitakel-demo',enforce:'pre',
 transformIndexHtml(html){return html.replace('<div id="root">','<div style="display:flex;align-items:center;justify-content:center;gap:6px 14px;flex-wrap:wrap;padding:8px 12px;font:13px system-ui;background:#fff2cf;color:#463620"><strong>Demo · hanya data contoh</strong><span id="sync-info" role="status">Sinkron antar-tab di browser ini</span><span>Buka tab baru</span><a style="font-weight:700;text-decoration:underline" href="?peran=biro" target="_blank" rel="noopener">Biro</a><a style="font-weight:700;text-decoration:underline" href="?peran=opd" target="_blank" rel="noopener">OPD</a><a style="font-weight:700;text-decoration:underline" href="?peran=publik" target="_blank" rel="noopener">Pengunjung</a><a href="./contoh.pdf" download>Unduh PDF contoh</a><button id="reset-demo" style="text-decoration:underline">Atur ulang demo</button></div><div id="root">')},
 transform(code,id){
 if(!id.endsWith('.tsx')||!id.includes('/src/'))return
 const file=id.split('/').pop()
 if(file==='ui.tsx')code=code.slice(0,code.indexOf("export async function api<T>"))+"export const api=demo.api\nexport function useData<T>(path:string){\n const [state,set]=useState<{path:string,value?:T,error?:string}>({path:\"\"})\n useEffect(()=>{\n let live=true, serial=0\n const refresh=()=>{\n const ticket=++serial\n api(path).then(value=>{\n if(live && serial===ticket)set({path,value})\n }).catch(e=>{if(live && serial===ticket)set({path,error:e.message})})\n }\n const unsubscribe=demo.subscribe(path,refresh)\n refresh()\n return ()=>{live=false;unsubscribe()}\n },[path])\n return state.path===path?state:{value:undefined,error:\"\"}\n}\n"+code.slice(code.indexOf("export function Head"))
 if(file==='Evaluation.tsx')code=code.replace('<Editor {...props}', '<Editor key={value.rev} {...props}')
 if(file==='Catalog.tsx')code=code.replace('{item && <input type="hidden" name="id"', '{item && <input type="hidden" name="version" value={item.rev || 0} />}{item && <input type="hidden" name="id"')
 if(file==='Tracking.tsx')code=code.replace('key={current.id}', 'key={current.id+":"+current.rev}')
 if(file==='main.tsx'){
 code=code.replace(/<p className="muted">\s*Gunakan akun Biro[\s\S]*?<\/Form>/,`<p className="muted">Pilih peran demo untuk tab ini. Gunakan profil browser yang sama untuk berbagi data antarperan. Chatbot memakai pencarian lokal.</p><div className="row"><button className="btn primary" onClick={()=>demo.choose("biro")}>Biro Organisasi</button><button className="btn" onClick={()=>demo.choose("opd")}>OPD · Dinas Kehutanan</button></div>`)
 if(code.includes('name="password"'))throw Error('Login demo belum terpasang')
 code+='\ndocument.getElementById("reset-demo")?.addEventListener("click",demo.reset)'
 }
 return 'import * as demo from "../pages-demo/demo.js";\n'+code.replace(/"\/pdf\/" \+ ([\w.]+)/g,'demo.pdfUrl($1)')
 }
 },react(),tailwind()]
})
