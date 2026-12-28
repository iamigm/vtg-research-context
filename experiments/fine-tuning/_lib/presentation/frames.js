"use strict";
const frameRoot="../../../../../artifacts/", frameData=new Map();
function metadata(path){
 if(!frameData.has(path))frameData.set(path,read(frameRoot+path).then(JSON.parse));
 return frameData.get(path);
}
async function frameCanvas(key,id,hw,pts,imageRoot){
 if(imageRoot){
  const image=new Image();
  image.src=frameRoot+imageRoot+encodeURIComponent(key)+"/"+String(id).padStart(6,"0")+".png";
  await image.decode();
  if(image.naturalWidth!==hw[1]||image.naturalHeight!==hw[0])throw Error("저장된 입력 이미지 크기 불일치");
  const button=el("button",null,"rgb-frame"),canvas=el("canvas");
  canvas.width=hw[1];canvas.height=hw[0];canvas.getContext("2d").drawImage(image,0,0);
  button.type="button";button.append(canvas,el("span","원본 "+id+" ("+pts.toFixed(3)+"초)"));
  button.onclick=()=>{video.pause();stopAt=pending=null;video.currentTime=pts;};
  return button;
 }
 const dir="common/charades_timelens/pixels/"+encodeURIComponent(key)+"/";
 let {data:layout}=await metadata(dir+"layout.json");
 let index=layout.loc[id],file=dir+"rgb.npy";
 if(index===undefined){
  const extra="runs/charades-timelens/entropy-rl-tiou-rl/pilot/256/cache/pixels/"+encodeURIComponent(key)+"/";
  layout=await metadata(extra+"extra.json");index=layout.ids.indexOf(id);file=extra+"extra.npy";
 }
 const [h,w]=hw,n=h*w,start=128+3*n*index;
 if(!(index>=0))throw Error("프레임을 찾을 수 없습니다.");
 const response=await fetch(frameRoot+file,{headers:{Range:"bytes="+start+"-"+(start+3*n-1)}});
 if(response.status!==206){await response.body?.cancel();throw Error("서버의 구간 읽기를 확인하세요.");}
 const rgb=new Uint8Array(await response.arrayBuffer());
 if(rgb.length!==3*n)throw Error("프레임 크기가 다릅니다.");
 if(window.crypto?.subtle){
  const hash=await crypto.subtle.digest("SHA-256",rgb);
  if(Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,"0")).join("")!==layout.rgb_sha[id])throw Error("RGB 검증 실패");
 }
 const button=el("button",null,"rgb-frame"),canvas=el("canvas");
 canvas.width=w;canvas.height=h;
 const context=canvas.getContext("2d"),image=context.createImageData(w,h);
 for(let i=0;i<n;i++){image.data[4*i]=rgb[i];image.data[4*i+1]=rgb[n+i];image.data[4*i+2]=rgb[2*n+i];image.data[4*i+3]=255;}
 context.putImageData(image,0,0);
 button.type="button";button.append(canvas,el("span","원본 "+id+" ("+pts.toFixed(3)+"초)"));
 button.onclick=()=>{video.pause();stopAt=pending=null;video.currentTime=pts;};
 return button;
}
function frameTimeline(m,method,o,r,base,side){
 const line=el("div",null,"observation-line"),head=el("div",null,"observation-label");
 const ids=m.rgb_ids||m.frame_ids,pts=m.rgb_pts||m.source_pts,dup=m.duplicate||m.added.map(()=>false);
 const count=m.added.filter(Boolean).length*2,reuse=dup.filter(Boolean).length*2;
 const hit=pts.filter((t,j)=>m.added[j>>1]&&!dup[j>>1]&&t>=r.gt[0]&&t<=r.gt[1]).length;
 const mode=!count?"uniform 2 FPS":reuse?"기본 프레임 재사용":/^L[1-4]$/.test(method.id)?"사분구간 증량":o.timestamps?.length?"모델이 추가 시각 선택":"uniform 추가";
 head.append(el("b",(typeof methodMode!=="undefined"&&methodMode?"":side?"비교  ":"기준  ")+method.label),el("span",mode+", 실제 평균 "+(ids.length/r.duration).toFixed(2)+" FPS ("+ids.length+"장)"));
 line.append(head,el("div","원본 "+Number(base.source_fps).toFixed(2)+" FPS, 입력 "+m.hw[1]+" × "+m.hw[0]+" px, "+m.visual_tokens.toLocaleString()+" visual tokens","small"));
 if(count)line.append(el("div","새로 추출 "+(count-reuse)+"장 중 GT 내부 "+hit+"장, 재사용 "+reuse+"장","small"));
 if(o.trajectory)line.append(link("이 영상의 전체 관측 과정과 생성 원문",typeof traceLink==="function"?traceLink(method,o,r):o.trajectory));
 if(o.conversation){
  const c=o.conversation;
  line.append(el("p","위 FPS와 시간축은 첫 영상만 나타냅니다. 이후 같은 대화에서 이미지 3장을 추가로 봤습니다. 추가 이미지에는 총 "+c.tokens+"개의 시각 토큰을 썼습니다.","small"));
  const times=el("details",null,"times");
  times.append(el("summary","세 번의 요청 시각과 실제 이미지 시각"));
  for(const [j,request] of c.requested.entries()){
   const format=t=>Number.isFinite(t)?t.toFixed(3)+"초":"없음";
   times.append(el("p",(j+1)+"회차 요청 "+format(request)+", 중앙 PTS "+format(c.centers[j])+
      (c.pts[j].length>1?", 전체 PTS "+c.pts[j].map(format).join(", "):"")));
  }
  line.append(times);
 }
 if(o.timestamps?.length){
  const times=el("details",null,"times");
  times.append(el("summary","모델이 요청한 시각과 실제 추출 시각 "+o.timestamps.length+"개 (초)"));
  const table=el("table"),heading=table.createTHead().insertRow(),body=table.createTBody();
  for(const h of ["요청 시각","실제 PTS","평균 PTS − 요청"])heading.append(el("th",h));
  o.timestamps.forEach((t,i)=>{
   const times=(o.request_frames||o.requested_pairs)[i].map(id=>pts[ids.indexOf(id)]);
   const tr=body.insertRow();
   for(const x of [o.request_frames?String(t):t.toFixed(1),times.map(v=>v.toFixed(3)).join(" / "),(times.reduce((a,b)=>a+b,0)/times.length-t).toFixed(3)])tr.append(el("td",x));
  });
  times.append(table);line.append(times);
 }
 const track=el("div",null,"sampling samples-track"),detail=el("div",null,"pair-detail"),gallery=el("div",null,"rgb-grid");
 const kind=i=>dup[i]?"재사용 프레임":m.added[i]?"추가 추출 프레임":"기본 프레임";
 let cursor=-1;
 async function inspect(i){
  const j=2*i;
  if(cursor===i)return;
  cursor=i;
  for(const btn of track.children)btn.setAttribute("aria-pressed",String(btn===track.children[i]));
  detail.textContent=kind(i)+", 모델 표기 "+m.time_strings[i]+", 원본 PTS "+pts.slice(j,j+2).map(t=>t.toFixed(3)).join(" / ")+"초";
  gallery.textContent="모델 입력 프레임을 읽는 중…";
  try{
   const frames=await Promise.all(ids.slice(j,j+2).map((id,k)=>frameCanvas(r.sample_key,id,m.hw,pts[j+k],o.image_root)));
   if(cursor===i)gallery.replaceChildren(...frames);
  }catch(err){if(cursor===i){gallery.textContent=err.message;cursor=-1;}}
 }
 track.setAttribute("aria-label",method.label+" 영상 시간 (초)");
 for(let i=0;i<m.centers.length;i++){
  const btn=el("button",null,dup[i]?"repeat":m.added[i]?"add":"base");
  btn.type="button";btn.style.left=(100*clip(m.centers[i]/r.duration))+"%";
  btn.title=kind(i)+" ("+m.centers[i].toFixed(3)+"초)";btn.setAttribute("aria-label",btn.title);
  btn.onclick=()=>{inspect(i);video.pause();stopAt=pending=null;video.currentTime=m.centers[i];};
  track.append(btn);
 }
 const axis=el("div",null,"row small");
 axis.append(el("span","0"),el("span","영상 시간 (초)"),el("span",r.duration.toFixed(2)));
 line.append(track,axis,detail,gallery);
 const more=el("details",null,"times");
 more.append(el("summary","전체 입력 프레임과 모델 timestamp"));
 more.ontoggle=()=>{
  if(!more.open||more.children.length>1)return;
  const table=el("table"),head=table.createTHead().insertRow(),body=table.createTBody();
  for(const s of ["구분","원본 프레임 ID","원본 PTS (초)","모델 표기"])head.append(el("th",s));
  m.centers.forEach((_,i)=>{
   const tr=body.insertRow(),btn=el("button",kind(i));btn.onclick=()=>inspect(i);
   tr.insertCell().append(btn);
   for(const s of [ids.slice(2*i,2*i+2).join(" / "),pts.slice(2*i,2*i+2).map(x=>x.toFixed(3)).join(" / "),m.time_strings[i]])tr.append(el("td",s));
  });
  more.append(table);
 };
 line.append(more);
 inspect(Math.max(0,m.added.indexOf(true)));
 return line;
}
async function observe(r){
 const target=$("observation");delete target.dataset.ready;
 target.replaceChildren(el("p","프레임 정보를 확인하고 있습니다.","small"));
 try{
  const input=c=>metadata("common/charades_timelens/inputs/"+encodeURIComponent(r.sample_key)+"/"+c+".json");
  const base=await input("B");
  const inputs=await Promise.all(r.outputs.map(o=>o.timeline||(o.added?o:input(o.observed||o.condition||"B"))));
  if(current!==r)return;
  const head=el("div",null,"observation-heading");
  head.append(el("b","모델 입력 프레임"),el("span","uniform 2 FPS","base"),el("span","추가 추출","add"),el("span","재사용","repeat"));
  target.replaceChildren(head,el("p","세로선 하나는 Qwen3-VL이 시간축으로 병합하는 두 프레임입니다. 선을 누르면 실제 입력 이미지가, 이미지를 누르면 해당 시각의 원본 영상이 표시됩니다.","small"));
  inputs.forEach((m,i)=>{
   const o=r.outputs[i];
   if(m.sample_key!==r.sample_key||m.time_strings.length*2!==m.frame_ids.length||m.frame_ids.some((id,j)=>id!==o.frame_ids[j]))throw Error("프레임 정보 불일치");
   target.append(frameTimeline(m,methods[pair[i]],o,r,base,i));
   const measure=document.querySelectorAll("#answers .answer")[i].lastElementChild;
   if(Number.isFinite(o.H))measure.append(el("small","Token entropy "+o.H.toFixed(4)+" nat, 감소량 "+(o.initial_H-o.H).toFixed(4)+" nat"));
   else if(Number.isFinite(o.confidence))measure.append(el("small","Confidence "+o.confidence.toFixed(4)+", "+o.input_tokens.toLocaleString()+" input tokens"));
  });
  target.dataset.ready=r.sample_key;
 }catch(err){if(current===r){target.textContent="입력 시간 확인 실패. "+err.message;console.error(err);}}
}
