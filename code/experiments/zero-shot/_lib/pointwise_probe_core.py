"""Pointwise probe · frozen settings, probe schedule, prompts and interval rules.

Pure functions only. Nothing here reads GT, greedy answers or model outputs
from disk; the inference modules import this file and the public manifest.
"""
import datetime, hashlib, json, math, os
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / '_lib').is_dir() and (p / 'artifacts').is_dir())
FAMILY = 'query/pointwise_probe'
OUT = ROOT / 'artifacts/runs' / FAMILY / 'pilot/900'
RESULTS = ROOT / 'results' / FAMILY / 'pilot/900'
SOURCE = ROOT / 'artifacts/runs/rollout/deterministic/pilot/900'
COHORT = ROOT / 'artifacts/common/cohorts/nested_pilot_v1/pilot_900/samples.json'
COHORT_SHA256 = 'e92620e9b56da0ca62af58b2da07ab2fb3fa5bac58ab20aa880b709426124db7'
MODEL = Path('/home/irteam/backbones/models/Qwen3-VL-8B-Instruct')
PUBLIC = OUT / 'metadata/public_manifest.json'

CONDITIONS = ['C-single', 'C-grid', 'B']          # execution order
PROBES = 64
SUBSETS = {64: 1, 32: 2, 16: 4}                   # N -> stride, starting at probe 1
RULES = ['R1', 'R2', 'R3', 'R0']

PROMPTS = {
    'B': "Is the event described by '{query}' in progress at {t} seconds of the video? "
         "Answer with one word: yes, no, or unclear.",
    'C-single': "Is the event described by '{query}' in progress in this image? "
                "Answer with one word: yes, no, or unclear.",
    'C-grid': "This image is a 3 by 3 grid of consecutive video frames in time order from top left to bottom right. "
              "Is the event described by '{query}' in progress at the moment shown in the center cell? "
              "Answer with one word: yes, no, or unclear.",
}

# First token of the tokenizer encoding of each surface form
# {word, Word, WORD} x {no leading space, one leading space}; checked at load time.
ANSWER_FORMS = {w: [sp + f for f in (w, w.capitalize(), w.upper()) for sp in ('', ' ')] for w in ('yes', 'no', 'unclear')}
ANSWER_TOKEN_IDS = {
    'yes': [9693, 9834, 9454, 7414, 14004, 14080],
    'no': [2152, 902, 2753, 2308, 8996, 5664],
    'unclear': [1347, 24416, 63718, 28779, 12633, 75255],
}

CONFIG = dict(
    family=FAMILY, scope='pilot', queries=900, pilot300_subset='first 300 rows of the frozen cohort order',
    cohort='nested_pilot_v1/pilot_900', cohort_sha256=COHORT_SHA256,
    model='Qwen3-VL-8B-Instruct', lora=None, dtype='bfloat16', attention='flash_attention_2', seed=42,
    conditions=CONDITIONS, probes=PROBES,
    probe_time='t_i = round_half_up((i-0.5)*D/64, 0.1 s), i=1..64',
    duration='D = plan.duration recorded with the reused greedy input (decoded frame count / source fps)',
    subsets={str(k): f'probes 1,{1+v},{1+2*v},... (stride {v})' for k, v in SUBSETS.items()},
    prompts=PROMPTS,
    answer_forms=ANSWER_FORMS, answer_token_ids=ANSWER_TOKEN_IDS,
    answer_rule='argmax over the full vocabulary at the first generated position; member of a set -> that answer; otherwise parse failure',
    probability='softmax over the full vocabulary in float64 from the float32-cast bfloat16 logits; set members summed',
    parse_failure_stop=0.02,
    greedy=dict(source='artifacts/runs/rollout/deterministic/pilot/900/rollouts/<sample_key>.json candidates[0]',
                input='2 FPS, video then query, one fixed HxW per video near 100352 px, no video token cap',
                scoring='unrounded IoU, no clipping; parse failure, non-positive interval or missing EOS scores 0'),
    b_input='same frames, PTS, HxW and pixel tensor as the greedy input; only the user text differs',
    c_single='fine-tuning free_single_grid.vision Single: nearest PTS within 0.5 s, canvas 2x greedy frame HxW, gray padding',
    c_grid='fine-tuning free_single_grid.vision Grid: 9 targets t+(j-4)/8 s, 8 px gutters, blank gray for outside/duplicate cells',
    chat='single user turn, no system prompt, image or video before text, generation prompt appended',
    forward='one forward per call, logits at the last position only, no token is generated',
    b_prefix='longest token prefix shared by the 64 prompts of a query is prefilled once; suffixes of equal token length are batched without padding',
    b_rows_rule='rows per forward = min(group size, floor(64 GiB / ((prefix+suffix tokens) * 147456 bytes))); halve on CUDA OOM',
    c_rows_rule='rows per forward = the 64 probes of one query (same canvas, same token length, no padding); halve on CUDA OOM',
    boundary_adjacent_seconds=0.5,
    rules=dict(R1='yes=+1, no=-1, unclear or parse failure=0; maximum-sum contiguous run; ties longer, then earlier',
               R2='score=clip(log p_yes - log p_no, -5, 5); maximum-sum contiguous run; ties longer, then earlier',
               R3='R2 score minus the per-query median over the probes in use; same search',
               R0='first yes probe to last yes probe'),
    segment_edges='start = midpoint to the previous probe or 0; end = midpoint to the next probe or D',
    no_segment='no run with positive sum (R0: no yes); scored (a) as IoU 0 and (b) by substituting the greedy interval',
    bootstrap=dict(unit='video', draws=5000, seed=42, paired=True),
    validation=dict(batch_vs_single='same top token and |delta p_yes| <= 0.01',
                    prefix_reuse_vs_full='same top token and |delta p_yes| <= 0.01'),
    time_gate=dict(total_hours=12, b_hours=6, b_fallback='pilot 300 subset only'),
)


