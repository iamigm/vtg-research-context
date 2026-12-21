import json,re
from pathlib import Path
p=Path('research_2026_update/other_conferences.json');d=json.loads(p.read_text())
md={
'37516':(['YuEun Lee','Jung Uk Kim'],'40i8'),
'37414':(['Haojian Huang','Kaijing Ma','Jin Chen','Haodong Chen','Zhou Wu','Xianghao Zang','Han Fang','Chao Ban','Hao Sun','Mulin Chen','Zhongjiang He'],'40i7'),
'37444':(['Mingyu Jeon','Sunjae Yoon','Jonghee Kim','Junyeong Kim'],'40i7'),
'37609':(['Zongyao Li','Yongkang Wong','Satoshi Yamazaki','Jianquan Liu','Mohan Kankanhalli'],'40i8'),
'37956':(['Jiankang Wang','Zhihan Zhang','Zhihang Liu','Yang Li','Jiannan Ge','Hongtao Xie','Yongdong Zhang'],'40i12'),
'42412':([],'40i6'),
'37551':(['Jinxuan Li','Yi Zhang','Jian-Fang Hu','Chaolei Tan','Tianming Liang','Beihao Xia'],'40i8'),
'38209':(['Yating Yu','Congqi Cao','Zhaoying Wang','Weihua Meng','Jie Li','Yuxin Li','Zihao Wei','Zhongpei Shen','Jiajun Zhang'],'40i14'),
'37450':(['Mingda Jia','Weiliang Meng','Zenghuang Fu','Yiheng Li','Qi Zeng','Yifan Zhang','Ju Xin','Rongtao Xu','Jiguang Zhang','Xiaopeng Zhang'],'40i7'),
'37251':(['Yifei Cao','Yu Liu','Guolong Wang','Zhu Liu','Kai Wang','Xianjie Zhang','Jizhe Yu','Xun Tu'],'40i4'),
'37305':(['Yilong Chen','Xiang Bai','Zhibin Wang','Chengyu Bai','Yuhan Dai','Ming Lu'],'40i4'),
}
for x in d:
 if x['venue']=='AAAI':
  k=x['official_url'].rsplit('/',1)[-1];a,v=md[k];x['authors']=a;x['doi']=f'10.1609/aaai.v{v}.{k}';x['publication_date']='2026-03-14';x.pop('metadata_fetch_error',None);x['metadata_verified']=True;x['verification']='AAAI 공식 Vol.40의 개별 제목·초록·연도·DOI 확인. 일반 HTTP 일괄 수집은 차단되어 web 도구로 확인.'
 if x['venue']=='WACV':x['verification']=x['verification'].replace('1,126편','831편')
 ab=x.get('abstract_en','')
 if not x['code_url']:
  for url in re.findall(r'https?://[^\s<>}]+',ab):
   if 'github.com' in url:x['code_url']=url.rstrip('.。');break
 if x['title'].startswith('TimeRefine:'):x['datasets']='ActivityNet-Captions; Charades-STA';x['summary_ko']='먼저 대략적 구간을 생성한 뒤 offset 예측을 반복하며 경계를 정련하고, 거리 기반 보조 head로 시간 인식을 학습.'
 if x['title'].startswith('TA-Prompting:'):x['task']='dense captioning·MR 평가';x['summary_ko']='학습된 temporal anchor로 이벤트를 localization하고, event-coherent sampling으로 caption을 선택. MR·temporalQA도 평가.'
 if x['title'].startswith('Saliency-Guided DETR'):x['datasets']='InterVid-MR; QVHighlights; Charades-STA; TACoS'
 if x['title'].startswith('Dynamic Masked'):x['task']='VTG·HD·MoE·RL'
 if x['title'].startswith('ID-VTG:'):x['datasets']='IDVTG-Gym; IDVTG-InternVid'
 if x['title'].startswith('ACE-ing'):x['datasets']='ACE';x['task']='VCMR·자동 데이터·SegRe'
 if x['title'].startswith('HuRe-NLQ:'):x['datasets']='Ego4D-NLQ; Ego-Exo4D';x['summary_ko']='시선·손-물체 상호작용으로 사람의 의도와 행동을 표현하고 sub-second 구간에 soft-positive anchor를 부여.'
 if x['title'].startswith('Open-Ended Video Game'):x['datasets']='VideoGlitchBench'
 if x['title'].startswith('LFS:'):x['datasets']='ICH-CC; VDC; Dream-1K';x['paper_url']='https://ijcai.org/proceedings/2026/0107.pdf'
 x['title_has_requested_keywords']=bool(re.search(r'(?i)(video temporal grounding|moment retrieval|highlight detection)',x['title']))
# SPOD transfer value is temporal evidence manipulation, not generic videoQA.
mm=json.load(open('research_2026_update/other_sources/acmmm_program.json'));v={}
def walk(x):
 if isinstance(x,dict):
  if x.get('paper_id'):v[x['paper_id']]=x
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
walk(mm);x=v['mfp3294']
d.append(dict(title=x['title'],venue='ACM MM',year=2026,status='공식 프로그램 채택 확인',relation='adjacent',task='시간 근거·hallucination',summary_ko='SPOD: hidden state의 프레임 간 차이에서 시간 subspace를 분리해 한 번의 추론으로 동적 근거를 보강.',why_ko='정적 외형과 언어 prior에 가려지는 시간 근거를 복구하는 추론 설계.',official_url='https://2026.acmmm.org/site/technical-programme.html',paper_url='https://2026.acmmm.org/site/technical-programme.html',code_url='https://github.com/VioAgnes/SPOD',verification='공식 program-data.json paper_id mfp3294, Main Track, Poster-Wm-J9 확인; 저자 Quan Fang 공식 페이지도 ACM MM2026 채택 명시.',source_urls=['https://2026.acmmm.org/site/technical-programme.html','https://2026.acmmm.org/site/program-data.json','https://quanfang.github.io/'],authors=x['authors'],doi='',datasets='VidHalluc; EventHallusion; VideoMMMU',track='Main Track',title_has_requested_keywords=False,abstract_en=x['abstract']))
p.write_text(json.dumps(d,ensure_ascii=False,indent=2));print('saved',len(d))
