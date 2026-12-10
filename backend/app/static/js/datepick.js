// Выбор даты рождения тремя списками: формат не зависит от настроек браузера и Windows.
const MONTHS=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'];
// знак, с какого месяца и дня начинается, подпись диапазона (те же границы, что в services/zodiac.py)
const ZOD=[['Водолей',1,20,'20 января – 18 февраля'],['Рыбы',2,19,'19 февраля – 20 марта'],['Овен',3,21,'21 марта – 19 апреля'],
['Телец',4,20,'20 апреля – 20 мая'],['Близнецы',5,21,'21 мая – 20 июня'],['Рак',6,21,'21 июня – 22 июля'],['Лев',7,23,'23 июля – 22 августа'],
['Дева',8,23,'23 августа – 22 сентября'],['Весы',9,23,'23 сентября – 22 октября'],['Скорпион',10,23,'23 октября – 21 ноября'],['Стрелец',11,22,'22 ноября – 21 декабря']];
function signOf(m,d){let r=['Козерог','22 декабря – 19 января'];for(const z of ZOD)if(m>z[1]||(m==z[1]&&d>=z[2]))r=[z[0],z[3]];
 if(m==12&&d>=22)r=['Козерог','22 декабря – 19 января'];return r}
function dateSelects(id,value){
 const [vy,vm,vd]=(value||'').split('-').map(Number),opt=(a,b,sel)=>`<option value="${a}"${a===sel?' selected':''}>${b}</option>`;
 let d='<option value="">День</option>',m='<option value="">Месяц</option>',y='<option value="">Год</option>';
 for(let i=1;i<=31;i++)d+=opt(i,i,vd);MONTHS.forEach((n,i)=>m+=opt(i+1,n,vm));
 for(let i=new Date().getFullYear();i>=1900;i--)y+=opt(i,i,vy);
 setTimeout(()=>dpChange(id),0);
 return `<div class="dp" id="${id}" style="display:flex;gap:6px"><select aria-label="День" onchange="dpChange('${id}')">${d}</select><select aria-label="Месяц" onchange="dpChange('${id}')">${m}</select><select aria-label="Год" onchange="dpChange('${id}')">${y}</select></div><div class="mute" id="${id}-hint" style="margin-top:4px"></div>`}
function dpParts(id){return [...document.querySelectorAll('#'+id+' select')].map(s=>+s.value)}
// возвращает 'ГГГГ-ММ-ДД', null (не выбрано) или false (такой даты нет)
function getDate(id){const [d,m,y]=dpParts(id);if(!d||!m||!y)return null;const t=new Date(y,m-1,d);
 if(t.getMonth()!=m-1||t>new Date())return false;return y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0')}
function dpChange(id){const h=document.getElementById(id+'-hint');if(!h)return;const [d,m,y]=dpParts(id),v=getDate(id);
 if(v===false)h.innerHTML='<span style="color:#B8402B">Такой даты нет или она в будущем</span>';
 else if(v){const [s,r]=signOf(m,d);h.textContent=`Вы выбрали: ${d} ${MONTHS[m-1]} ${y}. Знак: ${s} (${r})`}
 else h.textContent='Выберите день, месяц и год'}
