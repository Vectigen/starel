const el = id => document.getElementById(id);
const set = (id,s) => { el(id).textContent = s; };
const pct = (p,n=2) => (p*100).toFixed(n)+"%";
const fmt = x => Math.abs(x)>=1e5 || (x!==0 && Math.abs(x)<.0001) ? x.toExponential(2)
  : x.toFixed(isCO || (x!==0 && Math.abs(x)<.1) ? 5:2);
const short = n => n.toLocaleString("en-US");
const names = new Map(Object.entries({
  clean_only:"Clean only",constant:"Constant",pooled:"Pooled",matched:"Matched",shifted:"Wrong pairs",
  perturbed:"Perturbed",clean:"Clean",single:"One atmosphere", mixture:"Mixture", widen:"Wider intervals",
  stationary:"No rotation", gaussian:"Gaussian", pupil:"Stable pupil",
  jitter_small:"Small pointing change", jitter_large:"Large pointing change",
  gain_bound:"Gain at limit", width_change:"Width change", unknown_axis:"Unknown axis",
  closer:"Half separation", single_star:"Single stars", blend:"Blends"
}));
const label = s => isDemo || isCO ? names.get(s) || s : s;
let isDemo=false,isCO=false, data, digest, evaluate, current, ticket=0, stressCase;
const decimal = x => Number(x.toFixed(1)).toString();


function save(body,type,name) {
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([body],{type}));
  a.download=name;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function cells(section,items,headers=false) {
  const row=section.insertRow();
  items.forEach((s,i)=>{
    const head=headers || !i;
    const c=document.createElement(head?"th":"td");
    if (head) c.scope=headers?"col":"row";
    c.textContent=s;
    row.append(c);
  });
}
function table(id,cols) {
  const t=el(id).querySelector("table") || el(id);
  t.tHead.replaceChildren();
  t.tBodies[0].replaceChildren();
  cells(t.tHead,cols,true);
  return t.tBodies[0];
}

function plot(r,u) {
  const svg=el("plot");
  svg.replaceChildren();
  const add=(tag,attrs,text)=>{
    const n=document.createElementNS("http://www.w3.org/2000/svg",tag);
    for(const [key,v] of Object.entries(attrs)) n.setAttribute(key,v);
    if (text!==undefined) n.textContent=text;
    svg.append(n);
  };
  const endpoints=[r.baseline,r.candidate].map(arm=>arm.endpoints.map(p=>p.mae));
  const values=endpoints.flat();
  const left=70,right=510, top=39,bottom=199;
  const max=Math.max(...values), min=Math.min(...values);
  const scale=max-min || max*.2 || 1;
  let lo=Math.max(0,min-scale*.12),hi=max+scale*.12;
  if(max===min){lo=Math.max(0,min-scale/2);hi=max+scale/2;}
  const X=p=>left+p*(right-left), Y=v=>top+(hi-v)/(hi-lo)*(bottom-top);
  const line=(x1,y1,x2,y2,stroke,width=1,dash="")=>add("line",
    {x1,y1,x2,y2,stroke,"stroke-width":width,"stroke-dasharray":dash});
  const text=(x,y,s,anchor="middle")=>add("text",{x,y,"text-anchor":anchor,
    "font-size":13.4,fill:"#415750"},s);
  const caption="Mean absolute error"+(u?" ("+u+")":"");
  add("title",{id:"chartTitle"},caption+" · "+label(r.baseline.name)+" "+
    endpoints[0].map(fmt).join(" to ")+", "+label(r.candidate.name)+" "+endpoints[1].map(fmt).join(" to "));
  text(left,17,caption,"start");
  for(let i=0;i<=4;i++){
    const x=X(i/4),y=top+(bottom-top)*i/4;
    line(left,y,right,y,"#c9d1c9");
    text(left-10,y+4,Number((hi-(hi-lo)*i/4).toPrecision(3)).toString(),"end");
    text(x,221,i*25+"%");
  }
  const cut=r.crossings.mae.fraction;
  if (cut!==null) line(X(cut),top,X(cut),bottom,"#70857a",1.4,"3 4");
  line(X(r.fraction),top,X(r.fraction),bottom,"#12322e",1.4);
  endpoints.forEach(([a,b],i)=>{
    const color=i?"#006a61":"#a33a19";
    const dy=Y((1-r.fraction)*a+r.fraction*b);
    line(left,Y(a),right,Y(b),color,3,i?"":"8 5");
    add("circle",{cx:X(r.fraction),cy:dy,r:i?5:6,fill:color,stroke:"#f6f5ef","stroke-width":1.5});
  });
}
function tell(key,prefix,r) {
  const info=r.crossings[key],p=info.fraction;
  const d=r.candidate.endpoints.map((v,i)=>v[key]-r.baseline.endpoints[i][key]);
  const name=label(r.candidate.name);
  const value=p===null?(info.kind==="tie"?"Tie":"No crossing"):pct(p);
  let sentence;
  if(info.kind==="tie") sentence="Both methods agree at every mix.";
  else {
    const edge=d[p===0?1:0] < 0?"lower":"higher";
    const other=edge==="lower"?"higher":"lower";
    const goal=key==="mae"?"error":"joint yield";
    if(info.kind==="crossing") sentence=name+" has "+edge+" "+goal+" below this share and "+other+" "+goal+" above it.";
    else sentence=name+" has "+edge+" "+goal+(p===null?" at every mix.":" away from this tie.");
  }
  set(prefix+"Root",value);
  set(prefix+"Story",sentence);
  const span=info.deletion_range;
  const missing=info.no_unique_root;
  const range=span && (span[0]===span[1] ? pct(span[0],1) : pct(span[0],1)+"–"+pct(span[1],1));
  let deletion="No single state removal produces a unique crossing.";
  if(span) {
    deletion=missing ? "Removing one state gives a tie at "+range+" in "+(r.states-missing)+" of "+r.states+" checks."
      : "Omit one state at a time · "+range+".";
  }
  set(prefix+"Sensitivity",deletion);
}

