(function(){
"use strict";
var root=document.documentElement;
var BASE=(document.querySelector('link[rel=manifest]')||{}).getAttribute?document.querySelector('link[rel=manifest]').getAttribute('href').replace(/manifest\.webmanifest$/,''):'/';
// theme
var tb=document.querySelector('.theme-btn');
if(tb)tb.addEventListener('click',function(){
  var cur=root.dataset.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
  var nx=cur==='dark'?'light':'dark';root.dataset.theme=nx;try{localStorage.setItem('fb-theme',nx)}catch(e){}
});
// table filter
document.querySelectorAll('.tfilter').forEach(function(inp){
  var tbl=inp.closest('section,main').querySelector('table.codes');if(!tbl)return;
  inp.addEventListener('input',function(){var q=inp.value.trim().toLowerCase();
    tbl.querySelectorAll('tbody tr').forEach(function(tr){tr.style.display=!q||tr.dataset.k.indexOf(q)>-1?'':'none'})});
});
// share / copy
var sh=document.querySelector('.btn.share');
if(sh)sh.addEventListener('click',function(){var d={title:document.title,url:location.href};
  if(navigator.share)navigator.share(d).catch(function(){});else copy(location.href,sh)});
var cp=document.querySelector('.btn.copy');
if(cp)cp.addEventListener('click',function(){copy(cp.dataset.copy+'\n'+location.href,cp)});
function copy(t,btn){(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){var o=btn.textContent;btn.textContent='הועתק';setTimeout(function(){btn.textContent=o},1500)}).catch(function(){prompt('העתקה:',t)})}
// search
var q=document.getElementById('q'),live=document.getElementById('live');
var isSearchPage=/\/search\/?$/.test(location.pathname);
var ms=null,docs=null,exact={},loading=null,brandFilter='';
var STOP=['לא','של','את','עם','על','יש','אין','the','not','no'];
function norm(s){return(s||'').toLowerCase().replace(/[\s:\-_.]/g,'')}
function load(){
  if(loading)return loading;
  loading=new Promise(function(res,rej){
    var s=document.createElement('script');s.src=BASE+'static/minisearch.js';s.onload=res;s.onerror=rej;document.head.appendChild(s);
  }).then(function(){return fetch(BASE+'search-index.json')}).then(function(r){return r.json()}).then(function(j){
    docs={};j.docs.forEach(function(d){docs[d.id]=d;
      if(d.t==='c'){[d.code].concat(d['var']?d['var'].split('|'):[]).forEach(function(k){var n=norm(k);(exact[n]=exact[n]||[]).push(d.id)})}});
    ms=new MiniSearch({fields:['code','var','title','en','brand','app','kw'],storeFields:['id'],idField:'id',
      tokenize:function(s){return s.split(/[\s|,.;:!?()"'\/\u05be]+/).filter(Boolean)},
      processTerm:function(t){t=t.toLowerCase();return t.length?t:null}});
    ms.addAll(j.docs);
  });
  return loading;
}
function search(text){
  var t=text.trim();if(!t)return[];
  var seen={},out=[];
  (exact[norm(t)]||[]).forEach(function(id){if(!seen[id]){seen[id]=1;out.push(docs[id])}});
  var opt={prefix:true,fuzzy:function(term){return term.length>4?0.2:false},boost:{code:6,'var':4,title:3,brand:2,app:1.5,en:1,kw:.6},combineWith:'AND'};
  var r=ms.search(t,opt);if(r.length<5){var t2=t.split(/\s+/).filter(function(w){return STOP.indexOf(w)<0}).join(' ');if(t2){opt.combineWith='OR';var seen2={};r.forEach(function(x){seen2[x.id]=1});ms.search(t2,opt).forEach(function(x){if(!seen2[x.id])r.push(x)})}}
  r.forEach(function(x){if(!seen[x.id]){seen[x.id]=1;out.push(docs[x.id])}});
  return out;
}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function render(text){
  if(!live)return;var t=text.trim();if(!t){live.innerHTML='';return}
  var res=search(t);
  var filt=document.getElementById('filters');
  if(filt){var bs={};res.forEach(function(d){if(d.bn)bs[d.bn]=(bs[d.bn]||0)+1});
    var keys=Object.keys(bs);filt.innerHTML=keys.length>1?('<a class="chip'+(brandFilter?'':' on')+'" data-b="" href="#">הכול</a>'+keys.map(function(k){return'<a class="chip'+(brandFilter===k?' on':'')+'" data-b="'+esc(k)+'" href="#">'+esc(k)+' ('+bs[k]+')</a>'}).join('')):'';}
  if(brandFilter)res=res.filter(function(d){return d.bn===brandFilter||!d.bn});
  var lim=isSearchPage?60:8,shown=res.slice(0,lim);
  if(!res.length){live.innerHTML='<div class="res-empty">לא נמצא. לנסות קוד בלי רווחים (למשל 4C), שם יצרן, או תיאור קצר כמו "לא מחמם".</div>';return}
  var h=isSearchPage?'<div class="res-count">'+res.length+' תוצאות</div>':'';
  h+=shown.map(function(d){
    if(d.t==='c')return'<a class="res" href="'+d.u+'"><b class="k" dir="ltr">'+esc(d.code)+'</b><span><b>'+esc(d.title)+'</b><small>'+esc(d.bn)+' · '+esc(d.an)+'</small></span></a>';
    if(d.t==='t')return'<a class="res" href="'+d.u+'"><b class="k sym" dir="ltr">TEST</b><span><b>'+esc(d.title)+'</b><small dir="ltr">'+esc(d.pf||'')+'</small></span></a>';
    if(d.t==='s')return'<a class="res" href="'+d.u+'"><b class="k sym">תקלה</b><span><b>'+esc(d.title)+'</b><small>'+esc(d.an)+'</small></span></a>';
    return'<a class="res" href="'+d.u+'"><b class="k sym">יצרן</b><span><b>'+esc(d.title)+'</b><small>כל הקודים</small></span></a>';
  }).join('');
  if(!isSearchPage&&res.length>lim)h+='<a class="res" href="'+BASE+'search/?q='+encodeURIComponent(t)+'"><span><b>כל '+res.length+' התוצאות</b></span></a>';
  live.innerHTML=h;
}
if(q&&live){
  var tmr;
  var go=function(){clearTimeout(tmr);tmr=setTimeout(function(){load().then(function(){render(q.value)})},90)};
  q.addEventListener('input',function(){brandFilter='';go()});
  q.addEventListener('focus',function(){load()},{once:true});
  var f=document.getElementById('filters');
  if(f)f.addEventListener('click',function(e){var a=e.target.closest('.chip');if(!a)return;e.preventDefault();brandFilter=a.dataset.b;render(q.value)});
  if(isSearchPage){var p=new URLSearchParams(location.search).get('q');if(p){q.value=p;load().then(function(){render(p)})}}
  if(q.value)go();
}
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register(BASE+'sw.js').catch(function(){});
})();
