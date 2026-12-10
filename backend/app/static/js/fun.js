async function loadFun(){$('fday').textContent=new Date(sel).toLocaleDateString('ru',{day:'numeric',month:'long'});$('fun').innerHTML='<div class="skel"></div>';
 try{const d=await api('/day?day='+sel);const h=d.horoscope;
 $('fun').innerHTML=(h?`<div class="card"><b>Гороскоп</b><p>${esc(h.text)}</p><b>Установка дня</b><p>${esc(h.affirmation)}</p></div>`:'<div class="empty">Укажите дату рождения, чтобы увидеть гороскоп.</div>')+
 `<div class="card"><b>Таро</b> <span class="mute">одна карта на день: повторный клик покажет ту же</span><div id="tar">${d.tarot?tarot(d.tarot):''}</div><button class="btn sm" onclick="draw()">Вытянуть карту</button></div>
 <div class="card"><b>Кубик</b> <span class="mute">можно бросать сколько угодно, история дня сохраняется</span><div class="row" style="margin:8px 0"><div class="die" id="die">${d.dice[0]||'?'}</div><div id="hist" class="mute">${d.dice.length?'Броски: '+d.dice.join(', '):'Ещё не бросали'}</div></div><button class="btn sm" onclick="roll()">Бросить</button></div>`}
 catch(e){$('fun').innerHTML='<div class="err">'+esc(e.message)+'</div>'}}
const tarot=c=>`<div class="tarot card" style="background:#F6F2FF"><b>${esc(c.name)}</b><div class="mute">${esc(c.meaning)}</div></div>`;
async function draw(){const c=await api('/tarot','POST',{day:sel});$('tar').innerHTML=tarot(c);toast(c.fresh?'Карта вытянута':'Карта на этот день уже вытянута')}
async function roll(){const r=await api('/dice','POST',{day:sel});const d=$('die');d.textContent=r.result;d.classList.remove('roll');void d.offsetWidth;d.classList.add('roll');const hs=$('hist');hs.textContent=(hs.textContent.startsWith('Броски')?hs.textContent+', ':'Броски: ')+r.result}
