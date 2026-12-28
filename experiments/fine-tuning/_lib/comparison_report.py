"""A short guide to the shared, split-checked method comparison."""
from html import escape
from provenance import write


def _rows(d):
    pairs = {p['right']: p for p in d['pairs'] if p['left'] == 'B'}
    for m in d['methods']:
        p = pairs.get(m['id'])
        values = p['values'][1] if p else next(iter(pairs.values()))['values'][0]
        yield m, values, p


def render_report(registry, location, web, href):
    d = registry["test"]
    primary = [(m, v) for m, v, _ in _rows(d) if m["primary"]]
    height = 113 + len(primary)*36
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" role="img">',
           '<title>Charades-TimeLens Test의 방법별 mIoU</title>',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g fill="#263746" font-family="sans-serif" font-size="14">',
           '<text x="16" y="24" font-weight="bold">평가 방법</text>',
           '<rect x="327" y="12" width="14" height="14" fill="#276e8f"/>',
           f'<text x="349" y="24">파란 막대와 숫자는 Test {d["queries"]}개 영상의 mIoU (점)</text>']
    end=42+len(primary)*36
    for tick in range(0,101,20):
        x=330+tick*4.6
        svg.extend([f'<path d="M{x},40 V{end}" stroke="#dbe3e8"/>',
                    f'<text x="{x}" y="{end+20}" text-anchor="middle">{tick}</text>'])
    for i,(m,values) in enumerate(primary):
        y=44+i*36
        label=escape(m["label"].replace(" · "," "))
        if m.get('policy')=='BeliefUpdate':
            label=f'<tspan textLength="292" lengthAdjust="spacingAndGlyphs">{label}</tspan>'
        w=4.6*float(values[0])
        svg.extend([f'<text x="16" y="{y+16}">{label}</text>',
                    f'<rect x="330" y="{y}" width="{w}" height="21" rx="2" fill="#276e8f"/>',
                    f'<text x="{338+w}" y="{y+16}">{values[0]}</text>'])
    svg.extend([f'<text x="560" y="{end+46}" text-anchor="middle">mIoU (점, 0–100)</text>', '</g></svg>'])
    figure=web/"test-miou.svg"
    write(figure,"\n".join(svg))
    best,values=max(primary,key=lambda row:float(row[1][0]))
    out=["# Method Comparison", "",
         f"Charades-TimeLens에서 같은 영상을 보고 같은 문장이 가리키는 구간을 찾았다. Test {d['queries']}개 영상에서 아래 그림에 포함된 방법 중 **{best['label']}**의 평균 점수가 **{values[0]}점**으로 가장 높았다. 점수가 가까운 방법은 표의 차이와 95% 신뢰구간을 함께 확인해야 한다.", "",
         f"![Test 방법별 mIoU]({href(figure,location)})", "",
         "막대가 길수록 예측 구간과 GT가 많이 겹쳤다. Zero-shot은 학습 전 모델을 사용하고 GT-SFT는 Train 256개에서 GT 구간 예측을 5 epoch 학습했다. Entropy RL과 tIoU RL은 프레임을 더 볼 시각을 학습했다. Free와 Proposal-Guided는 세 번에 걸쳐 시각과 질문을 정했고 Proposal-Guided에만 첫 예측에서 파생한 후보 구간을 제공했다.", "",
         "결과 탭에서 두 방법과 영상을 고른 뒤 방법 이름 아래의 세부 항목을 펼치면 모델 입력과 출력을 확인할 수 있다. 여러 차례 관측한 방법은 회차별 질문, 요청 시각, 실제 추가 프레임, 답변, 최종 예측을 함께 보여 준다.", "",
         "## 점수 읽는 법", "",
         "각 영상에 query가 하나씩 있다. 예측 구간과 GT가 겹치는 시간을 두 구간의 합집합 길이로 나눈 값이 tIoU다. mIoU는 전체 평균 tIoU에 100을 곱한 점수다. R@τ는 반올림 전 tIoU가 τ 이상인 query 비율(%)이다. 세 기준 모두 값이 클수록 좋다.", "",
         "차이는 각 방법의 mIoU에서 같은 분할의 Zero-shot uniform 2 FPS 점수를 뺀 값이다. 95% 신뢰구간은 같은 영상을 묶어 재추출하는 paired bootstrap으로 계산했다. Free와 Proposal-Guided가 포함된 비교는 5,000회, 나머지는 2,000회다. 신뢰구간이 0을 포함하면 개선 또는 하락이라고 단정하기 어렵다.", ""]
    if any(m.get("family")=="free-single-grid" for m,_ in primary):
        out=[v.replace("Free와 Proposal-Guided가 포함된 비교는","Free Image Reasoning, Proposal-Guided Image Reasoning, Free Single, Free Grid 중 하나라도 포함되면") for v in out]
        out.insert(out.index("## 점수 읽는 법"),
            "Free Single과 Free Grid는 처음 본 영상과 세 번의 관측을 같은 대화에 남긴다. Single은 고른 시각의 한 장을, Grid는 그 전후 0.5초 이내의 장면을 최대 아홉 칸에 배치한 이미지 한 장을 본다. 두 조건 모두 회차마다 쓰는 시각 토큰 수가 같다. 추가 이미지를 영상에 합치지 않는다.\n")
    if any(m.get("policy")=="BeliefUpdate" for m,_ in primary):
        out=[v.replace("Free Single, Free Grid 중 하나라도 포함되면","Free Single, Free Grid, BeliefUpdate 중 하나라도 포함되면") for v in out]
        out.insert(out.index("## 점수 읽는 법"),
            "finetuning_Cha-TimeLens_256_BeliefUpdate는 한 대화에서 관측 질문과 시각을 세 차례 고른다. 매번 원본 이미지 한 장에서 얻은 답변과 근거로 현재 판단을 유지·수정·보류한 뒤 사건 구간을 다시 예측한다. 학습 전을 포함해 Val mIoU가 가장 높았던 가중치만 Test에 사용한다.\n")
    for scope in ["test","val"]:
        d=registry[scope]
        out.extend([f"## {scope.title()} {d['queries']}개 영상", "",
                    "학습 중 평가한 epoch와 추가 대조군을 포함했다. Val은 설정과 가중치를 선택할 때 사용했으므로 Test와 따로 해석해야 한다." if scope=="val" else "같은 Test 영상으로 평가한 조건만 실었다. 각 방법 이름을 누르면 해당 조건의 첫 영상으로 간다.", "",
                    "| 방법 | mIoU | 차이(점) | 95% 신뢰구간(점) | R@0.3 | R@0.5 | R@0.7 |",
                    "|---|---:|---:|---:|---:|---:|---:|"])
        for m,v,p in _rows(d):
            diff=p["delta"][0] if p else "—"
            ci=" ~ ".join(p["ci"]) if p else "—"
            ref="B" if p else "GT-SFT-B"
            url=f"detail.html#split={scope}&ref={ref}&vs={m['id']}"
            out.append(f"| [{m['label']}]({url}) | {v[0]} | {diff} | {ci} | {v[1]} | {v[2]} | {v[3]} |")
        out.append("")
    write(location/"REPORT.md","\n".join(out)+"\n")
