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


def render(folder:Path,results:dict,scope:str):
    folder.mkdir(exist_ok=True,parents=True)
    check_font = FONT.is_file()
    if not check_font:
        raise FileNotFoundError(FONT)
    files = {}
    with mpl.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"savefig.facecolor":"white"}):
        for key,title in (("confidence","Top-30"),("c_int","C_int")):
            for name,fn in (("quintiles",observed),("heatmap",heatmap),("coefficients",coefficients)):
                fig = fn(results["by"][key],scope.title()+"   /   "+title)
                files[f"{key}_{name}"] = export(folder,f"{key}_{name}",fig)
    return files

def explain_axes(fig,key):
    """Keep the axes and legend inside both standalone vector and raster exports."""
    kind=key.removeprefix("confidence_").removeprefix("c_int_")
    descriptions={
        "quintiles":("왼쪽 X  mIoU (점)     오른쪽 X  균등 추가 관찰의 mIoU 변화 (점)     공통 Y  초기 confidence 분위 (Q1 낮음 → Q5 높음)",
            "빈 원은 초기 관찰, 사각형은 균등 추가 관찰이다. 오른쪽은 청록이 개선, 적갈색이 하락이다. 가로선은 95% 구간, 세로선은 차이 0이다."),
        "heatmap":("X  초기 confidence 분위 (Q1 낮음 → Q5 높음)     Y  초기 tIoU 구간 (0–1)     색 척도  균등 추가 관찰의 mIoU 변화 (점)",
            "청록은 개선, 적갈색은 하락, 흰색은 변화 0, 회색은 표본 없음이다. 별표는 영상이 10개 미만인 칸이다."),
        "coefficients":("X  confidence 75백분위와 25백분위 간 추가 관찰 효과 차이 (mIoU 점)     Y  회귀모형별 통제 조건",
            "원은 미통제 또는 초기 tIoU 통제, 사각형은 영상 길이까지 통제한 추정치다. 가로선은 95% 구간, 세로선은 차이 0이다."),
        "learning_curve":("공통 X  학습 epoch (1–5)     왼쪽 Y  Val mIoU (점)     오른쪽 Y  Train 평균 교차 엔트로피 (nat/token)",
            "파란색은 GT-SFT의 Val 성능, 청록색은 Train 손실이다. 점은 epoch별 값이고 선은 변화 추이를 연결한다."),
        "paired_effects":("X  앞 조건에서 뒤 조건을 뺀 mIoU 차이 (점)     Y  같은 영상에서 비교한 두 조건",
            "청록 사각형은 균등 추가 관찰과 초기 관찰의 차이, 파란 원은 나머지 비교다. 가로선은 95% 구간, 세로선은 차이 0이다."),
        "gt_distribution":("왼쪽 X  영상 내 위치 (%)     Y  GT 중심점 순서     오른쪽 X  비중 (%)     Y  영상 사분구간 (L1–L4)",
            "선은 GT 구간, 점은 중심점, 점선과 배경은 사분구간 경계다. 파란 막대는 중심점 비중, 청록 막대는 길이 비중이다."),
        "gt_focus_effects":("X  추가 관찰 위치     Y  GT 중심점의 사분구간     왼쪽은 mIoU (점), 오른쪽은 균등 추가 관찰 대비 차이 (점)",
            "진한 파랑일수록 점수가 높다. 청록은 개선, 적갈색은 하락이며 진할수록 차이가 크다. 테두리는 GT와 관찰 위치가 일치하는 칸이다."),
        "paired":("X  앞 방법에서 뒤 방법을 뺀 mIoU 차이 (점)     Y  같은 Test 영상에서 비교한 방법 조합",
            "청록 사각형은 두 RL의 차이, 파랑과 갈색 원은 각각 Entropy RL과 tIoU RL의 기준 대비 차이다. 가로선은 95% 구간, 세로선은 차이 0이다."),
        "training":("공통 X  학습 epoch (1–5)     왼쪽 Y  Val mIoU (점)     오른쪽 Y  Train에서 보상이 모두 같은 그룹 비율 (%)",
            "파란 실선과 원은 Entropy RL, 갈색 점선과 사각형은 tIoU RL이다. 각 점은 한 epoch의 집계값이다."),
        "entropy":("X  초기 답에서 최종 답을 뺀 token entropy (nat)     Y  추가 관찰 후 tIoU 변화 (점, 100 × 차이)",
            "한 점은 한 영상이다. 적갈색은 entropy와 정확도가 함께 낮아진 경우, 파랑은 나머지다. 두 기준선은 각 축의 변화 0이다."),
    }
    axes,legend=descriptions[kind]
    w,h=fig.get_size_inches()
    fig.add_artist(Line2D((.036,.964),(-.028/h,-.028/h),lw=.7,color=RULE,transform=fig.transFigure,clip_on=False))
    for y,label,body in [(-.20,'축',axes),(-.46,'범례',legend)]:
        txt(fig,.036,y/h,label,9.5,BLUE,bold=True)
        txt(fig,.094,y/h,body,9.3,INK)
    fig.canvas.draw()
    for item in fig.texts[-4:]:
        bb=item.get_window_extent(fig.canvas.get_renderer())
        assert bb.x0>=0 and bb.x1<=w*fig.dpi and bb.y0>=-.66*fig.dpi,(kind,item.get_text())
    return mpl.transforms.Bbox.from_bounds(0,-.66,w,h+.66)

