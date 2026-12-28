/* Aggregate view in the existing sample viewer. The original analysis owns all rates. */
(() => {
  'use strict';
  const cfg=window.TOKEN_VIEWER_CONFIG;
  if(!cfg.confidence_summary)return;
  const h=()=>new URLSearchParams(location.hash.slice(1));
  const $=id=>document.getElementById('co-'+id);
  const family='../../viewer.html?view='+encodeURIComponent(cfg.scope+'/confidence_error/');
  const panel=document.createElement('details');
  panel.id='co-panel';
  panel.innerHTML=`
    <summary><span>Confidence와 구간 오류</span><span id="co-scope"></span><span class="co-fold"></span></summary>
    <div class="co-inner">
    <div class="co-controls">
      <label>모델 <select id="co-model" aria-label="그래프 모델"><option value="qwen3">Qwen3-VL-8B</option><option value="qwen25">Qwen2.5-VL-7B</option></select></label>
      <label>비교 조건 <select id="co-kind"><option value="adjusted">GT 길이 · dataset 보정</option><option value="raw">보정 전</option><option value="strict">동일 초 길이 · dataset 보정</option></select></label>
      <label><input type="checkbox" id="co-errors"> 오답만 100%로 보기</label>
      <a href="${family}REPORT.md" target="_blank" rel="noopener">분석 보고서 ↗</a>
    </div>
    <div id="co-status" role="status">저장된 분석을 불러오는 중…</div>
    <div id="co-loaded" hidden>
      <div class="co-keys" id="co-legend"></div>
      <div class="co-line co-head"><span>Confidence</span><span id="co-title"></span><span>오답률 · IoU &lt; 0.5</span></div>
      <div id="co-bands" aria-live="polite"></div>
      <div id="co-readout" aria-live="polite"></div>
      <div class="co-subhead"><b>GT 길이에 따른 오답률</b><label><input id="co-tol" type="checkbox"> 양쪽 경계에 1초 오차 허용</label></div>
      <div id="co-matrix" aria-label="GT 길이와 confidence 분위별 오답률"></div>
      <div class="co-caption" id="co-caption"></div>
    </div></div>`;
  document.querySelector('.token-layout').before(panel);
  const full=cfg.scope.startsWith('full');
  $('scope').textContent=cfg.scope.split('/')[0]+' · '+cfg.queries.toLocaleString('en-US')+' queries';
  if(!full)$('model').options[1].remove();
  const names=['IoU = 0','0 < IoU < 0.3','0.3 ≤ IoU < 0.5','0.5 ≤ IoU < 0.7','IoU ≥ 0.7'];
  const fmt=x=>(100*x).toFixed(1)+'%';
  const count=n=>n.toLocaleString('en-US');
  const modelName=id=>id==='qwen3'?'Qwen3':'Qwen2.5';
  let stats,selected=0;
  function write(h){
    if(panel.open)h.set('confidence','1');else h.delete('confidence');
    for(const [name,value] of [['cm',$('model').value],['adjust',$('kind').value],['errorsOnly',$('errors').checked?'1':''],['tol',$('tol').checked?'1':'']]){
      if(panel.open&&value)h.set(name,value);else h.delete(name);
    }
  }
  function remember(){
    const params=h();write(params);
    history.replaceState(null,'','#'+params);
    window.dispatchEvent(new CustomEvent('rollout:context'));
  }
  function restore(){
    const params=h();
    panel.open=params.has('confidence')||(!params.has('sample')&&!params.has('preset')&&!params.has('step'));
    $('model').value=full&&(params.get('cm')||params.get('model'))==='qwen25'?'qwen25':'qwen3';
    $('kind').value=['strict','raw'].includes(params.get('adjust'))?params.get('adjust'):'adjusted';
    $('errors').checked=params.get('errorsOnly')==='1';
    $('tol').checked=params.get('tol')==='1';
    if(stats)draw();
  }
  function matrix(r){
    const ranges=full?['1–2초','3–8초','8초 초과']:['8초 이하','8초 초과'];
    const bins=ranges.map(()=>Array.from({length:5},()=>[0,0,0]));
    const key=$('tol').checked?'tol_error':'error';
    for(const [s,rows] of Object.entries(r.stratum)){
      const j=Number(s.split('_').pop());
      const i=full?(j<=1?0:j<=3?1:2):j;
      const n=rows.reduce((v,d)=>v+d.n,0);
      rows.forEach((d,k)=>{const c=bins[i][k];c[0]+=d[key]*n;c[1]+=n;c[2]+=d.n;});
    }
    let html='<span>GT 길이</span>'+[1,2,3,4,5].map(n=>'<span>Q'+n+'</span>').join('');
    bins.forEach((row,i)=>{
      html+='<b>'+ranges[i]+'</b>';
      row.forEach(([total,n,observed])=>{
        const p=total/n;
        html+='<span class="co-cell" style="background:color-mix(in srgb,#9e362e '+(p*95)+'%,#fff7ef);color:'+(p>.62?'white':'#2f2423')+'" title="관측 '+count(observed)+' query">'+fmt(p)+'</span>';
      });
    });
    $('matrix').innerHTML=html;
    $('caption').textContent='색상표는 각 길이 범위 안에서 dataset과 GT 길이 분포를 보정한 전체 query 기준입니다. 진할수록 오답률이 높습니다. '+($('tol').checked?'두 경계가 모두 GT에서 1초 이내인 유효 예측도 성공으로 셉니다.':'기준은 IoU < 0.5입니다.')+' 위 그래프와 표에서 confidence는 정수부 숫자의 1 − H₃₀ / ln(30) 중 최솟값입니다.';
  }
  function draw(){
    const r=stats[$('model').value], kind=$('kind').value, rows=r[kind], errors=$('errors').checked;
    const n=rows.reduce((v,d)=>v+d.n,0), group=names.slice(0,errors?3:5);
    $('status').textContent=modelName(r.model)+' · 분석 '+count(n)+' query · '+(r.invalid?'IoU 0에 무효 예측 포함 · ':'')+'Q1 하위 20% → Q5 상위 20%'+(kind==='adjusted'?' · 오답률 아래는 95% 신뢰구간':'');
    $('title').textContent=errors?'오답 중 각 IoU 구간의 비율 (%)':'각 분위 전체에서 차지하는 비율 (%)';
    $('legend').innerHTML=group.map((label,j)=>'<span><i class="co-clr'+j+'"></i>'+label+'</span>').join('');
    const target=$('bands');target.replaceChildren();
    function inspect(i){
      selected=i;
      const row=rows[i];
      const shares=group.map((name,j)=>name+' '+fmt(row.overlap[j]/(errors?row.error:1)));
      $('readout').textContent='Q'+(i+1)+' · '+shares.join('   /   ')+'   ·   분위 경계 MAE '+row.mae.toFixed(2)+'초';
      Array.from(target.children).forEach((b,k)=>b.setAttribute('aria-pressed',String(k===i)));
    }
    rows.forEach((row,i)=>{
      const b=document.createElement('button');b.type='button';b.className='co-line co-row';
      const values=group.map((_,j)=>row.overlap[j]/(errors?row.error:1));
      const segments=values.map((x,j)=>'<span class="co-seg co-clr'+j+'" style="width:'+(100*x)+'%" title="'+group[j]+' · '+fmt(x)+'"><span>'+(x*100).toFixed(1)+'</span></span>').join('');
      b.innerHTML='<span><b>Q'+(i+1)+(i===0?' 낮음':i===4?' 높음':'')+'</b><small>n = '+count(row.n)+'</small></span><span class="co-stack">'+segments+'</span><span><b>'+fmt(row.error)+'</b>'+(row.ci?'<small>'+row.ci.map(fmt).join('–')+'</small>':'')+'</span>';
      b.setAttribute('aria-label','Q'+(i+1)+' · '+group.map((v,j)=>v+' '+fmt(values[j])).join(', ')+', 전체 오답률 '+fmt(row.error));
      b.onclick=()=>inspect(i);b.onfocus=()=>inspect(i);target.append(b);
    });
    inspect(selected);matrix(r);$('loaded').hidden=false;
  }
  window.ConfidenceChart={write};
  restore();panel.ontoggle=remember;
  window.addEventListener('hashchange',restore);
  for(const id of ['model','kind','errors','tol'])$(id).onchange=()=>{if(stats)draw();remember();};
  fetch(cfg.confidence_summary).then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json();}).then(data=>{stats=data;draw();}).catch(err=>{$('status').textContent='그래프를 불러오지 못했습니다. '+err.message;});
})();
