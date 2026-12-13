"use strict";
/* VigIA EPP - frontend vanilla (D4). Version f4b-2.
   CU3 foto stateless, CU1 video en vivo, CU2 historico, diagnostico V1-V7.
   D14 tema naranja/azul con modo oscuro. D15 etiquetas en español solo en presentacion:
   el contrato de la API, los CSV de paridad y los umbrales D12 conservan la ontologia
   canonica. Ningun control de esta interfaz modifica umbrales del modelo. */
(function(){
var VERSION="f4b-2";
var MAX=1280, Q=0.9, OK="#16a34a", FAIL="#dc2626";
var CLASES=["Gloves","Goggles","Hardhat","People","Safety Vest"];
var ES={Gloves:"Guantes",Goggles:"Lentes de seguridad",Hardhat:"Casco",People:"Persona","Safety Vest":"Chaleco reflejante"};
function es(n){return ES[n]||n}
function esL(a){return (a||[]).map(es).join(", ")}
function $(id){return document.getElementById(id)}
function on(id,ev,fn){var e=$(id); if(e) e.addEventListener(ev,fn)}
function now(){return performance.now()}
var S={tab:"foto",
  prefs:{theme:"auto",sound:true,motion:true,stroke:3,label:14,opacity:100,zoom:100,grid:false,labels:true,halo:true,mirror:true,interval:1200},
  photo:{url:null,cv:null,res:null,ms:null},
  video:{run:false,raf:0,timer:0,stream:null,src:null,ses:null,frames:0,alerts:0,last:null,ms:null,busy:false,el:null},
  hist:{items:[],hidden:{},sel:{},auto:0,undo:null},
  diag:{rows:[],v6:null,errs:[]},health:null};
window.__vigia=S;
window.addEventListener("error",function(e){S.diag.errs.push(String(e.message))});
window.addEventListener("unhandledrejection",function(e){S.diag.errs.push(String(e.reason))});

/* Integridad de archivos: detecta la desincronizacion index/app/css en vez de fallar mudo. */
function integrity(){
  var meta=document.querySelector("meta[name='vigia-build']");
  var html=meta?meta.content:"ausente";
  var css=getComputedStyle(document.documentElement).getPropertyValue("--accent").trim();
  var req=["pillTxt","btnAnalyze","cvFoto","file","hBody","diagBody","rStroke","btnDiag"];
  var miss=req.filter(function(id){return !$(id)});
  return {html:html,js:VERSION,css:css?"cargado":"ausente",faltantes:miss,
          ok:html===VERSION&&!!css&&miss.length===0};
}
function bootCheck(){
  var i=integrity();
  if(i.ok)return;
  var b=$("bootWarn"); if(!b)return;
  b.classList.remove("hidden");
  b.textContent="Integridad de frontend comprometida. index="+i.html+" app="+i.js+" styles="+i.css+
    (i.faltantes.length?" Elementos ausentes: "+i.faltantes.join(", "):"")+
    ". Recarga con Ctrl+F5; si persiste, el deploy sirve archivos viejos.";
}
/* Sincroniza el alto real del encabezado con las offsets sticky (evita solape al envolver). */
function syncTop(){
  var t=document.querySelector(".top"); if(!t)return;
  document.documentElement.style.setProperty("--top",t.offsetHeight+"px");
}

function load(){try{var p=JSON.parse(localStorage.getItem("vigia.prefs")||"{}");for(var k in p)if(k in S.prefs)S.prefs[k]=p[k];}catch(e){}}
function save(){try{localStorage.setItem("vigia.prefs",JSON.stringify(S.prefs))}catch(e){}}
function theme(){var m=S.prefs.theme,d=m==="dark"||(m==="auto"&&matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme=d?"dark":"light";document.documentElement.dataset.mode=m;
  var l=$("themeLbl"); if(l) l.textContent=m==="auto"?"Auto":(d?"Oscuro":"Claro");
  var b=$("btnTheme"); if(b) b.firstElementChild.textContent=m==="auto"?"◐":(d?"☾":"☀");}
function motion(){document.documentElement.dataset.motion=S.prefs.motion?"normal":"reduced"}
function zoom(){var a=$("stageFoto"),b=$("stageVideo"); if(a)a.style.width=S.prefs.zoom+"%"; if(b)b.style.width=S.prefs.zoom+"%";}
function ui(){var p=S.prefs;
  [["rStroke","stroke","rStrokeV",0],["rLabel","label","rLabelV",0],["rOpacity","opacity","rOpacityV",0],["rZoom","zoom","rZoomV",0],["rInterval","interval","rIntervalV",1]]
  .forEach(function(t){var e=$(t[0]);if(e)e.value=p[t[1]];var v=$(t[2]);if(v)v.textContent=t[3]?(p[t[1]]/1000).toFixed(1):p[t[1]];});
  [["cLabels","labels"],["cHalo","halo"],["cGrid","grid"],["cMirror","mirror"]].forEach(function(t){var e=$(t[0]);if(e)e.checked=p[t[1]]});
  var m=$("cMotion"); if(m)m.checked=!p.motion;
  var s=$("btnSound"); if(s){s.setAttribute("aria-pressed",String(p.sound));s.firstElementChild.textContent=p.sound?"◉":"◌";}
  zoom();}
var actx=null;
function beep(){if(!S.prefs.sound)return;try{actx=actx||new (window.AudioContext||window.webkitAudioContext)();
  if(actx.state==="suspended")actx.resume();var t=actx.currentTime;
  [880,620].forEach(function(f,i){var o=actx.createOscillator(),g=actx.createGain();o.type="triangle";o.frequency.value=f;
    g.gain.setValueAtTime(.0001,t+i*.16);g.gain.exponentialRampToValueAtTime(.16,t+i*.16+.02);
    g.gain.exponentialRampToValueAtTime(.0001,t+i*.16+.15);o.connect(g);g.connect(actx.destination);
    o.start(t+i*.16);o.stop(t+i*.16+.16);});}catch(e){}}
function toast(m,u){var t=$("toast");if(!t)return;$("toastMsg").textContent=m;$("btnUndo").classList.toggle("hidden",!u);
  S.hist.undo=u||null;t.classList.remove("hidden");clearTimeout(toast._t);
  toast._t=setTimeout(function(){t.classList.add("hidden");S.hist.undo=null},6000);}
function say(m){var l=$("live");if(l)l.textContent=m}
function dl(name,data,type){var b=data instanceof Blob?data:new Blob([data],{type:type||"application/json"});
  var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove();
  setTimeout(function(){URL.revokeObjectURL(a.href)},10000);}
function ft(ts){if(ts==null||ts==="")return "—";var d=typeof ts==="number"?new Date(ts<1e12?ts*1000:ts):new Date(ts);
  return isNaN(d)?String(ts):d.toLocaleString("es-MX",{hour12:false});}
function lum(h){h=h.replace("#","");if(h.length===3)h=h.split("").map(function(c){return c+c}).join("");
  var v=[0,2,4].map(function(i){var c=parseInt(h.substr(i,2),16)/255;return c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4)});
  return .2126*v[0]+.7152*v[1]+.0722*v[2];}
function cr(a,b){var x=lum(a),y=lum(b),h=Math.max(x,y),l=Math.min(x,y);return (h+.05)/(l+.05)}
function hex(s){var m=(s||"").match(/\d+/g);if(!m)return "#000000";
  return "#"+m.slice(0,3).map(function(n){return (+n).toString(16).padStart(2,"0")}).join("")}
function esc(s){return String(s).replace(/[<>&"]/g,function(c){return {"<":"&lt;",">":"&gt;","&":"&amp;",'"':"&quot;"}[c]})}

function health(){return fetch("/health",{cache:"no-store"}).then(function(r){return r.json()}).then(function(h){
  S.health=h;try{localStorage.setItem("vigia.lastHealth",JSON.stringify({h:h,t:Date.now()}))}catch(e){}
  $("pillDot").className="dot ok";
  $("pillTxt").textContent="build "+(h.build||"?")+" | rss "+(h.rss_mb!=null?h.rss_mb+" MB":"n/d")+" | incidencias "+(h.incidents_total!=null?h.incidents_total:"n/d");
  return h;}).catch(function(){
  $("pillDot").className="dot bad";var c=null;try{c=JSON.parse(localStorage.getItem("vigia.lastHealth")||"null")}catch(e){}
  $("pillTxt").textContent=c?"sin red | ultimo build "+c.h.build:"estado no disponible";return null;});}

function canon(img){var iw=img.naturalWidth||img.width,ih=img.naturalHeight||img.height;
  var s=Math.min(1,MAX/Math.max(iw,ih)),w=Math.round(iw*s),h=Math.round(ih*s);
  var c=document.createElement("canvas");c.width=w;c.height=h;c.getContext("2d").drawImage(img,0,0,w,h);
  return {cv:c,url:c.toDataURL("image/jpeg",Q)};}
function setMsg(t,e){var m=$("msg");if(m){m.textContent=t||"";m.className="msg"+(e?" err":"")}}
function loadFile(f){
  if(!f||!/^image\/(jpeg|png)$/.test(f.type)){setMsg("Formato no soportado. Usa JPG o PNG.",true);return}
  setMsg("Cargando imagen...");
  var fr=new FileReader();
  fr.onload=function(e){var img=new Image();
    img.onload=function(){var p=canon(img);S.photo.cv=p.cv;S.photo.url=p.url;S.photo.res=null;
      var v=$("cvFoto");v.width=p.cv.width;v.height=p.cv.height;v.getContext("2d").drawImage(p.cv,0,0);
      $("results").innerHTML="";$("sceneBox").classList.add("hidden");$("sceneOut").innerHTML="";
      $("emptyFoto").classList.add("hidden");$("btnAnalyze").disabled=false;
      setMsg(img.naturalWidth+"x"+img.naturalHeight+" → "+p.cv.width+"x"+p.cv.height+" px");
      $("meta").textContent="archivo: "+f.name;say("Imagen cargada");};
    img.onerror=function(){setMsg("No se pudo decodificar la imagen.",true)};img.src=e.target.result;};
  fr.onerror=function(){setMsg("No se pudo leer el archivo.",true)};fr.readAsDataURL(f);}

function overlay(ctx,w,h,persons,alerts){var p=S.prefs;ctx.save();ctx.globalAlpha=p.opacity/100;
  if(p.grid){ctx.strokeStyle="rgba(148,163,184,.55)";ctx.lineWidth=1;
    for(var i=1;i<3;i++){ctx.beginPath();ctx.moveTo(w*i/3,0);ctx.lineTo(w*i/3,h);ctx.stroke();
      ctx.beginPath();ctx.moveTo(0,h*i/3);ctx.lineTo(w,h*i/3);ctx.stroke();}}
  (persons||[]).forEach(function(per){var b=per.bbox,x=b[0],y=b[1],ww=b[2]-b[0],hh=b[3]-b[1];
    var col=per.compliant?OK:FAIL;
    if(p.halo){ctx.strokeStyle=getComputedStyle(document.documentElement).getPropertyValue("--halo").trim()||"rgba(0,0,0,.8)";
      ctx.lineWidth=p.stroke+3;ctx.strokeRect(x,y,ww,hh);}
    ctx.strokeStyle=col;ctx.lineWidth=p.stroke;ctx.strokeRect(x,y,ww,hh);
    if(p.labels){var t="P"+per.person_index+(per.compliant?" cumple":" falta "+esL(per.missing));
      ctx.font="bold "+p.label+"px system-ui, sans-serif";var tw=ctx.measureText(t).width,bh=p.label+8,by=Math.max(0,y-bh);
      ctx.fillStyle=col;ctx.fillRect(x,by,tw+12,bh);ctx.fillStyle="#fff";ctx.textBaseline="middle";ctx.fillText(t,x+6,by+bh/2);}});
  (alerts||[]).forEach(function(a){var b=a.bbox;ctx.strokeStyle="#facc15";ctx.lineWidth=p.stroke+2;ctx.setLineDash([10,6]);
    ctx.strokeRect(b[0]-4,b[1]-4,b[2]-b[0]+8,b[3]-b[1]+8);ctx.setLineDash([]);});
  ctx.restore();}
function repaint(){if(!S.photo.cv)return;var v=$("cvFoto"),c=v.getContext("2d");
  c.clearRect(0,0,v.width,v.height);c.drawImage(S.photo.cv,0,0);
  if(S.photo.res)overlay(c,v.width,v.height,S.photo.res.persons,[]);}

function analyze(){if(!S.photo.url)return;
  $("btnAnalyze").disabled=true;setMsg("Analizando...");$("results").innerHTML="";$("sceneBox").classList.add("hidden");
  var t0=now();
  fetch("/predict/frame",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({image:S.photo.url})})
  .then(function(r){if(!r.ok)return r.json().catch(function(){return{}}).then(function(e){throw new Error(e.detail||"HTTP "+r.status)});return r.json()})
  .then(function(d){S.photo.res=d;S.photo.ms=Math.round(now()-t0);repaint();results(d);
    $("meta").textContent=d.metadata.width+"x"+d.metadata.height+" px · "+S.photo.ms+" ms · personas "+d.metadata.n_persons+" · EPP sin asignar "+d.unassigned_epp;
    try{localStorage.setItem("vigia.lastVerdict",JSON.stringify({d:d,t:Date.now()}))}catch(e){}
    setMsg("");say(d.metadata.n_persons+" personas verificadas");health();})
  .catch(function(e){setMsg("Error: "+e.message,true)})
  .then(function(){$("btnAnalyze").disabled=false});}
function results(d){var box=$("results");
  if(!d.persons.length){box.innerHTML="";$("sceneBox").classList.remove("hidden");return}
  box.innerHTML=d.persons.map(function(p,i){return '<article class="person '+(p.compliant?"":"bad")+'" style="animation-delay:'+(i*60)+'ms">'+
    '<div class="ptop"><span class="pid">Persona '+p.person_index+'</span><span class="badge '+(p.compliant?"bok":"bbad")+'">'+(p.compliant?"Cumple":"No cumple")+'</span></div>'+
    '<dl><dt>Porta</dt><dd title="'+esc((p.present||[]).join(", "))+'">'+(p.present.length?esL(p.present):"ninguno")+'</dd>'+
    '<dt>Falta</dt><dd title="'+esc((p.missing||[]).join(", "))+'">'+(p.missing.length?esL(p.missing):"ninguno")+'</dd></dl></article>'}).join("");}
function scene(){if(!S.photo.url)return;$("btnScene").disabled=true;$("sceneOut").innerHTML="<p class='note'>Consultando la CNN de escena...</p>";
  fetch("/predict/scene",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({image:S.photo.url})})
  .then(function(r){return r.json()}).then(function(d){
    var pairs=Array.isArray(d.probabilities)?CLASES.map(function(c,i){return [c,d.probabilities[i]]}):Object.keys(d.probabilities||{}).map(function(k){return [k,d.probabilities[k]]});
    $("sceneOut").innerHTML=pairs.map(function(pr){var pct=Math.round((+pr[1]||0)*100);
      return '<div class="bar"><span title="'+esc(pr[0])+'">'+es(pr[0])+'</span><span class="track"><i style="width:'+pct+'%"></i></span><u>'+pct+'%</u></div>'}).join("")+
      "<p class='note'>Clasificacion de escena (MobileNetV2, U3). No sustituye el veredicto por persona.</p>";})
  .catch(function(e){$("sceneOut").innerHTML="<p class='note'>No se pudo consultar el respaldo: "+esc(e.message)+"</p>"})
  .then(function(){$("btnScene").disabled=false});}

function cams(){if(!navigator.mediaDevices||!navigator.mediaDevices.enumerateDevices){$("camSel").innerHTML="<option value=''>Camara no disponible</option>";return}
  navigator.mediaDevices.enumerateDevices().then(function(ds){var c=ds.filter(function(d){return d.kind==="videoinput"});
    $("camSel").innerHTML=c.length?c.map(function(x,i){return '<option value="'+x.deviceId+'">'+esc(x.label||"Camara "+(i+1))+"</option>"}).join(""):"<option value=''>Sin camara detectada</option>";})
  .catch(function(){$("camSel").innerHTML="<option value=''>Camara no disponible</option>"});}
function sid(t){return "vigia-"+t+"-"+Date.now()+"-"+Math.random().toString(36).slice(2,7)}
function stop(){S.video.run=false;cancelAnimationFrame(S.video.raf);S.video.raf=0;clearTimeout(S.video.timer);S.video.timer=0;
  if(S.video.stream){S.video.stream.getTracks().forEach(function(t){t.stop()});S.video.stream=null}
  var e=S.video.el;if(e&&e.tagName==="VIDEO"){try{e.pause()}catch(x){}if(e.srcObject)e.srcObject=null}
  S.video.el=null;S.video.src=null;S.video.busy=false;
  $("btnStart").disabled=false;$("btnStop").disabled=true;$("vSource").textContent="fuente: detenida";
  $("emptyVideo").classList.remove("hidden");}
function begin(el,label,noStop){if(!noStop)stop();S.video.el=el;S.video.src=label;S.video.run=true;S.video.ses=sid("cam");
  S.video.frames=0;S.video.alerts=0;S.video.last=null;
  $("stSes").textContent=S.video.ses;$("stFrames").textContent="0";$("stAlerts").textContent="0";$("stMs").textContent="—";
  $("btnStart").disabled=true;$("btnStop").disabled=false;$("vSource").textContent="fuente: "+label;
  $("emptyVideo").classList.add("hidden");
  var cv=$("cvVideo"),w=el.videoWidth||el.naturalWidth||el.width||640,h=el.videoHeight||el.naturalHeight||el.height||480;
  var s=Math.min(1,MAX/Math.max(w,h));cv.width=Math.round(w*s);cv.height=Math.round(h*s);
  var ctx=cv.getContext("2d");
  function paint(){if(!S.video.run)return;ctx.save();
    if(S.prefs.mirror&&label==="camara"){ctx.translate(cv.width,0);ctx.scale(-1,1)}
    try{ctx.drawImage(el,0,0,cv.width,cv.height)}catch(e){}
    ctx.restore();
    if(S.video.last)overlay(ctx,cv.width,cv.height,S.video.last.persons,S.video.last.alerts);
    S.video.raf=requestAnimationFrame(paint);}
  paint();sample();}
function sample(){if(!S.video.run)return;
  if(!S.video.busy){S.video.busy=true;var cv=$("cvVideo"),tmp=document.createElement("canvas");
    tmp.width=cv.width;tmp.height=cv.height;var tc=tmp.getContext("2d");
    if(S.prefs.mirror&&S.video.src==="camara"){tc.translate(tmp.width,0);tc.scale(-1,1)}
    try{tc.drawImage(S.video.el,0,0,tmp.width,tmp.height)}catch(e){}
    var t0=now();
    fetch("/predict/frame",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({image:tmp.toDataURL("image/jpeg",Q),session_id:S.video.ses,frame_id:S.video.frames})})
    .then(function(r){return r.ok?r.json():null}).then(function(d){if(!d)return;
      S.video.last=d;S.video.ms=Math.round(now()-t0);S.video.frames++;
      $("stFrames").textContent=S.video.frames;$("stMs").textContent=S.video.ms;
      (d.alerts||[]).forEach(pushAlert);})
    .catch(function(){})
    .then(function(){S.video.busy=false;if(S.video.run)S.video.timer=setTimeout(sample,S.prefs.interval)});
  } else if(S.video.run){S.video.timer=setTimeout(sample,S.prefs.interval)}}
function pushAlert(a){S.video.alerts++;$("stAlerts").textContent=S.video.alerts;
  var f=$("feed");if(f.querySelector(".note"))f.innerHTML="";
  var e=document.createElement("div");e.className="alert";
  e.innerHTML='<div class="ai">!</div><div class="ab"><b>Falta '+esc(esL(a.missing))+'</b><span>incidencia '+a.incident_id+' · pista '+a.track_id+' · cuadro '+a.frame+' · '+new Date().toLocaleTimeString("es-MX",{hour12:false})+'</span></div>';
  f.insertBefore(e,f.firstChild);beep();say("Alerta confirmada: falta "+esL(a.missing));health();}
function startCam(){if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){toast("Este navegador no expone getUserMedia. Usa un video o la foto cargada.");return}
  var id=$("camSel").value;
  navigator.mediaDevices.getUserMedia({video:id?{deviceId:{exact:id}}:{facingMode:"environment"},audio:false})
  .then(function(st){var v=$("cam");stop();v.srcObject=st;S.video.stream=st;return v.play()})
  .then(function(){begin($("cam"),"camara",true);cams()})
  .catch(function(e){stop();toast("No se pudo abrir la camara: "+e.name+". Puedes usar un archivo de video.")});}
function startFile(f){var v=$("cam");if(S.video.stream){S.video.stream.getTracks().forEach(function(t){t.stop()});S.video.stream=null}
  v.srcObject=null;v.src=URL.createObjectURL(f);v.loop=true;v.muted=true;
  v.onloadeddata=function(){v.play();begin(v,"archivo de video")};
  v.onerror=function(){toast("No se pudo decodificar el video.")};}
function fromPhoto(){if(!S.photo.cv){toast("Primero carga una fotografia en la pestana Foto.");return}
  var i=new Image();i.onload=function(){begin(i,"foto fija (plan B)")};i.src=S.photo.url;}

function norm(it){var id=it.id!=null?it.id:(it.incident_id!=null?it.incident_id:null);
  var m=it.missing!=null?it.missing:(it.faltantes||[]);
  if(typeof m==="string"){try{m=JSON.parse(m)}catch(e){m=m.split(/[;,]/).map(function(s){return s.trim()}).filter(Boolean)}}
  if(!Array.isArray(m))m=[String(m)];
  return {id:id,session:it.session_id!=null?it.session_id:"—",track:it.track_id!=null?it.track_id:"—",
    frame:it.frame!=null?it.frame:"—",ts:it.ts||it.created_at||it.timestamp||it.fecha||null,missing:m,raw:it};}
function loadHist(){$("hLoading").classList.remove("hidden");
  fetch("/incidencias?limit=200",{cache:"no-store"}).then(function(r){return r.json()})
  .then(function(d){S.hist.items=(d.items||[]).map(norm);fillFilters();renderHist()})
  .catch(function(e){toast("No se pudo cargar el historico: "+e.message)})
  .then(function(){$("hLoading").classList.add("hidden")});}
function fillFilters(){var ss=[],ee=[];S.hist.items.forEach(function(i){if(ss.indexOf(i.session)<0)ss.push(i.session);
    i.missing.forEach(function(m){if(ee.indexOf(m)<0)ee.push(m)})});
  var a=$("hSession"),cur=a.value;a.innerHTML="<option value=''>Todas las sesiones</option>"+ss.map(function(s){return '<option value="'+esc(s)+'">'+esc(s)+"</option>"}).join("");if(ss.indexOf(cur)>=0)a.value=cur;
  var b=$("hElement"),c2=b.value;b.innerHTML="<option value=''>Todos los elementos</option>"+ee.map(function(x){return '<option value="'+esc(x)+'">'+es(x)+"</option>"}).join("");if(ee.indexOf(c2)>=0)b.value=c2;}
function visible(){var q=$("hSearch").value.trim().toLowerCase(),s=$("hSession").value,e=$("hElement").value,so=$("hSort").value;
  var r=S.hist.items.filter(function(i){return !S.hist.hidden[i.id]});
  if(s)r=r.filter(function(i){return String(i.session)===s});
  if(e)r=r.filter(function(i){return i.missing.indexOf(e)>=0});
  if(q)r=r.filter(function(i){return (i.missing.join(" ")+" "+i.session+" "+i.track+" "+i.id).toLowerCase().indexOf(q)>=0});
  var cmp={id_desc:function(a,b){return (b.id||0)-(a.id||0)},id_asc:function(a,b){return (a.id||0)-(b.id||0)},
    missing:function(a,b){return esL(a.missing).localeCompare(esL(b.missing))},
    session:function(a,b){return String(a.session).localeCompare(String(b.session))}}[so];
  return r.sort(cmp);}
function renderHist(){var r=visible();$("hCount").textContent=r.length+" de "+S.hist.items.length;
  $("hEmpty").classList.toggle("hidden",r.length>0);
  $("hBody").innerHTML=r.map(function(i){return '<tr data-id="'+i.id+'">'+
    '<td class="cc"><input type="checkbox" class="rc" data-id="'+i.id+'" '+(S.hist.sel[i.id]?"checked":"")+' aria-label="Seleccionar"></td>'+
    '<td class="mono">'+i.id+'</td><td class="mono">'+ft(i.ts)+'</td><td class="mono">'+esc(i.session)+'</td>'+
    '<td class="mono">'+esc(i.track)+'</td><td class="mono">'+i.frame+'</td>'+
    '<td>'+(i.missing.map(function(m){return '<span class="tag" title="'+esc(m)+'">'+es(m)+"</span>"}).join("")||"—")+'</td>'+
    '<td><button class="btn gho op" data-id="'+i.id+'" type="button">Ver</button></td></tr>'}).join("");
  var n=Object.keys(S.hist.sel).filter(function(k){return S.hist.sel[k]}).length;$("btnHide").disabled=n===0;}
function openDw(id){var i=null;S.hist.items.forEach(function(x){if(String(x.id)===String(id))i=x});if(!i)return;
  $("dwTitle").textContent="Incidencia "+i.id;$("dwImg").src="/incidencias/"+i.id+"/evidencia";
  $("dwBody").innerHTML='<dl class="kv"><dt>Fecha</dt><dd>'+ft(i.ts)+'</dd><dt>Sesion</dt><dd class="mono">'+esc(i.session)+
    '</dd><dt>Pista</dt><dd class="mono">'+esc(i.track)+'</dd><dt>Cuadro</dt><dd class="mono">'+i.frame+
    '</dd><dt>Falta</dt><dd>'+(i.missing.map(function(m){return '<span class="tag" title="'+esc(m)+'">'+es(m)+"</span>"}).join("")||"—")+
    '</dd></dl><p class="note">Registro crudo del servidor (ontologia canonica):</p><pre>'+esc(JSON.stringify(i.raw,null,2))+
    '</pre><a class="btn gho" href="/incidencias/'+i.id+'/evidencia" download="incidencia_'+i.id+'.jpg">Descargar evidencia</a>';
  $("drawer").classList.remove("hidden");$("scrim").classList.remove("hidden");$("btnCloseDrawer").focus();}
function closeDw(){$("drawer").classList.add("hidden");$("scrim").classList.add("hidden")}
function csv(){var r=visible(),q=function(v){return '"'+String(v==null?"":v).replace(/"/g,'""')+'"'};
  var out=["id,fecha,session_id,track_id,frame,missing_canonico,missing_es"].concat(r.map(function(i){
    return [i.id,ft(i.ts),i.session,i.track,i.frame,i.missing.join("|"),esL(i.missing)].map(q).join(",")})).join("\r\n");
  dl("incidencias_vigia.csv","\uFEFF"+out,"text/csv;charset=utf-8");toast(r.length+" incidencias exportadas");}
function hideSel(){var ids=Object.keys(S.hist.sel).filter(function(k){return S.hist.sel[k]});if(!ids.length)return;
  ids.forEach(function(id){S.hist.hidden[id]=true});S.hist.sel={};$("hAll").checked=false;renderHist();
  toast(ids.length+" incidencias ocultas de esta vista",function(){ids.forEach(function(id){delete S.hist.hidden[id]});renderHist();toast("Seleccion restaurada")});}

function row(c,e,o,ok){S.diag.rows.push({criterio:c,esperado:e,observado:o,estado:ok?"PASS":"FAIL"})}
function renderDiag(){$("diagBody").innerHTML=S.diag.rows.map(function(r){
  return "<tr><td><b>"+esc(r.criterio)+"</b></td><td class='mono'>"+esc(r.esperado)+"</td><td class='mono'>"+esc(r.observado)+
  "</td><td class='"+(r.estado==="PASS"?"pass":"failt")+"'>"+r.estado+"</td></tr>"}).join("");
  $("dWidth").textContent="viewport "+document.documentElement.clientWidth+" px";}
function runDiag(){S.diag.rows=[];
  var ig=integrity();
  row("Integridad de archivos","index = app = css",ig.html+" / "+ig.js+" / "+ig.css,ig.ok);
  row("V1 errores de consola","0 desde la carga",String(S.diag.errs.length),S.diag.errs.length===0);
  health().then(function(h){
    row("V1 pastilla /health","build no nulo y rss numerico",h?(h.build+" / "+h.rss_mb):"sin respuesta",!!h&&!!h.build&&typeof h.rss_mb==="number");
    var de=document.documentElement;
    row("V5 sin scroll horizontal","scrollWidth <= clientWidth",de.scrollWidth+" <= "+de.clientWidth+" @"+de.clientWidth+"px",de.scrollWidth<=de.clientWidth);
    var hs=[].slice.call(document.querySelectorAll("button,input,select")).filter(function(e){
      return e.offsetParent!==null&&e.type!=="checkbox"&&e.type!=="range"&&e.type!=="file"})
      .map(function(e){return Math.round(e.getBoundingClientRect().height)});
    var mn=hs.length?Math.min.apply(null,hs):0;
    row("V5 objetivos tactiles",">= 44 px",mn+" px",mn>=44);
    var surf=hex(getComputedStyle(document.querySelector(".card")).backgroundColor);
    var c1=cr(hex(getComputedStyle(document.body).color),surf);
    row("T1 contraste texto",">= 4.5",c1.toFixed(2)+":1",c1>=4.5);
    var c2=cr(OK,surf),c3=cr(FAIL,surf);
    row("T1 contraste veredicto",">= 3.0 grafico","verde "+c2.toFixed(2)+" / rojo "+c3.toFixed(2),c2>=3&&c3>=3);
    var f=document.querySelector("link[rel='icon']");
    row("V7 favicon inline","data URI presente",f?f.href.slice(0,22):"ausente",!!f&&f.href.indexOf("data:")===0);
    row("T2 tema persistido","clave vigia.prefs",localStorage.getItem("vigia.prefs")?"presente":"ausente",!!localStorage.getItem("vigia.prefs"));
    renderDiag();
    $("dNote").textContent="Bateria ejecutada a "+new Date().toLocaleTimeString("es-MX",{hour12:false})+". Ajusta el viewport a 375 px y vuelve a ejecutar para el criterio V5 de la rubrica.";});}
function runV6(){
  if(!S.photo.url){toast("Carga una fotografia primero; el control positivo requiere una imagen no compliant.");return}
  $("btnV6").disabled=true;
  var H=function(){return fetch("/health",{cache:"no-store"}).then(function(r){return r.json()})};
  var P=function(b){return fetch("/predict/frame",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)}).then(function(r){return r.json()})};
  var run=sid("v6"),h0,h1,h2,alerts=[];
  H().then(function(a){h0=a;return P({image:S.photo.url})}).then(function(){return P({image:S.photo.url})})
  .then(function(){return H()}).then(function(a){h1=a;return P({image:S.photo.url,session_id:run,frame_id:0})})
  .then(function(d){alerts.push(d.alerts.length);return P({image:S.photo.url,session_id:run,frame_id:1})})
  .then(function(d){alerts.push(d.alerts.length);return P({image:S.photo.url,session_id:run,frame_id:2})})
  .then(function(d){alerts.push(d.alerts.length);return H()})
  .then(function(a){h2=a;var em=alerts.reduce(function(x,y){return x+y},0);
    S.diag.v6={run:run,navegador:navigator.userAgent,h0:h0,h1:h1,h2:h2,alerts_por_cuadro:alerts};
    S.diag.rows=S.diag.rows.filter(function(r){return r.criterio.indexOf("V6")!==0});
    row("V6.1 sesiones sin cambio",String(h0.active_sessions),String(h1.active_sessions),h1.active_sessions===h0.active_sessions);
    row("V6.1 incidencias sin cambio",String(h0.incidents_total),String(h1.incidents_total),h1.incidents_total===h0.incidents_total);
    row("V6.1 mismo proceso (RSS)","sube o se mantiene cargado",h0.rss_mb+" → "+h1.rss_mb,h1.rss_mb>=h0.rss_mb-5);
    row("V6.2 control positivo","+"+em+" incidencias, +1 sesion","+"+(h2.incidents_total-h1.incidents_total)+" / +"+(h2.active_sessions-h1.active_sessions),
      (h2.incidents_total-h1.incidents_total)===em&&(h2.active_sessions-h1.active_sessions)===1);
    row("V6.2 flanco por cuadro","k=3/n=5",JSON.stringify(alerts),em>0);
    renderDiag();
    $("dNote").textContent=em===0?"Control sin alertas: la imagen cargada es compliant. Repite con una imagen no compliant para que el control positivo sea informativo.":"Bateria V6 completa. Exporta la evidencia para el cierre del bloque.";})
  .catch(function(e){toast("Fallo la bateria V6: "+e.message)})
  .then(function(){$("btnV6").disabled=false});}

function tab(n){S.tab=n;
  [].forEach.call(document.querySelectorAll(".tab"),function(b){var o=b.dataset.tab===n;b.classList.toggle("on",o);b.setAttribute("aria-selected",String(o))});
  ["foto","video","hist","diag"].forEach(function(k){$("p-"+k).classList.toggle("on",k===n)});
  clearInterval(S.hist.auto);S.hist.auto=0;
  if(n==="hist"){loadHist();if($("hAuto").checked)S.hist.auto=setInterval(loadHist,10000)}
  if(n==="diag")$("dWidth").textContent="viewport "+document.documentElement.clientWidth+" px";
  if(n!=="video"&&S.video.run)stop();
  syncTop();}

function bind(){
  [].forEach.call(document.querySelectorAll(".tab"),function(b){b.addEventListener("click",function(){tab(b.dataset.tab)})});
  on("btnTheme","click",function(){var o=["auto","light","dark"];S.prefs.theme=o[(o.indexOf(S.prefs.theme)+1)%3];theme();save();repaint();syncTop()});
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change",function(){if(S.prefs.theme==="auto"){theme();repaint()}});
  on("btnSound","click",function(){S.prefs.sound=!S.prefs.sound;save();ui();if(S.prefs.sound)beep();toast(S.prefs.sound?"Alerta sonora activada":"Alerta sonora silenciada")});
  [["rStroke","stroke","rStrokeV",0],["rLabel","label","rLabelV",0],["rOpacity","opacity","rOpacityV",0],["rZoom","zoom","rZoomV",0],["rInterval","interval","rIntervalV",1]]
  .forEach(function(t){on(t[0],"input",function(e){S.prefs[t[1]]=+e.target.value;$(t[2]).textContent=t[3]?(+e.target.value/1000).toFixed(1):e.target.value;save();if(t[1]==="zoom")zoom();else repaint()})});
  [["cLabels","labels"],["cHalo","halo"],["cGrid","grid"],["cMirror","mirror"]].forEach(function(t){on(t[0],"change",function(e){S.prefs[t[1]]=e.target.checked;save();repaint()})});
  on("cMotion","change",function(e){S.prefs.motion=!e.target.checked;motion();save()});
  on("btnReset","click",function(){var d={stroke:3,label:14,opacity:100,zoom:100,grid:false,labels:true,halo:true,mirror:true,interval:1200,motion:true};
    for(var k in d)S.prefs[k]=d[k];ui();motion();save();repaint();toast("Ajustes restablecidos")});
  on("btnPng","click",function(){var c=S.tab==="video"?$("cvVideo"):$("cvFoto");
    if(!c.width){toast("No hay lienzo que exportar.");return}c.toBlob(function(b){dl("vigia_overlay.png",b,"image/png")})});
  on("btnJson","click",function(){var p=S.tab==="video"?S.video.last:S.photo.res;
    if(!p){toast("Aun no hay resultado que exportar.");return}dl("vigia_resultado.json",JSON.stringify(p,null,2))});
  on("file","change",function(e){if(e.target.files[0])loadFile(e.target.files[0])});
  on("drop","click",function(e){if(e.target.id!=="file")$("file").click()});
  on("drop","keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();$("file").click()}});
  ["dragenter","dragover"].forEach(function(ev){on("drop",ev,function(e){e.preventDefault();$("drop").classList.add("over")})});
  ["dragleave","drop"].forEach(function(ev){on("drop",ev,function(e){e.preventDefault();$("drop").classList.remove("over")})});
  on("drop","drop",function(e){var f=e.dataTransfer.files[0];if(f)loadFile(f)});
  window.addEventListener("paste",function(e){var items=(e.clipboardData&&e.clipboardData.items)||[];
    for(var i=0;i<items.length;i++)if(items[i].type.indexOf("image/")===0){loadFile(items[i].getAsFile());tab("foto");break}});
  on("btnAnalyze","click",analyze);on("btnScene","click",scene);
  on("btnStart","click",startCam);on("btnStop","click",stop);
  on("vfile","change",function(e){if(e.target.files[0])startFile(e.target.files[0])});
  on("btnFromPhoto","click",fromPhoto);
  on("btnClearAlerts","click",function(){$("feed").innerHTML="<p class='note'>Sin alertas registradas en esta sesion.</p>"});
  ["hSearch","hSession","hElement","hSort"].forEach(function(id){on(id,"input",renderHist)});
  on("btnRefresh","click",loadHist);
  on("hAuto","change",function(e){clearInterval(S.hist.auto);S.hist.auto=e.target.checked?setInterval(loadHist,10000):0});
  on("hAll","change",function(e){var r=visible();if(e.target.checked)r.forEach(function(i){S.hist.sel[i.id]=true});else S.hist.sel={};renderHist()});
  on("hBody","click",function(e){
    var c=e.target.closest(".rc");
    if(c){if(c.checked)S.hist.sel[c.dataset.id]=true;else delete S.hist.sel[c.dataset.id];
      $("btnHide").disabled=Object.keys(S.hist.sel).length===0;return}
    var o=e.target.closest(".op");if(o){openDw(o.dataset.id);return}
    var tr=e.target.closest("tr");if(tr)openDw(tr.dataset.id);});
  on("btnCsv","click",csv);on("btnHide","click",hideSel);
  on("btnCloseDrawer","click",closeDw);on("scrim","click",closeDw);
  on("btnUndo","click",function(){if(S.hist.undo)S.hist.undo()});
  document.addEventListener("keydown",function(e){if(e.key==="Escape")closeDw();
    if(e.target.matches("input,select,textarea"))return;
    var m={"1":"foto","2":"video","3":"hist","4":"diag"};if(m[e.key])tab(m[e.key]);});
  on("btnDiag","click",runDiag);on("btnV6","click",runV6);
  on("btnExportDiag","click",function(){dl("evidencia_f4.json",JSON.stringify({generado:new Date().toISOString(),
    frontend:VERSION,build:S.health&&S.health.build,navegador:navigator.userAgent,viewport:document.documentElement.clientWidth,
    integridad:integrity(),criterios:S.diag.rows,v6:S.diag.v6,foto:S.photo.res,
    video:{sesion:S.video.ses,cuadros:S.video.frames,alertas:S.video.alerts,ms:S.video.ms}},null,2))});
  window.addEventListener("resize",function(){syncTop();if(S.tab==="diag")$("dWidth").textContent="viewport "+document.documentElement.clientWidth+" px"});
  window.addEventListener("beforeunload",stop);
}

bootCheck();load();theme();motion();ui();bind();cams();health();syncTop();
var v=$("ver"); if(v) v.textContent="frontend "+VERSION;
setInterval(health,30000);tab("foto");
window.__vigiaBooted=true;
})();