function draw() {
  const p=Number(el("share").value)/100, unit=el("unit").value.trim();
  const r=current=evaluate(p,unit,digest);
  const u=unit?" "+unit:"";
  const a=r.baseline,b=r.candidate,base=label(a.name),test=label(b.name);
  const panel=label(r.panels[1]);
  set("baseName",base);set("testName",test);
  set("shareLabel",isCO ? "Share of "+panel.toLowerCase()+" spectra" : "Share of "+(isDemo?panel.toLowerCase():panel));
  const share=decimal(p*100)+"%";
  set("readout",share);set("at","At "+share+" · "+panel);
  plot(r,unit);
  tell("mae","error",r);tell("yield","yield",r);
  const diff=b.mixed.mae-a.mixed.mae;
  set("decision",diff===0?"The methods tie on mean error.":
      (diff<0?test:base)+" reduces mean error by "+fmt(Math.abs(diff))+u+" at this mix.");
  const tbody=table("metrics",["Measure",base,test,"Change"]);
  for (const [key,title] of Object.entries({mae:"Mean absolute error",yield:"Accepted and covered",
      miss:"Accepted but missed",acceptance:"Accepted",conditional_coverage:"Coverage if accepted",width:"Mean interval width"})){
    const numeric=["mae","width"].includes(key);
    const value=x=>x===null?"—":numeric?fmt(x)+u:pct(x,1);
    const x=a.mixed[key],y=b.mixed[key],d=x===null||y===null?null:y-x;
    cells(tbody,[title,value(x),value(y),d===null?"—":(d>0?"+":"")+
      (numeric?fmt(d)+u:(d*100).toFixed(2)+" pp")]);
  }
  const shift=b.mean_paired_change-a.mean_paired_change;
  cells(tbody,["Paired change",fmt(a.mean_paired_change)+u,fmt(b.mean_paired_change)+u,
      (shift>0?"+":"")+fmt(shift)+u]);
  if(isCO) {
    el("demoNote").firstElementChild.textContent="Carbon-to-oxygen ratio · External simulations";
    set("stress","The matched model moved 22.7% less between panels than the pooled model. Its error increased on all four perturbed test groups, including in the noise-free check. Compare with the constant model to see why stability alone can mislead.");
  }
  const endpoint=table("endpoints",["Panel","Method","Error","Joint yield","Accepted","Width"]);
  r.panels.forEach((name,i)=>{
    for(const m of [a,b]) {
      const t=m.endpoints[i];
      cells(endpoint,[label(name),label(m.name),fmt(t.mae)+u,pct(t.yield),pct(t.acceptance),fmt(t.width)+u]);
    }
  });
  if (isDemo) {
    el("demoNote").firstElementChild.textContent="Observation design · Simulated receiver";
    const [stable,fixed,changed]=stressCase.map(m=>(1-p)*m[0].mae+p*m[1].mae);
    const root=(fixed-stable)/(changed-stable);
    const note=root>=0 && root<=1?"The advantage disappears if "+pct(root,1)+" of rotated observations experience the simulated width change.":"Even the simulated width change leaves lower error than the fixed baseline at this mix.";
    set("stress","Separate comparison at "+share+" "+panel.toLowerCase()+". Stable rotation gives "+fmt(stable)+" K mean error versus "+fmt(fixed)+" K without rotation. "+note+" This assumes identical drift rates for each panel and a fixed no-rotation reference.");
  }
}
function selectModels(event) {
  const a=el("base"),b=el("test");
  if (a.value===b.value) {
    const change=event?.target===a?b:a;
    change.value=data.arms.find(name=>name!==a.value);
  }
  evaluate=Paired.analyse(data,a.value,b.value,el("second").value);
  draw();
}
function clear() {
  el("analysis").hidden=true;
  for(const id of ["reset","opacity"]) el(id).setAttribute("aria-pressed","false");
  el("issue").hidden=true;
  current=null;
  set("tag","Paired model comparison");
  set("headline","When does a second model help?");
  set("fileName","Checking predictions…");set("count","");
}
function problem(message) {
  clear();
  set("fileName","No active comparison");
  set("issue",message);
  el("issue").hidden=false;
  el("guide").open=true;
}
async function openFile(files,co=false) {
  const id=++ticket;
  clear();
  try {
    if (files && files.length!==1) throw Error("Choose one CSV containing both methods.");
    const file=files?.[0];
    if (file && file.size>Paired.limit) throw Error("The file exceeds 16 MiB.");
    const bytes=file?await file.arrayBuffer():new TextEncoder().encode(co ? OPACITY : DEMO);
    const sha=globalThis.crypto?.subtle ? Array.from(new Uint8Array(
      await crypto.subtle.digest("SHA-256",bytes)),n=>n.toString(16).padStart(2,"0")).join(""):null;
    if (id!==ticket) return;
    const text=new TextDecoder("utf-8",{fatal:true}).decode(bytes);
    data=Paired.parse(text);
    digest=sha;
    isDemo=!file && !co;
    isCO=!file && co;
    el("reset").setAttribute("aria-pressed",String(isDemo));
    el("opacity").setAttribute("aria-pressed",String(isCO));
    if(isDemo) {
      const first=Paired.analyse(data,"stationary","pupil","blend")(0);
      const last=Paired.analyse(data,"stationary","width_change","blend")(0);
      stressCase=[first.candidate.endpoints,first.baseline.endpoints,last.candidate.endpoints];
    }
    set("fileName",file?file.name:isCO?"Opacity simulation":"Sonora simulation");
    set("count",data.states.size+" states × "+data.draws+(data.draws===1?" draw":" draws")+" · 2 panels · "+data.arms.length+" methods · "+short(data.rows)+" rows");
    set("tag",isDemo || isCO?"Paired model comparison   /   Synthetic spectra":"Paired model comparison   /   Local CSV");
    set("headline",isCO?"Does greater stability improve accuracy?":isDemo?"When does fitting a companion help?":"Where do the models trade places?");
    for(const key of ["base","test","second"]) {
      const options=key==="second"?data.panels:data.arms;
      el(key).replaceChildren(...options.map(v=>new Option(label(v),v)));
    }
    el("test").selectedIndex=1;
    el("second").selectedIndex=1;
    if(isCO){ el("base").value="pooled"; el("test").value="matched"; }
    el("unit").value=isDemo?"K":isCO?"C/O":"";
    el("unit").disabled=isDemo || isCO;
    el("share").value="25";
    el("demoNote").hidden=!isDemo && !isCO;
    el("guide").open=false;
    selectModels();
    el("analysis").hidden=false;
  } catch(e) { if (id===ticket) problem(e.message); }
}
for (const key of ["test","base","second"]) el(key).addEventListener("change",selectModels);
for (const key of ["share","unit"]) el(key).addEventListener("input",draw);
el("upload").onclick=()=>el("file").click();
el("file").onchange=event=>{
  const list=Array.from(event.target.files);
  event.target.value="";
  if (list.length) openFile(list);
};
el("sample").onclick=()=>save(sample,"text/csv","starel-template.csv");
el("demoCSV").onclick=()=>save(DEMO,"text/csv","starel-simulation.csv");
el("save").onclick=()=>{if(current)save(JSON.stringify(current,null,2)+"\n","application/json","starel-comparison.json");};
el("reset").onclick=()=>openFile();
el("opacity").onclick=()=>openFile(undefined,true);
el("coCSV").onclick=()=>save(OPACITY,"text/csv","starel-opacity.csv");
window.addEventListener("dragover",e=>{e.preventDefault();document.body.classList.add("dropping");});
window.addEventListener("dragleave",e=>{if(!e.relatedTarget)document.body.classList.remove("dropping");});
window.addEventListener("drop",e=>{
  e.preventDefault();document.body.classList.remove("dropping");openFile(Array.from(e.dataTransfer.files));
});
openFile();
