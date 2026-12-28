const policyPage={
 "entropy-rl":{id:"A",name:"Entropy RL",description:"추가 프레임을 본 뒤 답변의 token entropy가 얼마나 줄었는지를 보상으로 삼아 관측 시각 선택을 학습했습니다."},
 "tiou-rl":{id:"B",name:"tIoU RL",description:"추가 프레임을 본 뒤 예측 구간과 GT의 tIoU가 얼마나 늘었는지를 보상으로 삼아 관측 시각 선택을 학습했습니다."},
 "untrained":{id:"untrained",name:"학습 전 모델의 관측 시각 선택",description:"추가 학습 없이 첫 예측과 영상을 보고 모델이 직접 관측 시각을 골랐습니다."}
};
const boardIds={initial:"B",uniform:"U",sft:"GT-SFT-B",sft_uniform:"GT-SFT-U",A:"entropy-rl",B:"tiou-rl",untrained:"untrained"};
let detailPolicy=null;
function selectDetail(hash){
 const key=hash.get("method"),page=Object.hasOwn(policyPage,key)?policyPage[key]:null;
 detailPolicy=page?{...page,key}:null;
 const root=$("comparison");
 root.dataset.method=detailPolicy?.key||"";
 root.querySelector(".overview").hidden=!!page;
 root.querySelector(".title h1").textContent=page?page.name:"관측 시각 선택 방법 비교";
 document.title=root.querySelector(".title h1").textContent+" / Charades-TimeLens / Test "+data.queries+" query";
 $("scope").textContent="Charades-TimeLens / Test "+data.queries+" query / Qwen3-VL-8B-Instruct"+(page&&page.id!=="untrained"?" / 5 epoch":"");
 $("voi-about").textContent=page?page.description:"이전 링크에서 선택한 두 방법의 예측과 입력 프레임을 같은 영상에서 보여 줍니다.";
 $("voi-statistics").open=false;
 $("voi-legend").textContent=(page?"ΔmIoU는 첫 예측 대비 변화량입니다.":"ΔmIoU는 기준 대비 변화량입니다.")+" R@τ는 전체 Test query 중 tIoU가 τ 이상인 비율(%)입니다.";
 $("layout").querySelector(".list-head span:last-child").textContent=page?"첫 예측 대비 ΔtIoU":"ΔtIoU";
 return !!page;
}
function updateComparisonLink(){
 const params=new URLSearchParams({split:"test",ref:boardIds[methods[pair[0]].id],vs:boardIds[methods[pair[1]].id]});
 if(current)params.set("sample",current.sample_key);
 $("voi-compare").href="../../../method-comparison/viewer.html#"+params;
}
function showRequestedTimes(target,o){
 const line=target.querySelector(".observation-line");
 line.querySelector(".observation-label b").textContent=detailPolicy.name;
 if(!o.timestamps?.length)return;
 const times=el("div",null,"voi-requests");
 times.append(el("b","모델이 고른 시각 "+o.timestamps.length+"개 (초)"),el("p",o.timestamps.join(", ")));
 line.insertBefore(times,line.querySelector(".times"));
}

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
  if(detailPolicy&&!ref&&!compare)continue;
  const tr=body.insertRow(),th=el("th");
  th.scope="row";
  if(!detailPolicy&&methods[idx-1]?.group!==m.group){
   tr.classList.add("group-start");
   th.append(el("span",m.group==="후속 실험"?m.group:"Baseline · "+m.group,"group-caption"));
  }
  if(ref||compare)tr.dataset.role=ref?"ref":"vs";
  const btn=el("button",m.label);
  btn.type="button";btn.disabled=ref;btn.dataset.method=m.id;
  btn.setAttribute("aria-pressed",String(compare));
  btn.onclick=()=>changePair(left,idx);
  th.append(detailPolicy?(ref?"첫 예측":detailPolicy.name):btn);tr.append(th);
  if(!detailPolicy&&(ref||compare))th.append(el("small",ref?"기준":"비교"));
  const change=ref?null:data.pairs.find(p=>p.left===left&&p.right===idx);
  tr.append(el("td",m.values[0]),el("td",ref?"—":change.delta[0],ref?"":color(Number(change.delta[0]))));
  for(const val of m.values.slice(1))tr.append(el("td",val));
 }
}
