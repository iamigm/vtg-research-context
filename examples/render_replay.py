#!/usr/bin/env python3
"""Render two silent VTG data replays. Inputs are a JSON matrix and HTML case metadata only.
Requirements: Python 3.10+, Pillow, numpy, imageio-ffmpeg (or ffmpeg in PATH).
Usage: python3 render_replay.py --data attention.js --html index.html --output replay
"""
import argparse
import bisect
import json
from functools import lru_cache
import os
from pathlib import Path
import re
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 960, 720, 15
INK='#152f44'
MUTED='#506979'
GREY='#e5edf2'
PAPER='#ffffff'
BG='#f3f7fa'
TEAL='#008175'
VIOLET='#7049bc'
ORANGE='#dc4a11'
COLORS=(INK,VIOLET,TEAL)
LABELS=('정답','영상 먼저','질문 먼저')
X0, X1 = 224, 915

@lru_cache(None)
def font(size, face):
    # Set REPLAY_FONT and REPLAY_BOLD to Korean TTF/OTF fonts on non-macOS systems.
    file,index = {
        'normal':('AppleSDGothicNeo.ttc',2),
        'bold':('AppleSDGothicNeo.ttc',6),
        'mono':('Menlo.ttc',0),
        'strong':('Menlo.ttc',1),
        'title':('HelveticaNeue.ttc',1),
    }[face]
    override=os.getenv('REPLAY_BOLD' if face in ('bold','strong','title') else 'REPLAY_FONT')
    if override: return ImageFont.truetype(override,size)
    return ImageFont.truetype('/System/Library/Fonts/'+file,size,index=index)

def txt(draw,xy,value,size=20,color=INK,face='normal',align='l'):
    f=font(size,face)
    box=draw.textbbox((0,0),value,font=f)
    x,y=xy
    d={'l':0,'c':0.5,'r':1}[align]
    draw.text((round(x-(box[2]-box[0])*d-box[0]),round(y-(box[1]+box[3])/2)),value,font=f,fill=color)

def dot(draw,x,y,r,color):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=color)

