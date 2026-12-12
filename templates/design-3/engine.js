/* =====================================================================
   DESIGN 3: enjin animasi
   Fail konten perlu set sebelum skrip ni dimuatkan:
     window.CFG    = { nama, foto, audio, scenes:[{id,label,vo}], spoken? }
     window.TIMING = { total, <id>:[start,end], ... }   (dari timing.js, dijana oleh suara.py)
     window.FX     = { <id>(lt, el, scene){...} }        (animasi khas, pilihan)
   Elemen dalam babak:
     class="a"  muncul (pop)        class="s"  cop (stamp)
     data-in="0.4"      masa (saat) dari awal babak
     data-cue="kumpul"  muncul bila perkataan tu disebut (#2 = kali kedua)
     data-off="0.5"     tambah lengah pada cue
     data-rot="-6"      putaran (darjah)
   ===================================================================== */
(function(){
const CFG=window.CFG, TIMING=window.TIMING||{}, FX=window.FX||{};
const SPOKEN=Object.assign({}, CFG.spoken||{});
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=x=>1-Math.pow(1-x,3);
const backE=x=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const clean=w=>w.toLowerCase().replace(/[^a-z0-9]/g,"");
const $=s=>document.querySelector(s);
window.D3={clamp,ease,backE};

/* lapisan semakan kawasan selamat */
window.safeOverlay=function(root){
  const z=[["0","0","540px","136px","ATAS · tab, nama akaun"],
           ["0","760px","540px","200px","BAWAH · kapsyen, muzik"],
           ["464px","136px","76px","624px","BUTANG<br>like · komen<br>share"]];
  z.forEach(([l,t,w,h,txt])=>{const d=document.createElement("div");d.className="safe-ov";
    d.style.cssText=`left:${l};top:${t};width:${w};height:${h}`;d.innerHTML=txt;root.appendChild(d);});
};

const sceneEls={};document.querySelectorAll(".scene").forEach(el=>sceneEls[el.dataset.id]=el);
const N=CFG.scenes.length;
CFG.total=TIMING.total||CFG.total;

CFG.scenes.forEach((s,i)=>{
  if(TIMING[s.id]){[s.start,s.end]=TIMING[s.id];}
  const toks=[];let hl=false;
  s.vo.split("|").forEach((ph,pi)=>{
    ph.trim().split(/\s+/).forEach(raw=>{
      let w=raw,on=hl;
      if(w.startsWith("*")){w=w.slice(1);on=true;hl=true;}
      if(w.endsWith("*")){w=w.slice(0,-1);on=true;hl=false;}
      const c=clean(w);
      const pause=/[.?!]["']?$/.test(w)?5:/[,:]["']?$/.test(w)?3:0;
      toks.push({w,hl:on,p:pi,c,wt:(SPOKEN[c]??c.length)+1+pause});
    });
  });
  const W=toks.reduce((a,t)=>a+t.wt,0),D=s.end-s.start;let acc=0;
  toks.forEach(t=>{t.t=acc/W*D;acc+=t.wt;});
  s.toks=toks;s.phStart=[];
  toks.forEach(t=>{if(s.phStart[t.p]===undefined)s.phStart[t.p]=t.t;});
});
CFG.scenes.forEach((s,i)=>{
  s.win0=i===0?0:s.start-0.2;
  s.win1=i<N-1?CFG.scenes[i+1].start-0.2:CFG.total;
});
function cue(s,key){
  let [k,n]=key.split("#");n=+n||1;
  for(const t of s.toks){if(t.c===k&&--n===0)return t.t;}
  for(const t of s.toks){if(t.c.startsWith(k))return t.t;}
  console.warn("cue tak jumpa:",s.id,key);return 0;
}
window.cue=cue;
CFG.scenes.forEach(s=>{
  sceneEls[s.id].querySelectorAll("[data-in],[data-cue]").forEach(el=>{
    el._t0=el.dataset.cue!==undefined?cue(s,el.dataset.cue)+(+el.dataset.off||0):+el.dataset.in;
  });
});

$("#nama").textContent=CFG.nama;
$("#progress").innerHTML=CFG.scenes.map(()=>"<i><b></b></i>").join("");
const bars=[...document.querySelectorAll("#progress b")];
const photo=$("#photo");
if(photo&&CFG.foto){photo.classList.add("has");photo.innerHTML=`<img src="${CFG.foto}" alt="">`;const pn=$("#photoName");if(pn)pn.textContent=CFG.nama;}

function pop(el,lt,t0){
  const p=clamp((lt-t0)/0.4),r=+el.dataset.rot||0;
  el.style.opacity=p<=0?0:Math.min(1,p*2.5);
  el.style.transform=`translateY(${(1-ease(p))*16}px) scale(${0.94+0.06*backE(p)}) rotate(${r}deg)`;
}
function stampIn(el,lt,t0){
  const p=clamp((lt-t0)/0.22),r=el.dataset.rot!==undefined?+el.dataset.rot:-6;
  el.style.opacity=p<=0?0:1;
  el.style.transform=`scale(${1.9-0.9*ease(p)}) rotate(${r}deg)`;
}

let curKey="";
function renderAt(t){
  let si=CFG.scenes.findIndex(s=>t>=s.win0&&t<s.win1);if(si<0)si=N-1;
  const s=CFG.scenes[si],el=sceneEls[s.id],lt=t-s.start;
  for(const id in sceneEls)sceneEls[id].style.display=id===s.id?"block":"none";
  el.style.opacity=clamp((t-s.win0)/0.15);
  $("#lab").textContent=s.label;
  bars.forEach((b,i)=>{const q=CFG.scenes[i];b.style.width=clamp((t-q.win0)/(q.win1-q.win0))*100+"%";});

  let ph=0;s.phStart.forEach((st,i)=>{if(lt>=st-0.05)ph=i;});
  const key=si+":"+ph,hl=$("#headline");
  if(key!==curKey){
    curKey=key;
    hl._toks=s.toks.filter(t=>t.p===ph);
    hl.innerHTML=hl._toks.map(t=>`<span class="${t.hl?"mk":""}">${t.w.replace(/&/g,"&amp;").replace(/</g,"&lt;")}</span>`).join(" ");
  }
  [...hl.children].forEach((sp,i)=>{
    const v=clamp((lt-hl._toks[i].t+0.03)/0.12);
    sp.style.opacity=v;sp.style.transform=`translateY(${(1-v)*6}px)`;
  });

  el.querySelectorAll("[data-in],[data-cue]").forEach(e=>e.classList.contains("s")?stampIn(e,lt,e._t0):pop(e,lt,e._t0));
  FX[s.id]?.(lt,el,s);
}
window.renderAt=renderAt;
window.TOTAL=CFG.total;
window.STILLS=CFG.scenes.map((s,i)=>[String(i+1).padStart(2,"0")+"-"+s.id,s.win1-0.05]);

/* ---------- mod render vs pratonton ---------- */
const q=new URLSearchParams(location.search);
if(q.has("safe"))safeOverlay($("#frame"));
if(q.has("render")){
  document.body.classList.add("render");
  $("#wrap").style.cssText="width:540px;height:960px";
  renderAt(+q.get("t")||0);
}else{
  const wrap=$("#wrap"),frame=$("#frame"),au=$("#vo"),seek=$("#seek"),btn=$("#play");
  function fit(){const k=Math.min(1,(innerHeight-90)/960,(innerWidth-32)/540);wrap.style.width=540*k+"px";wrap.style.height=960*k+"px";frame.style.transform=`scale(${k})`;}
  addEventListener("resize",fit);fit();
  au.src=CFG.audio;seek.max=CFG.total;
  const fmt=t=>`${Math.floor(t/60)}:${(t%60).toFixed(1).padStart(4,"0")}`;
  function show(t){renderAt(t);seek.value=t;$("#time").textContent=fmt(t);}
  btn.onclick=()=>{au.paused?au.play():au.pause();};
  au.onplay=()=>{btn.textContent="❚❚ Jeda";(function loop(){show(au.currentTime);if(!au.paused)requestAnimationFrame(loop);})();};
  au.onpause=()=>{btn.textContent="▶ Main";};
  seek.oninput=()=>{au.currentTime=+seek.value;show(+seek.value);};
  $("#jumps").innerHTML=CFG.scenes.map((s,i)=>`<button data-t="${s.win0}">${i+1}</button>`).join(" ");
  $("#jumps").onclick=e=>{const t=e.target.dataset.t;if(t!==undefined){au.currentTime=+t;show(+t);}};
  const sb=$("#safeBtn");if(sb)sb.onclick=()=>{const ov=document.querySelectorAll(".safe-ov");ov.length?ov.forEach(o=>o.remove()):safeOverlay(frame);};
  show(+q.get("t")||0);
}
})();
