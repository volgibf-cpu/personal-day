async function init(){if(!tok)return logout();
 try{me=await api('/profile')}catch(e){document.body.insertAdjacentHTML('afterbegin','<div class="err" style="margin:16px">Не удалось загрузить профиль: '+esc(e.message)+'. Проверьте, что сервер запущен и открыт адрес http://127.0.0.1:8000</div>');return}
 $('app').hidden=false;drawProf();loadAll()}
function loadAll(){drawCal();loadHabs();loadFun();loadNews()}
init();
