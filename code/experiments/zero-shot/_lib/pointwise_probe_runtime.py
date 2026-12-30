"""Pointwise probe · GPU inference for C-single, C-grid and B.

Reads only the public manifest, the prepared observation images and the
stored description of the greedy *input* (frames, PTS, HxW, hashes).
It never opens GT or greedy answers. One forward per call; no generation.
"""
import os, sys, time, json, threading, traceback, resource, hashlib
for _name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[_name] = '1'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pointwise_probe_core import (OUT, PUBLIC, MODEL, CONFIG, CONDITIONS, PROBES, ANSWER_FORMS, ANSWER_TOKEN_IDS,
                                  probe_times, prompt, read, write, stamp, digest)

KV_BYTES_PER_TOKEN = 36 * 2 * 8 * 128 * 2          # layers x (key,value) x kv heads x head dim x bf16 bytes
KV_BUDGET = 64 * 2 ** 30
VISION_END, IMAGE_PAD, VIDEO_PAD = 151653, 151655, 151656
TAIL = '<|im_end|>\n<|im_start|>assistant\n'


class Blocked(RuntimeError):
    """A frozen stop condition was met; a human decision is required."""
    def __init__(self, reason, decision):
        super().__init__(reason)
        self.reason, self.decision = reason, decision


# ---------------------------------------------------------------- status

class Progress:
    def __init__(self, root=OUT, total=900, scope='pilot 900 query'):
        self.root = Path(root)
        self.start = time.monotonic()
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.anon_peak = 0
        self.state = dict(state='running', stage='starting', scope=scope, model=MODEL.name, condition=None,
                          completed=0, total=total, completed_by_condition={}, completed_by_dataset={},
                          eta_seconds=None, eta_scope='remaining inference of all conditions from observed throughput; excludes report',
                          finished=False, blocked=None, error=None)
        (self.root / 'logs').mkdir(parents=True, exist_ok=True)
        threading.Thread(target=self.heartbeat, daemon=True).start()

    def update(self, **values):
        with self.lock:
            self.state.update(values)
            self.state.update(timestamp=stamp(), elapsed_seconds=time.monotonic() - self.start)
            total = self.state['total'] or 1
            self.state['percentage'] = 100 * self.state['completed'] / total
            write(self.root / 'metadata/status.json', self.state)
            line = json.dumps(self.state, ensure_ascii=False)
            with (self.root / 'logs/progress.log').open('a') as f:
                f.write(line + '\n')
            print(line, flush=True)

    def heartbeat(self):
        while not self.stop.wait(20):
            self.anon_peak = max(self.anon_peak, anon_bytes())
            self.update()


def anon_bytes():
    try:
        for line in Path('/sys/fs/cgroup/memory.stat').read_text().splitlines():
            if line.startswith('anon '):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def event(root, kind, **details):
    path = Path(root) / 'metadata/events.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as f:
        f.write(json.dumps(dict(kind=kind, timestamp=stamp(), **details), ensure_ascii=False) + '\n')


# ---------------------------------------------------------------- model

def load_model():
    import fps_spatial_control  # noqa: F401  puts the pinned transformers build first on sys.path
    import torch, random, numpy as np
    from transformers import AutoModelForImageTextToText, AutoProcessor
    random.seed(42); np.random.seed(42); torch.manual_seed(42); torch.cuda.manual_seed_all(42)
    torch.set_num_threads(2)
    began = time.perf_counter()
    processor = AutoProcessor.from_pretrained(MODEL, local_files_only=True, do_resize=False)
    model = AutoModelForImageTextToText.from_pretrained(MODEL, local_files_only=True, dtype=torch.bfloat16,
                                                        attn_implementation='flash_attention_2',
                                                        device_map={'': 'cuda:0'}).eval().requires_grad_(False)
    torch.cuda.synchronize()
    tok = processor.tokenizer
    for word, forms in ANSWER_FORMS.items():
        ids = [tok.encode(f, add_special_tokens=False)[0] for f in forms]
        assert ids == ANSWER_TOKEN_IDS[word], (word, ids)
    sets = list(ANSWER_TOKEN_IDS.values())
    assert len(set(sum(sets, []))) == sum(map(len, sets)), 'answer token sets overlap'
    assert tok.convert_tokens_to_ids('<|vision_end|>') == VISION_END
    assert tok.convert_tokens_to_ids('<|image_pad|>') == IMAGE_PAD and tok.convert_tokens_to_ids('<|video_pad|>') == VIDEO_PAD
    engine = Engine(model, processor, time.perf_counter() - began)
    return engine