def export(folder,key,fig):
    bounds=explain_axes(fig,key)
    from presentation.wording import chart
    for artist in fig.findobj(mpl.text.Text):
        artist.set_text(chart(artist.get_text()))
    folder.mkdir(exist_ok=True,parents=True)
    paths = {}
    with mpl.rc_context({"pdf.fonttype":42,"savefig.facecolor":"white"}):
        for ext in ("png","pdf"):
            dst = folder/f"{key}.{ext}"
            tmp = dst.with_name(f".{dst.name}.{os.getpid()}.tmp")
            fig.savefig(tmp,format=ext,dpi=190,bbox_inches=bounds,metadata={"CreationDate":None} if ext=="pdf" else None)
            tmp.replace(dst)
            paths[ext] = dst
    fig.clear()
    return paths


def learning_curve(folder,rows,train,n):
    fig = canvas(6.25,"학습 단계별 Val 성능과 Train 손실",
        "GT-SFT는 초기 입력 B에서 평가했다. V와 E는 동일한 5 epoch 선택기를 고정했다. 모든 조건에서 5 epoch를 사용한다.",
        {"paired":n},"Val")
    for col,(title,cols) in enumerate((("A   Val mIoU × 100",("sft_B","S","V","E")),
                                      ("B   GT-SFT 평균 CE",("loss",)))):
        x = .092+col*.478
        txt(fig,x-.05,.745,title,11.5,bold=True)
        ax = fig.add_axes([x,.22,.36,.44])
        ax.spines[:].set_visible(False)
        ax.grid(axis="y",color=RULE,lw=.7)
        ax.set_axisbelow(True)
        ax.tick_params(axis="both",labelsize=9.5,length=0,pad=6,colors=MUTED)
        ax.set(xlim=(.75,5.25),xticks=range(1,6))
        ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=5,min_n_ticks=3))
        ax.set_xlabel("Epoch",size=9,color=MUTED)
        for j,m in enumerate(cols):
            values = [r["mean_loss"] for r in train] if col else [
                100*r["miou"] for r in sorted(rows,key=lambda r:r["epoch"]) if r["module"]==m]
            label = {"sft_B":"GT-SFT(B)","S":"S","V":"S+V","E":"S+E","loss":"Train"}[m]
            color = (BLUE,RUST,"#7054A4",TEAL)[j]
            ax.plot(range(1,6),values,color=color,lw=1.9,marker="os^D"[j],ms=5.5,linestyle=("-","--","-.",":")[j],
                    label=label,mfc=color if j%2 else "white",mew=1.4)
        ax.legend(frameon=False,ncol=len(cols),loc="upper center",bbox_to_anchor=(.5,-.23),fontsize=9.1,
                  handlelength=1.5,columnspacing=1.1)
    return export(folder,"learning_curve",fig)


def paired_plot(folder,scope,effects,n):
    names = ("U_B","U_P","P_B","sft_B_B","sft_U_sft_B","interaction","S_U","V_S","E_V","E_E_shuffle","S_Pa")
    show = [r for key in names for r in effects if r["name"]==key]
    fig = canvas(7.6,"관찰과 학습 조건별 평균 점수 차이",
        "각 점은 같은 영상에서 구한 mIoU 점수 차이다. 가로선은 영상 단위 paired bootstrap 95% 구간이다.",
        {"paired":n},scope.title())
    bottom,h = .153,.608
    ax = fig.add_axes([.322,bottom,.353,h])
    style(ax,len(show),xlim(show,"delta"))
    for i,r in enumerate(show):
        y = bottom+h*(len(show)-i-.5)/len(show)
        focus = r["name"] in ("E_V","U_B","S_U")
        col = TEAL if focus else BLUE
        title = "상호작용" if r["name"]=="interaction" else r["label"].replace("Pₐ","Pa")
        txt(fig,.04,y,title,10.6,col,bold=focus)
        interval(ax,r,"delta",i,col,"s" if focus else "o",hollow=not focus)
        text = f"{val(r['delta'])}   [{val(r['delta_lo'])}, {val(r['delta_hi'])}]" if math.isfinite(r["delta"]) else "NA"
        txt(fig,.963,y,text,10.25,INK,"right",focus)
    txt(fig,.035,.047,"상호작용은 GT-SFT 적용 후 U − B에서 원본 U − B를 뺀 값이다. 각 비교의 공통 표본 수는 보고서 표에 표시했다.",9.4,MUTED)
    return export(folder,"paired_effects",fig)
