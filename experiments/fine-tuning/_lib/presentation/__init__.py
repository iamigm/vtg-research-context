"""Shared display order for the fixed baselines. Keep raw IDs and registration order."""
LABELS={
    "B":"Zero-shot · uniform 2 FPS", "U":"Zero-shot · uniform 추가 (평균 ≈3 FPS)",
    "GT-SFT-B":"GT-SFT · uniform 2 FPS", "GT-SFT-U":"GT-SFT · uniform 추가 (평균 ≈3 FPS)",
    "P":"Zero-shot · 프레임 재사용",
    **{f"L{i}":f"Zero-shot · {i}사분구간에 추가" for i in range(1,5)},
    **{f"epoch_{i}-B":f"GT-SFT · uniform 2 FPS · epoch {i}" for i in range(1,5)}
}
CORE=("B","U","GT-SFT-B","GT-SFT-U")
CONTROLS=("P","L1","L2","L3","L4")
BASELINES=("B","U","untrained",*CONTROLS,"GT-SFT-B","GT-SFT-U")
def group(key):
    if key.startswith("epoch_"):return "GT-SFT · Val 학습 곡선"
    if key in CONTROLS:return "Zero-shot · 추가 대조군"
    return "GT-SFT" if key.startswith("GT-SFT") else "Zero-shot"

def display_order(ids):
    """Within each baseline show the reference, sampling variants, then controls."""
    ids=list(ids)
    return ([k for k in BASELINES if k in ids]
            +[k for k in ids if k.startswith("epoch_")]
            +[k for k in ids if k not in BASELINES and not k.startswith("epoch_")])
