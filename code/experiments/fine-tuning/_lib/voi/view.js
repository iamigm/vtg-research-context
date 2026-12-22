async function init(){
 data=JSON.parse(await read($("comparison").dataset.sources));
 methods=data.methods;
 await Promise.all(methods.map(loadMethod));
 cohort=data.order.map(k=>methods[0].byKey.get(k));
 for(const r of cohort){
  for(const m of methods){
   const v=m.byKey.get(r.sample_key);
   if(!v||v.video_id!==r.video_id||v.query!==r.query||Math.abs(v.duration-r.duration)>.00001||
      v.gt[0]!==r.gt[0]||v.gt[1]!==r.gt[1])throw Error(m.label+"의 query가 일치하지 않습니다.");
   m.byKey.set(r.sample_key,{free:{...v,over:(v.interval||[]).some(x=>x>v.duration)}});
  }
 }
 for(const id of cols){
  const groups=new Map();
  for(const m of methods){
   if(!groups.has(m.group))groups.set(m.group,Object.assign(el("optgroup"),{label:m.group}));
   groups.get(m.group).append(new Option(m.label,m.id));
  }
  $(id).replaceChildren(...groups.values());
 }
 $("scope").textContent="Qwen3-VL-8B-Instruct · Test "+data.queries+"개 영상 · 5 epoch 고정";
 $("status").hidden=true;$("layout").hidden=false;
 $("csv").replaceChildren(...data.csv.map(x=>link(x.label,x.path)));
 $("board").hidden=false;
 restore();document.body.dataset.ready="true";
 addEventListener("hashchange",restore);
}
function board(){
 const body=$("all-scores").tBodies[0];
 body.replaceChildren();
 for(const m of methods){
  const left=pair[0],idx=byId(m.id),ref=left===idx,compare=idx===pair[1];
  const tr=body.insertRow(),th=el("th");
  th.scope="row";
  if(methods[idx-1]?.group!==m.group){
   tr.classList.add("group-start");
   th.append(el("span",m.group==="후속 실험"?m.group:"Baseline · "+m.group,"group-caption"));
  }
  if(ref||compare)tr.dataset.role=ref?"ref":"vs";
  const btn=el("button",m.label);
  btn.type="button";btn.disabled=ref;btn.dataset.method=m.id;
  btn.setAttribute("aria-pressed",String(compare));
  btn.onclick=()=>changePair(left,idx);
  th.append(btn);tr.append(th);
  if(ref||compare)th.append(el("small",ref?"기준":"비교"));
  const change=ref?null:data.pairs.find(p=>p.left===left&&p.right===idx);
  tr.append(el("td",m.values[0]),el("td",ref?"—":change.delta[0],ref?"":color(Number(change.delta[0]))));
  for(const val of m.values.slice(1))tr.append(el("td",val));
 }
}