def stamp():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()


def read(p):
    return json.loads(Path(p).read_text())


def write(p, v):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(v, ensure_ascii=False, allow_nan=False) + '\n')
    tmp.replace(p)


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def digest(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def probe_times(duration, probes=PROBES):
    """t_i = (i-0.5)*D/N rounded half-up to 0.1 s. Depends on D only."""
    d = Decimal(repr(float(duration)))
    out = [float(((Decimal(2 * i - 1) * d) / Decimal(2 * probes)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
           for i in range(1, probes + 1)]
    assert all(b > a for a, b in zip(out, out[1:])), 'probe times must be strictly increasing'
    assert 0 <= out[0] and out[-1] <= float(duration)
    return out


def time_text(t):
    return f'{t:.1f}'


def prompt(condition, query, t=None):
    if condition == 'B':
        return PROMPTS['B'].format(query=query, t=time_text(t))
    return PROMPTS[condition].format(query=query)


def subset(n):
    """Zero-based probe positions used for the N-probe version."""
    return list(range(0, PROBES, SUBSETS[n]))


def iou(a, b):
    return max(0., min(a[1], b[1]) - max(a[0], b[0])) / max(1e-12, max(a[1], b[1]) - min(a[0], b[0])) if a and b else 0.


def best_run(scores):
    """Maximum-sum contiguous run. Ties: longer, then earlier. None unless the sum is positive."""
    best = None
    n = len(scores)
    for a in range(n):
        total = 0.
        for b in range(a, n):
            total += scores[b]
            key = (total, b - a + 1, -a)
            if best is None or key > best[0]:
                best = (key, a, b)
    if best is None or not best[0][0] > 0:
        return None
    return best[1], best[2]


def run_interval(times, run, duration):
    if run is None:
        return None
    a, b = run
    start = 0. if a == 0 else (times[a - 1] + times[a]) / 2
    end = float(duration) if b == len(times) - 1 else (times[b] + times[b + 1]) / 2
    return [start, end]


def rule_scores(rule, answers, p_yes, p_no):
    if rule == 'R1':
        return [1. if a == 'yes' else -1. if a == 'no' else 0. for a in answers]
    raw = [max(-5., min(5., math.log(y) - math.log(n))) for y, n in zip(p_yes, p_no)]
    if rule == 'R2':
        return raw
    if rule == 'R3':
        s = sorted(raw)
        m = len(s)
        median = s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2
        return [x - median for x in raw]
    raise ValueError(rule)


def segment(rule, times, answers, p_yes, p_no, duration):
    """Return (interval or None, whole_video flag) for one query and one probe subset."""
    if rule == 'R0':
        yes = [i for i, a in enumerate(answers) if a == 'yes']
        run = (yes[0], yes[-1]) if yes else None
    else:
        run = best_run(rule_scores(rule, answers, p_yes, p_no))
    return run_interval(times, run, duration), bool(run and run == (0, len(times) - 1))


def truth(t, gt):
    return 'yes' if gt[0] <= t <= gt[1] else 'no'


def boundary_adjacent(t, gt, width=0.5):
    return int(abs(t - gt[0]) <= width or abs(t - gt[1]) <= width)