class Engine:
    def __init__(self, model, processor, load_seconds):
        import torch
        self.torch, self.model, self.processor, self.tok = torch, model, processor, processor.tokenizer
        self.load_seconds = load_seconds
        self.vision_seconds = 0.
        self._vision_start = None
        self.answer_ids = {w: torch.tensor(ids, device='cuda') for w, ids in ANSWER_TOKEN_IDS.items()}
        self.answer_of = {i: w for w, ids in ANSWER_TOKEN_IDS.items() for i in ids}
        self.local = threading.local()
        model.model.visual.register_forward_pre_hook(self._before_vision)
        model.model.visual.register_forward_hook(self._after_vision)

    def proc(self):
        """Input threads get their own processor: the timestamp patch and tokenizer padding state are per instance."""
        if threading.current_thread() is threading.main_thread():
            return self.processor
        own = getattr(self.local, 'processor', None)
        if own is None:
            from transformers import AutoProcessor
            own = self.local.processor = AutoProcessor.from_pretrained(MODEL, local_files_only=True, do_resize=False)
        return own

    def _before_vision(self, module, args):
        self.torch.cuda.synchronize()
        self._vision_start = time.perf_counter()

    def _after_vision(self, module, args, output):
        self.torch.cuda.synchronize()
        self.vision_seconds += time.perf_counter() - self._vision_start

    def forward(self, **inputs):
        """One synchronized forward. Returns (output, total seconds, vision encoder seconds)."""
        torch = self.torch
        vision = self.vision_seconds
        torch.cuda.synchronize()
        began = time.perf_counter()
        with torch.inference_mode():
            out = self.model(**inputs, logits_to_keep=1)
        torch.cuda.synchronize()
        return out, time.perf_counter() - began, self.vision_seconds - vision

    def readout(self, logits):
        """logits: (rows, vocab) bf16 on GPU -> per-row lists."""
        torch = self.torch
        with torch.inference_mode():
            lp = torch.log_softmax(logits.float().double(), -1)
            top_lp, top = lp.max(-1)
            p = {w: lp[:, ids].exp().sum(-1).tolist() for w, ids in self.answer_ids.items()}
        top = top.tolist()
        return dict(top_token_id=top, top_token=[self.tok.decode([i]) for i in top],
                    answer=[self.answer_of.get(i, 'parse_failure') for i in top],
                    p_top=top_lp.exp().tolist(), p_yes=p['yes'], p_no=p['no'], p_unclear=p['unclear'])


def collapse(text):
    """Shorten runs of visual placeholder tokens for logging."""
    import re
    return re.sub(r'((?:<\|(?:image|video)_pad\|>)+)', lambda m: f'{m.group(0)[:13]}x{len(m.group(0)) // 13}', text)


def out_of_memory(engine, error):
    return isinstance(error, engine.torch.OutOfMemoryError) or 'out of memory' in str(error).lower()


# ---------------------------------------------------------------- C-single / C-grid

