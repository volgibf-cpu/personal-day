const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function send(kind,body){
 const btn=$('go');btn.disabled=true;$('err').innerHTML='';
 try{const r=await fetch('/api/auth/'+kind,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const j=await r.json().catch(()=>({}));
  if(!r.ok){const d=j.detail;throw Error(Array.isArray(d)?d.map(x=>x.msg.replace('Value error, ','')).join('; '):d||'Ошибка сервера ('+r.status+')')}
  localStorage.tok=j.token;location.replace('/')}
 catch(e){$('err').innerHTML='<div class="err">'+esc(e.message==='Failed to fetch'?'Сервер недоступен. Откройте сайт через http://127.0.0.1:8000':e.message)+'</div>';btn.disabled=false}}
function doLogin(e){e.preventDefault();send('login',{username:$('u').value,password:$('p').value})}
function doRegister(e){e.preventDefault();const bd=getDate('b');
 if(bd===false){$('err').innerHTML='<div class="err">Такой даты рождения не существует</div>';return}

 if($('p').value!==$('p2').value){$('err').innerHTML='<div class="err">Пароли не совпадают</div>';return}
 send('register',{username:$('u').value,password:$('p').value,display_name:$('n').value,birth_date:bd})}
if(localStorage.tok)location.replace('/');
