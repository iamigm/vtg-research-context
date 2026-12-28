// Installed by build_index.add_navigation on Fine-tuning sample browsers.
(() => {
 const grid=document.querySelector('#sample-layout, #layout'), aside=grid?.querySelector(':scope > aside');
 if(!aside || aside.querySelector('.pane-grip'))return;
 const desktop=matchMedia('(min-width:951px)'),storageKey='timelens.samplePanel.width';
 const grip=document.createElement('div'),toggle=document.createElement('button');
 grip.className='pane-grip';grip.tabIndex=0;grip.setAttribute('role','separator');
 grip.setAttribute('aria-orientation','vertical');grip.setAttribute('aria-label','샘플 목록 너비');
 grip.title='드래그하거나 ← → 키로 너비 조절, 두 번 클릭하면 기본 너비';
 aside.id ||= 'sample-pane';grip.setAttribute('aria-controls',aside.id);
 toggle.type='button';toggle.className='pane-toggle';toggle.setAttribute('aria-controls',aside.id);
 aside.append(grip,toggle);grid.classList.add('adjustable-pane');
 let wanted=0,collapsed=false,drag=null;
 try{wanted=Number(localStorage.getItem(storageKey))||0}catch{}
 function draw(){
   if(!desktop.matches)return;
   const w=grid.clientWidth;if(!w)return;
   const min=272,max=Math.max(min,Math.min(760,w-465,Math.floor(w*.55)));
   const px=Math.max(min,Math.min(max,wanted||Math.min(395,Math.round(w*.29))));
   grid.style.setProperty('--sidebar-width',(collapsed?24:px)+'px');
   grid.classList.toggle('pane-closed',collapsed);grid.classList.toggle('pane-narrow',px<390);
   grid.classList.toggle('body-narrow',w-(collapsed?24:px)<740);
   for(const [key,n] of Object.entries({now:collapsed?0:px,min,max}))grip.setAttribute('aria-value'+key,n);
   toggle.title=collapsed?'샘플 목록 펼치기':'샘플 목록 접기';
   toggle.setAttribute('aria-label',toggle.title);toggle.setAttribute('aria-expanded',String(!collapsed));
   toggle.textContent=collapsed?'›':'‹';
 }
 function commit(){try{localStorage.setItem(storageKey,String(wanted))}catch{}}
 function adjust(px){wanted=px;draw();wanted=Number(grip.getAttribute('aria-valuenow'))}
 toggle.onclick=()=>{collapsed=!collapsed;draw()};
 grip.ondblclick=()=>{wanted=0;draw();commit()};
 grip.onkeydown=e=>{
   const x=Number(grip.getAttribute('aria-valuenow'));
   const px={ArrowLeft:x-24,ArrowRight:x+24,Home:1,End:1e4}[e.key];
   if(px!==undefined){e.preventDefault();adjust(px);commit()}
 };
 grip.onpointerdown=e=>{
   if(e.button!==0)return;
   e.preventDefault();grip.setPointerCapture(e.pointerId);
   drag={x:e.clientX,w:aside.getBoundingClientRect().width};grid.classList.add('is-resizing');
 };
 grip.onpointermove=e=>{if(drag)adjust(Math.round(drag.w+e.clientX-drag.x))};
 grip.onlostpointercapture=()=>{drag=null;grid.classList.remove('is-resizing');commit()};
 new ResizeObserver(draw).observe(grid);desktop.addEventListener('change',draw);draw();
})();
