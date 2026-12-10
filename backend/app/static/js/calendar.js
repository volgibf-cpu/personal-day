function shift(n){view=new Date(view.getFullYear(),view.getMonth()+n,1);drawCal()}
async function drawCal(){const y=view.getFullYear(),m=view.getMonth();$('mon').textContent=view.toLocaleDateString('ru',{month:'long',year:'numeric'});
 let d={done:{},total:0};try{d=await api('/calendar?month='+y+'-'+String(m+1).padStart(2,'0'))}catch{}
 const lead=(new Date(y,m,1).getDay()+6)%7,n=new Date(y,m+1,0).getDate();let h=['Пн','Вт','Ср','Чт','Пт','Сб','Вс'].map(x=>`<b>${x}</b>`).join('')+'<span></span>'.repeat(lead);
 for(let i=1;i<=n;i++){const k=iso(new Date(y,m,i)),c=d.done[k];h+=`<button class="${k==sel?'sel':''} ${k==iso(new Date())?'today':''}" onclick="pick('${k}')" aria-label="${k}">${i}${c?`<i class="${c>=d.total?'all':''}"></i>`:''}</button>`}$('cal').innerHTML=h}
function pick(k){sel=k;drawCal();loadHabs();loadFun()}