def c_inputs(engine, row, condition, root=OUT):
    """CPU side of one query: 64 PNG canvases -> one padded-free processor batch."""
    from PIL import Image
    processor = engine.proc()
    obs = read(Path(root) / 'observations' / f'{row["sample_key"]}.json')
    times = probe_times(row['duration'])
    assert obs['times'] == times and obs['uses_gt'] is False
    metas = obs['observations'][condition]
    t0 = time.perf_counter()
    images = []
    for meta, t in zip(metas, times):
        assert meta['seconds'] == t
        with Image.open(Path(root) / meta['image']) as im:
            images.append(im.convert('RGB'))
    t1 = time.perf_counter()
    question = prompt(condition, row['query'])
    chat = processor.apply_chat_template([dict(role='user', content=[dict(type='image'), dict(type='text', text=question)])],
                                         tokenize=False, add_generation_prompt=True)
    batch = processor(text=[chat] * len(images), images=images, do_resize=False, padding=True, return_tensors='pt')
    visual = metas[0]['visual_tokens']
    ids = batch['input_ids']
    assert bool((batch['attention_mask'] == 1).all()) and bool((ids == ids[0]).all()), 'rows must be identical without padding'
    assert batch['image_grid_thw'].tolist() == [m['image_grid_thw'] for m in metas]
    assert int((ids[0] == IMAGE_PAD).sum()) == visual and batch['pixel_values'].shape[0] == visual * 4 * len(images)
    decoded = processor.tokenizer.decode(ids[0])
    expected = '<|im_start|>user\n<|vision_start|>' + '<|image_pad|>' * visual + '<|vision_end|>' + question + TAIL
    assert decoded == expected, 'model input differs from the frozen prompt'
    tensors = {k: batch[k].pin_memory() if k == 'pixel_values' else batch[k] for k in ('input_ids', 'attention_mask', 'pixel_values', 'image_grid_thw')}
    return dict(tensors=tensors, times=times, metas=metas, visual=visual, length=int(ids.shape[1]), decoded=decoded,
                load_seconds=t1 - t0, preprocess_seconds=time.perf_counter() - t1,
                prepare=obs['timing']['by_condition'][condition])


def c_forward(engine, item, rows):
    """Forward a subset of the 64 rows. Returns (readout, seconds, vision seconds)."""
    torch = engine.torch
    t = item['tensors']
    per = item['visual'] * 4
    index = torch.tensor(rows)
    if len(rows) == len(item['times']):
        pixels = t['pixel_values']
    else:
        pixels = torch.cat([t['pixel_values'][r * per:(r + 1) * per] for r in rows])
    t0 = time.perf_counter()
    gpu = dict(input_ids=t['input_ids'][index].cuda(non_blocking=True), attention_mask=t['attention_mask'][index].cuda(non_blocking=True),
               pixel_values=pixels.cuda(non_blocking=True), image_grid_thw=t['image_grid_thw'][index].cuda(non_blocking=True))
    torch.cuda.synchronize()
    transfer = time.perf_counter() - t0
    out, seconds, vision = engine.forward(**gpu, use_cache=False)
    result = engine.readout(out.logits[:, -1])
    del out, gpu
    return result, seconds, vision, transfer


