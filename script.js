// Language menu: every language has its own page. On the first visit to the English home page, go to the phone's language.
const s=document.getElementById('lang');
s.onchange=()=>{try{localStorage.setItem('lang',s.value)}catch(e){}location.href=s.value+(location.hash||'')};
if(location.pathname==='/'&&!location.search){let c='x';try{c=localStorage.getItem('lang')}catch(e){}
if(!c){const w=(navigator.language||'en').toLowerCase(),t=/^zh-(tw|hk|mo|hant)/.test(w)?'zh-tw':w.split('-')[0],o=[...s.options].find(x=>x.value==='/'+t+'/');
if(o&&!document.referrer.startsWith(location.origin))location.replace(o.value+location.hash)}}
