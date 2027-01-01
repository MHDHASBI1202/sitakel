import {useState,useEffect} from 'react'
import {choose,available,subscribe} from './demo.js'
export default function DemoLogin(){
 const [rows,set]=useState(available)
 useEffect(()=>subscribe('accounts',()=>set(available())),[])
 return <div className="row">{rows.map(u=>
  <button key={u.login} className={u.manage_accounts?'btn primary':'btn'} onClick={()=>choose(u.login)}>
   {u.manage_accounts?'Biro Organisasi':(u.login==='opd'?'OPD':u.login)+' · '+u.org}
  </button>)}</div>
}
