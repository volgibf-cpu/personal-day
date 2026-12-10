const $=id=>document.getElementById(id);const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
let tok=localStorage.tok,me=null,sel=iso(new Date()),view=new Date(),newsItems=[];
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function toast(m){const t=$('toast');t.innerHTML='<div class="toast">'+esc(m)+'</div>';setTimeout(()=>t.innerHTML='',2600)}
async function api(path,method='GET',body){const r=await fetch('/api'+path,{method,headers:{'Content-Type':'application/json',...(tok?{Authorization:'Bearer '+tok}:{})},body:body&&JSON.stringify(body)});
 if(r.status==401&&tok&&!path.startsWith('/auth')){logout();throw Error('Сессия истекла')}
 const j=await r.json().catch(()=>({}));if(!r.ok){const d=j.detail;throw Error(Array.isArray(d)?d.map(x=>x.msg.replace('Value error, ','')).join('; '):d||'Ошибка сервера')}return j}
function logout(){localStorage.removeItem('tok');location.replace('/login.html')}
