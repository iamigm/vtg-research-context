"""Presentation vocabulary shared by plots, reports and their appendices."""
def clean(s):
    for old,new in [
        ("초기 관찰은 2 FPS다.","기본 입력은 uniform 2 FPS다."),
        ("초기 관찰을","uniform 2 FPS 입력을"),("초기 관찰은","uniform 2 FPS 입력은"),("초기 관찰과","uniform 2 FPS 입력과"),
        ("초기 관찰","uniform 2 FPS"),("균등 추가 관찰은","uniform 추가 방식은"),("균등 추가 관찰을","uniform 추가 방식(평균 약 3 FPS)을"),
        ("균등 추가 관찰","uniform 추가(평균 약 3 FPS)"),("균등 추가","uniform 추가"),("균등 초기","uniform 2 FPS"),
        ("구간 집중 관찰","사분구간별 프레임 증량"),("집중 관찰했다","프레임을 더 넣어 평가했다"),("집중 관찰","구간별 증량"),
        ("추가 쌍의 시각에 가장 가까운 초기 프레임 쌍을 복제한다","각 추가 시각에 가장 가까운 기본 프레임 두 장을 재사용한다"),
        ("미사용 원본 프레임 쌍을 더하고 초기 쌍을 유지해","아직 사용하지 않은 인접 프레임 두 장을 더하고 uniform 2 FPS 입력을 유지해"),
        ("추가 프레임 쌍을","인접 프레임 두 장을"),("프레임 쌍","시간축 병합 단위(2장)"),
        ("복제 대조","프레임 재사용 대조"),("초기 화면 복제","기본 프레임 재사용"),("초기 화면을 복제","기본 프레임을 재사용"),
        ("초기 입력 B","uniform 2 FPS 입력"),("균등 관찰","uniform 추가"),("균등","uniform"),
        ("초기 2 FPS","uniform 2 FPS"),("새 화상","새 프레임"),("실측 쌍 중심을","두 프레임의 실측 PTS 평균을"),
        ("두 프레임의 쌍 내부 간격도 B와 추가 관찰에서 다르다.","시간축으로 병합되는 두 프레임 사이의 간격도 uniform 2 FPS 입력과 추가 추출분에서 다르다."),
        ("GT 중심점별 구간별 증량","GT 중심점에 따른 구간별 증량"),("L3 구간별 증량","L3에 프레임을 더한 조건"),("L4 구간별 증량","L4에 프레임을 더한 조건"),
        ("TimeLens 추가 관찰 · pilot","Charades-TimeLens 학습과 프레임 sampling · pilot"),
        ("TimeLens 관찰 보상 비교","Charades-TimeLens 프레임 선택 보상 비교")]:
        s=s.replace(old,new)
    return s

def chart(s):
    return clean(s).replace('uniform 추가(평균 약 3 FPS)','uniform 추가 ≈3 FPS').replace('사분구간별 프레임 증량','구간 증량').replace('uniform 추가 방식(평균 약 3 FPS)','uniform 추가 ≈3 FPS')