def chunked(engine, root, sample_key, condition, n, fn, limit=None):
    """Run fn(rows) over row chunks, halving the chunk size on CUDA OOM."""
    size = min(n, limit or n)
    start, parts = 0, []
    while start < n:
        rows = list(range(start, min(n, start + size)))
        try:
            parts.append((rows, fn(rows)))
            start += len(rows)
        except Exception as error:
            if not out_of_memory(engine, error) or size == 1:
                raise
            engine.torch.cuda.empty_cache()
            event(root, 'oom_batch_reduction', condition=condition, sample_key=sample_key, rows_before=size, rows_after=max(1, size // 2))
            size = max(1, size // 2)
    return parts


def c_query(engine, row, condition, item, root=OUT, limit=None):
    began = time.perf_counter()
    parts = chunked(engine, root, row['sample_key'], condition, len(item['times']), lambda rows: c_forward(engine, item, rows), limit)
    record = dict(sample_key=row['sample_key'], dataset=row['dataset'], condition=condition, duration=row['duration'], times=item['times'],
                  center_pts=[m['center_pts'] for m in item['metas']], filled=[m['filled'] for m in item['metas']],
                  input_tokens=[item['length']] * len(item['times']), seconds=[None] * len(item['times']), uses_gt=False)
    fields = ('top_token_id', 'top_token', 'answer', 'p_top', 'p_yes', 'p_no', 'p_unclear')
    for f in fields:
        record[f] = [None] * len(item['times'])
    cost = Counter()
    batch_rows = []
    for rows, (result, seconds, vision, transfer) in parts:
        for j, r in enumerate(rows):
            for f in fields:
                record[f][r] = result[f][j]
            record['seconds'][r] = seconds / len(rows)
        cost['forward_seconds'] += seconds
        cost['vision_seconds'] += vision
        cost['transfer_seconds'] += transfer
        batch_rows.append(len(rows))
    n = len(item['times'])
    cost = dict(cost, language_seconds=cost['forward_seconds'] - cost['vision_seconds'], forward_passes=len(parts), batch_rows=batch_rows,
                visual_tokens=item['visual'] * n, text_tokens=(item['length'] - item['visual']) * n,
                computed_tokens=item['length'] * n, logical_tokens=item['length'] * n,
                load_seconds=item['load_seconds'], preprocess_seconds=item['preprocess_seconds'],
                decode_seconds=item['prepare']['decode_seconds'], compose_seconds=item['prepare']['compose_seconds'],
                gpu_wall_seconds=time.perf_counter() - began)
    return record, cost


# ---------------------------------------------------------------- B

def tensorhash(x):
    return hashlib.sha256(x.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def b_inputs(engine, row):
    """CPU side of one query: the greedy video input, the 64 prompts and their shared token prefix."""
    from search.probability_budget_inputs import source_frames, processor_input
    torch = engine.torch
    processor = engine.proc()
    tok = processor.tokenizer
    t0 = time.perf_counter()
    prior, cache, frames = source_frames(dict(sample_key=row['sample_key']))
    plan = cache['plans']['2']
    assert prior['fps'] == 2 and prior['order'] == 'video_query' and prior['uses_gt'] is False and plan['uses_gt'] is False
    assert plan['duration'] == row['duration'] and prior['hw'] == row['hw'] and prior['plan']['frame_ids'] == plan['frame_ids']
    t1 = time.perf_counter()
    times = probe_times(row['duration'])
    texts = [prompt('B', row['query'], t) for t in times]
    cpu = processor_input(processor, frames, plan['frame_ids'], plan['source_pts'], cache['source_fps'], cache['N'], direct_text=texts[0])
    t2 = time.perf_counter()
    hashes = {k: tensorhash(cpu[k]) for k in ('pixel_values_videos', 'video_grid_thw')}
    assert all(hashes[k] == prior['hashes'][k] for k in hashes), 'video tensor differs from the greedy input'
    ids0 = cpu['input_ids'][0].tolist()
    video_end = max(i for i, v in enumerate(ids0) if v == VISION_END) + 1
    assert ids0[:video_end] == prior['input_ids'][:video_end], 'video token prefix differs from the greedy input'
    tails = [tok.encode(text + TAIL, add_special_tokens=False) for text in texts]
    assert tails[0] == ids0[video_end:], 'tail tokenization differs from the processor'
    for text, tail in zip(texts, tails):
        assert tok.decode(tail) == text + TAIL, 'model input differs from the frozen prompt'
    common = 0
    while all(len(t) > common and t[common] == tails[0][common] for t in tails):
        common += 1
    prefix = video_end + common
    suffixes = [t[common:] for t in tails]
    assert all(suffixes)
    visual = int(sum(v == VIDEO_PAD for v in ids0))
    assert visual == prior['visual_tokens']
    tensors = dict(input_ids=torch.tensor([ids0[:prefix]]), pixel_values_videos=cpu['pixel_values_videos'].pin_memory(),
                   video_grid_thw=cpu['video_grid_thw'])
    return dict(tensors=tensors, times=times, texts=texts, suffixes=suffixes, prefix=prefix, video_end=video_end, visual=visual,
                ids0=ids0, tails=tails, hashes=hashes, source_input_sha256=digest(prior['hashes']),
                load_seconds=t1 - t0, preprocess_seconds=t2 - t1, check_seconds=time.perf_counter() - t2,
                decoded=tok.decode(ids0))


def batch_cache(base, rows):
    """A fresh cache whose layers view the single-row prefix KV expanded to `rows`."""
    from transformers.cache_utils import DynamicCache, DynamicLayer
    cache = DynamicCache()
    layers = []
    for k, v in base:
        layer = DynamicLayer()
        layer.dtype, layer.device = k.dtype, k.device
        layer.keys, layer.values = k.expand(rows, -1, -1, -1), v.expand(rows, -1, -1, -1)
        layer.is_initialized = True
        layers.append(layer)
    cache.layers = layers
    return cache


def b_prefill(engine, item):
    torch = engine.torch
    t = item['tensors']
    t0 = time.perf_counter()
    gpu = dict(input_ids=t['input_ids'].cuda(non_blocking=True), pixel_values_videos=t['pixel_values_videos'].cuda(non_blocking=True),
               video_grid_thw=t['video_grid_thw'].cuda(non_blocking=True))
    gpu['attention_mask'] = torch.ones_like(gpu['input_ids'])
    torch.cuda.synchronize()
    transfer = time.perf_counter() - t0
    out, seconds, vision = engine.forward(**gpu, use_cache=True)
    base = [(layer.keys, layer.values) for layer in out.past_key_values.layers]
    assert base[0][0].shape[0] == 1 and base[0][0].shape[2] == item['prefix']
    rope = engine.model.model.rope_deltas.clone()
    del out, gpu
    return dict(base=base, rope=rope, seconds=seconds, vision=vision, transfer=transfer,
                kv_bytes=sum(k.numel() * k.element_size() + v.numel() * v.element_size() for k, v in base))


def b_suffix(engine, item, state, rows):
    """Rows must share one suffix token length."""
    torch = engine.torch
    lengths = {len(item['suffixes'][r]) for r in rows}
    assert len(lengths) == 1
    s, p = lengths.pop(), item['prefix']
    engine.model.model.rope_deltas = state['rope'].clone()
    ids = torch.tensor([item['suffixes'][r] for r in rows], device='cuda')
    cache = batch_cache(state['base'], len(rows))
    out, seconds, vision = engine.forward(input_ids=ids, attention_mask=torch.ones((len(rows), p + s), dtype=torch.long, device='cuda'),
                                          past_key_values=cache, cache_position=torch.arange(p, p + s, device='cuda'), use_cache=True)
    assert vision == 0 and bool((engine.model.model.rope_deltas == state['rope']).all())
    result = engine.readout(out.logits[:, -1])
    del out, cache
    return result, seconds


def b_full(engine, item, r):
    """Reference: the whole prompt of probe r in one forward, no reuse."""
    torch = engine.torch
    t = item['tensors']
    ids = torch.tensor([item['ids0'][:item['video_end']] + item['tails'][r]], device='cuda')
    out, seconds, _ = engine.forward(input_ids=ids, attention_mask=torch.ones_like(ids),
                                     pixel_values_videos=t['pixel_values_videos'].cuda(), video_grid_thw=t['video_grid_thw'].cuda(),
                                     use_cache=False)
    result = engine.readout(out.logits[:, -1])
    del out
    return result, seconds


def b_rows_limit(item):
    longest = max(map(len, item['suffixes']))
    return max(1, KV_BUDGET // ((item['prefix'] + longest) * KV_BYTES_PER_TOKEN))


def b_query(engine, row, item, root=OUT, limit=None, keep_state=False):
    torch = engine.torch
    began = time.perf_counter()
    try:
        state = b_prefill(engine, item)
    except Exception as error:
        if not out_of_memory(engine, error):
            raise
        torch.cuda.empty_cache()
        event(root, 'oom_retry', condition='B', sample_key=row['sample_key'], stage='prefill')
        state = b_prefill(engine, item)
    n = len(item['times'])
    record = dict(sample_key=row['sample_key'], dataset=row['dataset'], condition='B', duration=row['duration'], times=item['times'],
                  center_pts=[None] * n, input_tokens=[item['prefix'] + len(s) for s in item['suffixes']], seconds=[None] * n, uses_gt=False,
                  video_hashes=item['hashes'], source_input_sha256=item['source_input_sha256'])
    fields = ('top_token_id', 'top_token', 'answer', 'p_top', 'p_yes', 'p_no', 'p_unclear')
    for f in fields:
        record[f] = [None] * n
    cost = Counter(forward_seconds=state['seconds'], vision_seconds=state['vision'], transfer_seconds=state['transfer'])
    batch_rows, passes = [], 1
    cap = min(limit or n, b_rows_limit(item))
    for length in sorted({len(s) for s in item['suffixes']}):
        group = [r for r in range(n) if len(item['suffixes'][r]) == length]
        parts = chunked(engine, root, row['sample_key'], 'B', len(group), lambda idx: b_suffix(engine, item, state, [group[i] for i in idx]), cap)
        for idx, (result, seconds) in parts:
            rows = [group[i] for i in idx]
            for j, r in enumerate(rows):
                for f in fields:
                    record[f][r] = result[f][j]
                record['seconds'][r] = seconds / len(rows) + state['seconds'] / n
            cost['forward_seconds'] += seconds
            cost['suffix_seconds'] += seconds
            batch_rows.append(len(rows))
            passes += 1
    suffix_tokens = sum(map(len, item['suffixes']))
    cost = dict(cost, prefill_seconds=state['seconds'], language_seconds=cost['forward_seconds'] - cost['vision_seconds'],
                forward_passes=passes, batch_rows=batch_rows, visual_tokens=item['visual'],
                text_tokens=item['prefix'] - item['visual'] + suffix_tokens, computed_tokens=item['prefix'] + suffix_tokens,
                logical_tokens=n * item['prefix'] + suffix_tokens, logical_visual_tokens=n * item['visual'],
                prefix_tokens=item['prefix'], video_tokens_end=item['video_end'], prefix_kv_bytes=state['kv_bytes'], rows_limit=cap,
                load_seconds=item['load_seconds'], preprocess_seconds=item['preprocess_seconds'] + item['check_seconds'],
                decode_seconds=0., compose_seconds=0., gpu_wall_seconds=time.perf_counter() - began)
    if keep_state:
        return record, cost, state
    del state
    return record, cost


def b_query_full(engine, row, item, root=OUT, limit=None):
    """B with one whole-prompt forward per call: no prefix reuse, no batching."""
    torch = engine.torch
    began = time.perf_counter()
    n = len(item['times'])
    record = dict(sample_key=row['sample_key'], dataset=row['dataset'], condition='B', duration=row['duration'], times=item['times'],
                  center_pts=[None] * n, input_tokens=[item['video_end'] + len(t) for t in item['tails']], seconds=[None] * n, uses_gt=False,
                  video_hashes=item['hashes'], source_input_sha256=item['source_input_sha256'], b_mode='full')
    fields = ('top_token_id', 'top_token', 'answer', 'p_top', 'p_yes', 'p_no', 'p_unclear')
    for f in fields:
        record[f] = [None] * n
    t = item['tensors']
    t0 = time.perf_counter()
    pixels, grid = t['pixel_values_videos'].cuda(non_blocking=True), t['video_grid_thw'].cuda(non_blocking=True)
    torch.cuda.synchronize()
    cost = Counter(transfer_seconds=time.perf_counter() - t0)
    for r in range(n):
        ids = torch.tensor([item['ids0'][:item['video_end']] + item['tails'][r]], device='cuda')
        out, seconds, vision = engine.forward(input_ids=ids, attention_mask=torch.ones_like(ids), pixel_values_videos=pixels, video_grid_thw=grid, use_cache=False)
        result = engine.readout(out.logits[:, -1])
        del out
        for f in fields:
            record[f][r] = result[f][0]
        record['seconds'][r] = seconds
        cost['forward_seconds'] += seconds
        cost['vision_seconds'] += vision
    tokens = sum(record['input_tokens'])
    cost = dict(cost, language_seconds=cost['forward_seconds'] - cost['vision_seconds'], forward_passes=n, batch_rows=[1] * n,
                visual_tokens=item['visual'] * n, text_tokens=tokens - item['visual'] * n, computed_tokens=tokens, logical_tokens=tokens,
                logical_visual_tokens=item['visual'] * n, prefix_tokens=0, video_tokens_end=item['video_end'], prefix_kv_bytes=0, rows_limit=1,
                load_seconds=item['load_seconds'], preprocess_seconds=item['preprocess_seconds'] + item['check_seconds'],
                decode_seconds=0., compose_seconds=0., gpu_wall_seconds=time.perf_counter() - began)
    return record, cost


# ---------------------------------------------------------------- condition loop

def run_condition(engine, progress, rows, condition, root=OUT, estimate=None, limit=None, b_mode='reuse'):
    """Run every pending query of one condition, saving one file per query."""
    torch = engine.torch
    root = Path(root)
    target = root / 'probes' / condition
    target.mkdir(parents=True, exist_ok=True)
    costs = root / 'compute_cost/query' / f'{condition}.jsonl'
    costs.parent.mkdir(parents=True, exist_ok=True)
    pending = [r for r in rows if not (target / f'{r["sample_key"]}.json').exists()]
    done = len(rows) - len(pending)
    failures = total = 0
    for r in rows:
        path = target / f'{r["sample_key"]}.json'
        if path.exists():
            answers = read(path)['answer']
            failures += answers.count('parse_failure'); total += len(answers)
    make = (lambda r: b_inputs(engine, r)) if condition == 'B' else (lambda r: c_inputs(engine, r, condition, root))
    b_run = b_query_full if b_mode == 'full' else b_query
    run = (lambda r, item: b_run(engine, r, item, root, limit)) if condition == 'B' else (lambda r, item: c_query(engine, r, condition, item, root, limit))
    workers, ahead = (3, 3) if condition == 'B' else (4, 4)
    session = dict(condition=condition, started=stamp(), queries_before=done, pending=len(pending), b_mode=b_mode if condition == 'B' else None)
    wall = time.monotonic()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    by_dataset = Counter(r['dataset'] for r in rows if (target / f'{r["sample_key"]}.json').exists())
    progress.update(stage='inference', condition=condition, completed_by_condition=dict(progress.state['completed_by_condition'], **{condition: done}),
                    completed_by_dataset=dict(by_dataset))
    warm = None
    measured = deque(maxlen=200)
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix='inputs') as pool:
        queue = deque()
        feed = iter(pending)

        def refill():
            while len(queue) < ahead:
                nxt = next(feed, None)
                if nxt is None:
                    return
                queue.append((nxt, pool.submit(make, nxt)))
        refill()
        while queue:
            row, future = queue.popleft()
            waited = time.perf_counter()
            item = future.result()
            waited = time.perf_counter() - waited
            refill()
            if warm is None:
                t0 = time.perf_counter()
                run(row, item)                      # discarded warm-up of this session
                warm = time.perf_counter() - t0
                session['warmup_seconds'] = warm
            t0 = time.perf_counter()
            record, cost = run(row, item)
            record.update(timestamp=stamp(), config_hash=digest(CONFIG))
            t1 = time.perf_counter()
            write(target / f'{row["sample_key"]}.json', record)
            t2 = time.perf_counter()
            cost.update(sample_key=row['sample_key'], dataset=row['dataset'], condition=condition, input_wait_seconds=waited,
                        save_seconds=t2 - t1, query_wall_seconds=t2 - t0 + waited, timestamp=stamp())
            with costs.open('a') as f:
                f.write(json.dumps(cost) + '\n')
            del item
            done += 1
            by_dataset[row['dataset']] += 1
            failures += record['answer'].count('parse_failure'); total += len(record['answer'])
            measured.append(t2 - t0 + waited)
            remaining = (len(rows) - done) * sum(measured) / len(measured)
            later = sum((estimate or {}).get(c, 0) for c in CONDITIONS[CONDITIONS.index(condition) + 1:])
            progress.state.update(completed=progress.state['completed'] + 1, eta_seconds=remaining + later,
                                  completed_by_condition=dict(progress.state['completed_by_condition'], **{condition: done}),
                                  completed_by_dataset=dict(by_dataset), sample_key=row['sample_key'],
                                  parse_failure_rate=failures / max(1, total))
            if done % 10 == 0 or done == len(rows):
                progress.update()
            if total >= 20 * PROBES and failures / total > CONFIG['parse_failure_stop']:
                raise Blocked(f'{condition}: parse failure rate {failures}/{total} exceeds 2%',
                              'Inspect probes/' + condition + ' top tokens; decide whether to change the answer token sets or the prompt')
    torch.cuda.synchronize()
    session.update(ended=stamp(), wall_seconds=time.monotonic() - wall, queries_done=done - session['queries_before'],
                   peak_allocated_bytes=torch.cuda.max_memory_allocated(), peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                   parse_failures=failures, calls=total, process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   cgroup_anon_peak_bytes=max(progress.anon_peak, anon_bytes()), input_workers=workers)
    with (root / 'metadata/sessions.jsonl').open('a') as f:
        f.write(json.dumps(session) + '\n')
    return session


def environment(engine, extra=None):
    import torch, transformers, flash_attn, subprocess
    smi = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
    return dict(python=sys.version, torch=torch.__version__, transformers=transformers.__version__, transformers_path=transformers.__file__,
                flash_attn=flash_attn.__version__, cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(),
                gpu=torch.cuda.get_device_name(0), gpu_total_memory=torch.cuda.get_device_properties(0).total_memory, nvidia_smi=smi,
                attention='flash_attention_2', dtype='bfloat16', torch_threads=torch.get_num_threads(),
                cpu_max=Path('/sys/fs/cgroup/cpu.max').read_text().strip(), cpus_visible=len(os.sched_getaffinity(0)),
                memory_max=Path('/sys/fs/cgroup/memory.max').read_text().strip(), model_load_seconds=engine.load_seconds,
                timestamp=stamp(), **(extra or {}))


def main():
    """Worker: C-single, C-grid, B on the public manifest. Image preparation must already be complete."""
    import fcntl
    rows = read(PUBLIC)
    scope = read(OUT / 'metadata/execution_scope.json')
    smoke = read(OUT / 'validation/gpu_smoke.json')
    assert smoke['config_hash'] == digest(CONFIG)
    active = [c for c in CONDITIONS if scope['queries'][c] > 0]
    for c in active:
        assert c in smoke['passed_conditions'] or c in scope.get('released', {}), f'{c} has neither passed the smoke gate nor been released'
    total = sum(scope['queries'][c] for c in active)
    held = scope.get('held', {})
    with (OUT / 'metadata/run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        progress = Progress(OUT, total=total)
        if held:
            progress.state['blocked'] = dict(held_conditions=held, note='held conditions are not run; the others continue')
        try:
            completed = sum((OUT / 'probes' / c / f'{r["sample_key"]}.json').exists() for c in active for r in rows[:scope['queries'][c]])
            progress.update(stage='loading model', completed=completed, active_conditions=active)
            event(OUT, 'session_start', completed=completed, active_conditions=active)
            engine = load_model()
            event(OUT, 'model_loaded', seconds=engine.load_seconds)
            write(OUT / 'metadata/environment.json', environment(engine, dict(frame_workers=scope.get('frame_workers'))))
            estimate = {c: smoke['estimate_seconds'][c] * scope['queries'][c] / 900 for c in active}
            for condition in active:
                run_condition(engine, progress, rows[:scope['queries'][condition]], condition, OUT, estimate, b_mode=scope.get('b_mode', 'reuse'))
            progress.stop.set()
            progress.update(state='inference_complete', stage='inference complete', eta_seconds=0, condition=None)
        except Blocked as blocked:
            progress.stop.set()
            info = dict(reason=blocked.reason, decision=blocked.decision, timestamp=stamp())
            write(OUT / 'metadata/BLOCKED', info)
            progress.update(state='blocked', stage='blocked', blocked=info, finished=True)
            event(OUT, 'blocked', **info)
            sys.exit(3)
        except Exception:
            progress.stop.set()
            progress.update(state='failed', stage='failed', error=traceback.format_exc())
            raise


if __name__ == '__main__':
    main()
