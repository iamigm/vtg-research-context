"""Static, print-ready figures for the Charades-TimeLens observation pilot."""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import matplotlib as mpl
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib import patheffects

FONT = Path(__file__).resolve().parents[2]/"artifacts/common/ui/fonts/NotoSansKR.ttf"
INK, MUTED, RULE = "#152F44", "#506579", "#DCE5EA"
BLUE, TEAL, RUST = "#1558A0","#11776F","#AF423C"
GRAY = "#F1F4F7"
LABELS = ("0","(0, 0.3)","[0.3, 0.5)","[0.5, 0.7)","[0.7, 1]")


def txt(fig,x,y,s,size=10,color=INK,align="left",bold=False):
    face = FontProperties(fname=str(FONT),size=size)
    stroke = patheffects.withStroke(linewidth=size*(.047 if bold else .021),foreground=color)
    fig.text(x,y,s,fontproperties=face,ha=align,va="center",color=color,path_effects=[stroke])


def canvas(height,title,sub,data,tag):
    fig = Figure(figsize=(11.8,height),facecolor="white")
    FigureCanvasAgg(fig)
    txt(fig,.036,.93,title,17.5,bold=True)
    txt(fig,.964,.93,f"Charades-TimeLens   /   {tag}   /   n = {data['paired']}",10,MUTED,"right")
    txt(fig,.036,.862,sub,10.2,MUTED)
    fig.add_artist(Line2D((.036,.964),(.81,.81),lw=.8,color=RULE,transform=fig.transFigure))
    return fig


def style(ax,n,lim,zero=True):
    ax.set(xlim=lim,ylim=(n-.5,-.5),yticks=[])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="x",labelsize=9,length=0,pad=7,colors=MUTED)
    ax.xaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=5,min_n_ticks=3))
    ax.set_axisbelow(True)
    ax.grid(axis="x",color=RULE,linewidth=.7)
    for y in range(1,n):
        ax.axhline(y-.5,lw=.55,color=RULE,zorder=0)
    if zero:
        ax.axvline(0,color="#6C808C",lw=1.05,zorder=1)


def interval(ax,row,key,y,color,marker="o",hollow=False):
    val,lo,hi = (100*row[key+s] for s in ("","_lo","_hi"))
    if not math.isfinite(val):
        return
    if math.isfinite(lo) and math.isfinite(hi):
        ax.plot([lo,hi],[y,y],color=color,lw=1.75,zorder=2,solid_capstyle="round")
        ax.plot([lo,hi],[y,y],"|",markersize=6,color=color,lw=1.1,zorder=2)
    ax.plot(val,y,marker,markerfacecolor="white" if hollow else color,
            markeredgecolor=color,markeredgewidth=1.6,markersize=6.3,zorder=3)


def xlim(rows,key):
    values = [100*r[key+s] for r in rows for s in ("","_lo","_hi") if math.isfinite(r[key+s])]
    a,b = min([0.,*values]),max([0.,*values])
    margin = max(1.,(b-a)*.12)
    return (a-margin,b+margin)


def val(v,sign=True):
    if not math.isfinite(v):
        return "NA"
    return f"{100*v:+.2f}" if sign else f"{100*v:.2f}"


def observed(data,tag):
    fig = canvas(6.1,"초기 confidence에 따른 추가 관찰 효과",
                 "같은 영상에서 초기 B와 균등 추가 U를 비교했다. 가로선은 영상 단위 paired bootstrap 95% 구간이다.",data,tag)
    groups = data["quintiles"]
    a,bottom,h = .135,.182,.515
    left = fig.add_axes([a,bottom,.342,h])
    right = fig.add_axes([.553,bottom,.32,h])
    txt(fig,.036,.756,"A   평균 tIoU × 100",12,bold=True)
    txt(fig,.553,.756,"B   ΔU = U − B  ·  mIoU 점수",12,bold=True)
    for xx,col,marker,text,fill in ((.269,BLUE,"o","초기 B","white"),(.373,TEAL,"s","균등 추가 U",TEAL)):
        fig.add_artist(Line2D([xx],[.756],color=col,marker=marker,mec=col,mfc=fill,mew=1.5,ms=6,transform=fig.transFigure))
        txt(fig,xx+.013,.756,text,9.5,MUTED)
    style(left,5,(-1.5,101.5),False)
    left.set_xticks(range(0,101,20))
    style(right,5,xlim(groups,"du"))
    for i,row in enumerate(groups):
        yc = bottom+h*(4.5-i)/5
        txt(fig,.036,yc+.015,f"Q{i+1}",11,bold=True)
        txt(fig,.036,yc-.019,f"n = {row['n_paired']}",9.4,MUTED)
        interval(left,row,"I0",i-.135,BLUE,hollow=True)
        interval(left,row,"IU",i+.135,TEAL,"s")
        v = row["du"]
        col = TEAL if v>=0 else RUST
        interval(right,row,"du",i,col)
        txt(fig,.965,yc,val(v),10.7,col if math.isfinite(v) else MUTED,"right",True)
    txt(fig,.036,.056,"Q1은 낮은 confidence, Q5는 높은 confidence를 뜻한다. ΔU가 양수이면 U에서 평균 tIoU가 높다.",9.6,MUTED)
    return fig