def make_case(case,measure):
    key=case['sample_key']
    ident=key.rsplit('_',1)[1]
    duration=float(case['duration'])
    spans=case['spans']
    stamps=np.array(measure['timestamps'])
    edges=[0.,*((stamps[:-1]+stamps[1:])/2),duration]
    layers=int(measure['first_layer'])
    att=np.array([measure[tag] for tag in ('video_query','query_video')])
    if (att.shape!=(2,14,len(stamps)) or layers!=8 or len(spans)!=3
        or not np.allclose(att.sum(axis=2),1,atol=1e-7,rtol=0)
        or not np.all(np.diff(stamps)>0) or not np.all(att>=0)
        or not 0<=stamps[0]<stamps[-1]<=duration or not all(0<=a<b<=duration for a,b in spans)):
        raise ValueError('Unexpected case or matrix: '+key)
    means=att.mean(axis=1)
    if means.max()>.18: raise ValueError('Check time chart scale')
    def xpos(sec): return round(X0+(X1-X0)*sec/duration)
    xx=[xpos(s) for s in edges]
    def ypos(v):return 380-round(150*v/.18)

    # The top view shares one true-time horizontal axis with the three intervals.
    base=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(base)
    d.rectangle((0,0,W,98),fill=INK)
    txt(d,(32,28),'CHARADES  /  '+ident,19,'#9de2da','strong')
    txt(d,(32,65),case['query'],30,PAPER,'title')
    txt(d,(922,64),f'/ {duration:.2f} s',20,'#bbccd7','mono','r')
    for s in range(0,int(duration)+1,5):
        x=xpos(s)
        d.line((x,110,x,380),fill=GREY,width=2)
        txt(d,(x,401),f'{s}s',17,MUTED,'mono','c')
    for j,(start,end) in enumerate(spans):
        y=125+36*j
        d.rounded_rectangle((X0,y-10,X1,y+10),radius=4,fill=GREY)
        d.rounded_rectangle((xpos(start),y-10,xpos(end),y+10),radius=4,fill=COLORS[j])
        txt(d,(53,y),LABELS[j],21,COLORS[j],'bold')
        txt(d,(201,y),f'{start}–{end}초',19,MUTED,'normal','r')
    txt(d,(32,249),'시간별 평균',23,INK,'bold')
    txt(d,(32,275),'Attention',20,MUTED,'title')
    for v in (0,.06,.12,.18):
        y=ypos(v)
        d.line((X0,y,X1,y),fill=GREY,width=2)
        txt(d,(208,y),f'{100*v:.0f}%',15,MUTED,'mono','r')
    # Piecewise constant, exactly matching midpoint selection in the HTML viewer.
    for i,row in enumerate(means):
        pts=[]
        for k,v in enumerate(row):
            pts.extend([(xx[k],ypos(v)),(xx[k+1],ypos(v))])
        d.line(pts,fill=COLORS[i+1],width=4,joint='curve')
    d.rectangle((0,423,W,H),fill=BG)
    txt(d,(32,454),'레이어별 Attention',26,INK,'bold')
    for i,x in enumerate((308,439)):
        d.rounded_rectangle((x,446,x+15,461),radius=3,fill=COLORS[i+1])
        txt(d,(x+24,454),LABELS[i+1],20,COLORS[i+1],'bold')
    txt(d,(32,694),'위 그래프는 레이어별로 합이 100%가 되도록 정규화한 뒤 14개 레이어를 평균한 값입니다.',19,MUTED)
    @lru_cache(3)
    def still(k,active):
        img=base.copy()
        d=ImageDraw.Draw(img)
        for j,on in enumerate(active):
            y=125+36*j
            if on:
                d.rounded_rectangle((17,y-15,211,y+15),radius=7,fill=COLORS[j])
                txt(d,(53,y),LABELS[j],21,PAPER,'bold')
                a,b=spans[j]
                txt(d,(201,y),f'{a}–{b}초',19,PAPER,'normal','r')
                d.line((25,y,30,y+5,40,y-6),fill=PAPER,width=3)
            else:
                d.ellipse((26,y-6,38,y+6),outline=COLORS[j],width=2)
        for i,v in enumerate(means[:,k]):
            col=COLORS[i+1]
            y=316+37*i
            d.rounded_rectangle((33,y-8,48,y+7),radius=3,fill=col)
            txt(d,(59,y),f'{v*100:.2f}%',23,col,'strong')
            x=xpos(stamps[k])
            dot(d,x,ypos(v),7,PAPER)
            dot(d,x,ypos(v),5,col)
        txt(d,(922,454),f'표본 {k+1:02d}/{len(stamps)}   ·   {stamps[k]:.2f}초',21,MUTED,'bold','r')

        # Shared vertical scale for both orders, expanded at the first and last bins as indicated by tick labels.
        cap=.40 if k==0 else .15 if k==len(stamps)-1 else .10
        if np.max(att[:,:,k])>cap:raise ValueError('Check layer chart scale')
        bottom=632
        top=491
        for frac in (0,1/3,2/3,1) if cap==.15 else (0,.25,.50,.75,1) if cap==.40 else (0,.20,.40,.60,.80,1):
            y=bottom-round((bottom-top)*frac)
            d.line((90,y,925,y),fill='#d5e1e8',width=2)
            txt(d,(77,y),f'{100*cap*frac:.0f}%',17,MUTED,'mono','r')
        for j in range(att.shape[1]):
            x=round(90+835*(j+.5)/att.shape[1])
            txt(d,(x,652),f'L{layers+j}',17,INK,'strong','c')
            for i,v in enumerate(att[:,j,k]):
                h=round((bottom-top)*v/cap)
                start=x-20+22*i
                d.rounded_rectangle((start,bottom-h,start+17,bottom),radius=3,fill=COLORS[i+1])
        return img

    def frame(t):
        k=bisect.bisect_right(edges,t)-1
        img=still(k,tuple(a<=t<b for a,b in spans)).copy()
        d=ImageDraw.Draw(img)
        txt(d,(922,28),f'{t:05.2f} s',28,'#fff2d2','strong','r')
        x=xpos(t)
        d.line((x,110,x,380),fill=PAPER,width=5)
        d.line((x,110,x,380),fill=ORANGE,width=3)
        d.polygon([(x-7,103),(x+7,103),(x,113)],fill=ORANGE)
        return img
    return frame

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=Path('attention.js'))
    p.add_argument('--html',type=Path,default=Path('index.html'))
    p.add_argument('--output',type=Path,default=Path('replay'))
    p.add_argument('--preview',action='store_true')
    p.add_argument('--crf',type=int,default=17)
    args=p.parse_args()
    html=args.html.read_text(encoding='utf-8')
    match=re.search(r'const\s+cases\s*=\s*',html)
    cases=json.JSONDecoder().raw_decode(html,match.end())[0]
    raw=args.data.read_text(encoding='utf-8')
    data=json.JSONDecoder().raw_decode(raw,raw.index('{'))[0]
    args.output.mkdir(exist_ok=True,parents=True)
    for ident in ('01899','02956'):
        key='charades-timelens_'+ident
        case,=[c for c in cases if c['sample_key']==key]
        frame=make_case(case,data[key])
        if args.preview:
            for i,t in enumerate((0.,6.23,9.75,case['duration']-.23)):
                frame(t).save(args.output/f'{ident}-{i}.png')
            continue
        ffmpeg=shutil.which('ffmpeg')
        if not ffmpeg:
            import imageio_ffmpeg
            ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
        path=args.output/(ident+'.mp4')
        cmd=[ffmpeg,'-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-map_metadata','-1',
             '-c:v','libx264','-preset','medium','-g',str(FPS*3),'-crf',str(args.crf),
             '-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
        n=round(case['duration']*FPS)
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for f in range(n):
                proc.stdin.write(frame(f/FPS).tobytes())
            proc.stdin.close()
            if proc.wait()!=0: raise RuntimeError('H.264 encoding failed')
        print(path,n,path.stat().st_size,flush=True)
if __name__=='__main__':main()
