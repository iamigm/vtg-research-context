const scope=()=>"val", currentView=()=>new URLSearchParams({split:"val"});
async function load(){
 const seq=++rev,item=subset[$("picker").selectedIndex];
 delete document.body.dataset.sample;
 if(!item){noSamples();return}
 selected=item.key;stop=null;video.pause();
 try{
   const path=rawURL(item.groups.B0.path),g=await get(path);
   if(seq!==rev)return;
   if(g.arm!=="B"||g.epoch!==0||g.split!=="val"||g.sample_key!==selected)throw Error("샘플 불일치");
   active=g;
   const r=g.rollouts[0],init=g.initial_input,n=init.frame_ids.length,total=r.merged_input.frame_ids.length;
   $("query").textContent=g.query;
   $("id").textContent=g.video_id+" / "+f(g.duration,2)+"초 / 원본 "+f(g.source_fps,2)+" FPS";
   $("budget").textContent="2 FPS uniform sampling으로 "+n+"장 입력 (실제 "+f(n/g.duration,2)+" FPS). "+(total-n)+"장 추가 후 전체 평균 "+f(total/g.duration,2)+" FPS.";
   if(video.dataset.id!==g.video_id){video.src=item.media;video.dataset.id=g.video_id}
   const axis=el("div",undefined,"axis");axis.append(el("span","0초"),el("span","영상 시간"),el("span",f(g.duration,1)+"초"));
   const head=el("div",undefined,"lane");head.append(el("b","조건"),axis,el("b","구간 (초)"),el("b","tIoU"));
   $("lanes").replaceChildren(head);lane("GT",g.gt,null);
   lane("첫 예측",g.initial.interval,g.initial.iou);
   lane("가설 검증 후",r.final.interval,r.final.iou,r.rounds);
   $("score").replaceChildren(el("b","최종 tIoU − 첫 tIoU"),delta(r.final.iou-g.initial.iou));
   $("baseline").replaceChildren(prediction("첫 예측",g.initial),lazyGallery("초기 프레임 "+n+"장 보기",init,false),details("처음 입력한 지시",el("pre",db.question.replace("{}",g.query))));
   $("rounds").replaceChildren(...r.rounds.map((_,j)=>{
     const c=roundCard(g,"B",j,0);c.id="turn"+(j+1);
     c.querySelector("h3").textContent=(j+1)+"회차 가설 검증";return c;
   }),prediction("최종 예측",r.final,g.initial.iou),details("최종 예측 입력 원문",el("pre",db.question.replace("{}",g.query)+r.reader_history)));
   const hash=currentView();hash.set("sample",selected);saveNavigation(hash);
   $("sources").replaceChildren(link("샘플 링크","../../viewer.html#"+hash),link("원본 영상",item.media),link("원자료 JSON",path),link("다른 방법과 비교",db.board+"#split=val&ref=B&vs=frozen-pre-val-epoch-0&sample="+selected));
   $("status").textContent="";$("record").hidden=false;
   Object.assign(document.body.dataset,{sample:selected,split:"val"});
   window.dispatchEvent(new Event("rollout:context"));
 }catch(e){if(seq===rev){$("record").hidden=true;$("status").textContent=e.message}}
}
(async()=>{
 db=await get($("source").dataset.url);
 for(const file of db.csv)$("downloads").append(link(file.name+" CSV",file.url));
 initNavigation();resetSearch(true);
 setSampleRows(db.splits.val,x=>({a:x.base,b:x.groups.B0.scores[0],invalid:x.groups.B0.failures[0],over:x.groups.B0.over[0]}),false);
})().catch(e=>{$("status").textContent=e.message});