def heatmap(data,tag):
    fig = canvas(7.2,"초기 tIoU가 비슷한 영상끼리 비교",
                 "각 칸의 큰 숫자는 평균 ΔU × 100이다. 작은 숫자는 초기 평균 tIoU와 영상 수다. * 표시는 n < 10이다.",data,tag)
    rows = data["cells"]
    z = np.array([100*r["du"] for r in rows]).reshape(5,5).T
    vmax = max(1.,max((abs(x) for x in z.flat if np.isfinite(x)),default=0.))
    cmap = LinearSegmentedColormap.from_list("signed",[RUST,"#ECA48D","#FAF8F4","#9CD2C6",TEAL])
    cmap.set_bad("#E8EDF0")
    ax = fig.add_axes([.15,.132,.725,.56])
    im = ax.imshow(z,cmap=cmap,norm=TwoSlopeNorm(vcenter=0,vmin=-vmax,vmax=vmax),
                   aspect="auto",interpolation="nearest")
    ax.set_xticks(range(5),["Q1","Q2","Q3","Q4","Q5"])
    ax.set_yticks(range(5),LABELS)
    ax.tick_params(axis="both",length=0,labelsize=11,pad=10,colors=INK)
    ax.tick_params(top=True,labeltop=True,bottom=False,labelbottom=False)
    ax.spines[:].set_visible(False)
    for pos in np.arange(.5,4.,1.):
        ax.axhline(pos,color="white",lw=2)
        ax.axvline(pos,color="white",lw=2)
    txt(fig,.036,.733,"초기 tIoU",10.5,bold=True)
    for row in rows:
        i,j = row["stratum"],row["q"]-1
        if not row["n"]:
            ax.text(j,i,"NA",ha="center",va="center",color=MUTED,fontsize=11)
            continue
        color = "white" if abs(z[i,j])/vmax>.79 else INK
        ax.text(j,i-.13,val(row["du"]),ha="center",va="center",color=color,fontsize=12.6,weight="bold")
        ax.text(j,i+.20,f"B {row['I0']:.3f}   n={row['n']}"+("*" if row["sparse"] else ""),
                ha="center",va="center",color=color,fontsize=9.1)
    scale = fig.colorbar(im,cax=fig.add_axes([.9,.132,.016,.56]))
    scale.outline.set_visible(False)
    scale.ax.tick_params(length=0,labelsize=9,colors=MUTED)
    scale.set_ticks([-vmax,-vmax/2,0,vmax/2,vmax],labels=[f"{v:.1f}" for v in (-vmax,-vmax/2,0,vmax/2,vmax)])
    txt(fig,.036,.055,"모든 층에 같은 confidence 분위 경계를 적용했다. 회색은 관찰값이 없는 조합이다.",9.6,MUTED)
    return fig


def coefficients(data,tag):
    fig = canvas(5.35,"초기 tIoU와 영상 길이 통제 전후",
                 "점은 confidence 순위가 25백분위에서 75백분위로 높아질 때의 평균 ΔU 차이다. 가로선은 재적합한 95% 구간이다.",data,tag)
    rows = data["models"][:3]
    txt(fig,.036,.732,"회귀모형",10.5,bold=True)
    txt(fig,.293,.732,"75백분위 − 25백분위  ·  mIoU 점수",10.5,bold=True)
    txt(fig,.965,.732,"계수   [95% 구간]",10.5,INK,"right",True)
    bottom,h = .235,.433
    ax = fig.add_axes([.292,bottom,.383,h])
    style(ax,3,xlim(rows,"beta"))
    for i,r in enumerate(rows):
        yc = bottom+h*(2.5-i)/3
        col = BLUE if i<2 else TEAL
        txt(fig,.036,yc,r["model"],11.2,col,bold=True)
        txt(fig,.086,yc,("통제 전","초기 tIoU 통제","초기 tIoU와 log(D) 통제")[i],10.6,INK,bold=(i==2))
        interval(ax,r,"beta",i,col,"s" if i==2 else "o",hollow=(i!=2))
        right = "NA" if not math.isfinite(r["beta"]) else f"{val(r['beta'])}   [{val(r['beta_lo'])}, {val(r['beta_hi'])}]"
        txt(fig,.965,yc,right,10.1,INK,"right",i==2)
    txt(fig,.036,.069,"음수이면 낮은 confidence 쪽에서 추가 관찰의 이득이 더 크다. 주 분석은 M2다. 이 비교는 관찰적 연관성을 측정한다.",9.6,MUTED)
    return fig


def render(folder:Path,results:dict):
    folder.mkdir(exist_ok=True,parents=True)
    check_font = FONT.is_file()
    if not check_font:
        raise FileNotFoundError(FONT)
    files = {}
    with mpl.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"savefig.facecolor":"white"}):
        for key,title in (("confidence","Top-30"),("c_int","C_int")):
            for name,fn in (("quintiles",observed),("heatmap",heatmap),("coefficients",coefficients)):
                fig = fn(results["by"][key],title)
                paths = {}
                for ext in ("png","pdf"):
                    path = folder/f"{key}_{name}.{ext}"
                    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
                    fig.savefig(tmp,format=ext,dpi=190,metadata={"CreationDate":None} if ext=="pdf" else None)
                    tmp.replace(path)
                    paths[ext] = path
                fig.clear()
                files[f"{key}_{name}"] = paths
    return files
