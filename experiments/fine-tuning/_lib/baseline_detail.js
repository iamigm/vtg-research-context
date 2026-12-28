/* Single-method view. Its filter, sort and export operate on one prediction per query. */
function initBaseline() {
 const choose=$("reference");
 choose.replaceChildren(...methods.map(m=>new Option(m.label,m.id)));
 const oldFilter=$("filter");
 Object.assign(filters,{hit:r=>r.a>=.5,miss:r=>r.a<.5});
 Object.assign(sorters,{best:(a,b)=>b.a-a.a,worst:(a,b)=>a.a-b.a});
 oldFilter.replaceChildren(...[["all","전체"],["hit","tIoU ≥ 0.5"],["miss","tIoU < 0.5"],["invalid","무효 응답"],["over","영상 길이 초과"]].map(([k,s])=>new Option(s,k)));
 $("sort").replaceChildren(...[["original","평가 순서"],["best","높은 tIoU 순"],["worst","낮은 tIoU 순"],["video","video ID 순"]].map(([k,s])=>new Option(s,k)));
 function openMethod(key) {
  const selected=methods[byId(choose.value)];
  pair=[byId(choose.value)];
  rows=cohort.map((r,i)=>{
   const output=selected.byKey.get(r.sample_key).free;
   return {...r,i,a:output.iou,outputs:[output],words:[r.query,r.video_id,r.sample_key].join(" ").toLowerCase()};
  });
  const label=selected.group.split(" · ")[0];
  $("method-title").textContent=label;
  $("scope").textContent="Qwen3-VL-8B-Instruct, 영상 "+data.queries+"개";
  $("method-note").textContent=selected.id.startsWith("epoch_")?"Val에서 각 epoch의 예측을 확인할 수 있습니다. Test에서는 미리 정한 epoch 5를 사용했습니다.":
   selected.id.startsWith("GT-SFT")?"Train 256개에서 GT 구간을 예측하도록 5 epoch 학습한 모델입니다.":
   "별도 학습 없이 원본 모델로 예측했습니다.";
  const result=data.pairs.find(s=>s.left===selected.id);
  const line=el("tr");
  line.append(el("th",data.scope==="val"?"Val":"Test"),...result.values[0].map(s=>el("td",s)));
  $("scores").tBodies[0].replaceChildren(line);
  $("scores").tHead.rows[0].cells[0].textContent="분할";
  refresh(key);
 }
 function readMethod() {
  const h=new URLSearchParams(location.hash.slice(1));
  if(h.has("ref")&&h.has("vs")){
   const url=new URL("../../../method-comparison/viewer.html",location.href);
   url.hash=h.toString();
   (window.parent===window?window:window.parent).location.replace(url.href);
   return;
  }
  const mid=h.get("method");
  choose.value=byId(mid)>=0?mid:"B";
  for(const [select,k,defaultValue] of [[oldFilter,"filter","all"],[$("sort"),"sort","original"]]){
   select.value=h.get(k);if(select.selectedIndex<0)select.value=defaultValue;
  }
  $("search").value=h.get("q")||"";
  openMethod(h.get("sample"));
 }
 choose.onchange=()=>{oldFilter.value="all";openMethod(current?.sample_key);};
 $("export").onclick=exportBaseline;
 $("scope-count").textContent="pilot "+data.queries+" query";
 $("status").hidden=true;$("layout").hidden=false;
 readMethod();
 document.body.dataset.split=data.scope;document.body.dataset.ready="true";
 addEventListener("hashchange",()=>{if(requestedSplit()!==data.scope)location.reload();else readMethod();});
}
function exportBaseline(){
 const m=methods[pair[0]];
 const rows=[["split","sample_key","video_id","query","gt_start_s","gt_end_s","method","start_s","end_s","tIoU","answer"],
 ...visible.map(r=>[data.scope,r.sample_key,r.video_id,r.query,...r.gt,m.label,...(r.outputs[0].interval||[null,null]),r.a,r.outputs[0].answer])];
 const field=x=>'"'+String(typeof x==="string"&&/^\s*[=+@-]/.test(x)?"'"+x:x??"").replaceAll('"','""')+'"';
 const blob=new Blob(["\ufeff",rows.map(row=>row.map(field).join(",")).join("\r\n")],{type:"text/csv;charset=utf-8"});
 const a=el("a");a.href=URL.createObjectURL(blob);a.download=data.scope+"_"+m.id+"_"+visible.length+".csv";
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
