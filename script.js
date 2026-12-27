const b=document.getElementById('lang');let vi=false;try{vi=localStorage.getItem('lang')==='vi'}catch(e){}
function update(){document.querySelectorAll('[data-lang]').forEach(e=>e.hidden=e.dataset.lang!==(vi?'vi':'en'));document.documentElement.lang=vi?'vi':'en';b.textContent=vi?'EN':'VI';b.setAttribute('aria-label',vi?'Switch to English':'Chuyển sang tiếng Việt');document.querySelectorAll('[data-en]').forEach(a=>a.textContent=vi?a.dataset.vi:a.dataset.en)}
b.onclick=()=>{vi=!vi;try{localStorage.setItem('lang',vi?'vi':'en')}catch(e){}update()};update();
