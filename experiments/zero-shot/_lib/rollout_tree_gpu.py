"""Single-prefill Qwen3-VL backend for rollout_tree. No inference decisions or GT.

Only a bounded text-KV bank and the final, partly filled prompt page are
private to a branch. All complete prompt pages are shared by FlashAttention
block tables. Every requested prefix is conditioned on its exact token IDs.
No cache or full-vocabulary distribution is serialized.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT.parent / "_shared/timelens"
sys.path[:0] = [str(SHARED / "runtime/timelens_deps"), str(SHARED / "vendor/TimeLens")]
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import torch
from flash_attn import flash_attn_with_kvcache
from transformers import AutoModelForImageTextToText, AutoProcessor
from transformers.modeling_utils import ALL_ATTENTION_FUNCTIONS

from adaptive_temporal_sampling import tensorhash
from probability_budget_inputs import processor_input, source_frames

MODEL = Path("/home/irteam/backbones/models/Qwen3-VL-8B-Instruct")
PAGE = 256  # flash_attn_with_kvcache page granularity in the installed build.
ATTENTION = "rollout_tree_shared_pages"


def _read(path):
    return json.loads(path.read_text())


def _verify_backbone():
    registry = _read(MODEL.parents[1] / "manifests/registry.json")
    entry = next(row for row in registry if row["name"] == MODEL.name)
    if entry["revision"] != "0c351dd01ed87e9c1b53cbc748cba10e6187ff3b":
        raise ValueError("Baseline Qwen3-VL model revision changed")
    for name, expected in entry["metadata_sha256"].items():
        if hashlib.sha256((MODEL / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Model component changed: {name}")
    index = _read(MODEL / "model.safetensors.index.json")
    shards = sorted(set(index["weight_map"].values()))
    if (len(shards) != entry["weight_files"] or
            sum((MODEL / fn).stat().st_size for fn in shards) != entry["weight_bytes_present"]):
        raise ValueError("Missing or changed weight shards")


@lru_cache(maxsize=1024)
def _native_splits(length, pages, kv_heads, sm_count):
    """Keep the same key reduction as an unpadded, one-row FA2 2.7.4 call.

    FlashAttention chooses the split count from the batch shape. With
    head_dim=128 its key tile is 128 positions. Single-token GQA schedules
    one work group per KV head, with two groups per SM. Recreate the first
    split yielding at least 85% of peak occupancy, then preserve its tiles
    per split even when the page table includes a partly empty last page.
    """
    blocks = math.ceil(length / 128)
    options = []
    previous = None
    for splits in range(1, min(128, 2 * sm_count, blocks) + 1):
        tiles = math.ceil(blocks / splits)
        if tiles == previous:
            continue
        waves = kv_heads * splits / (2 * sm_count)
        options.append((tiles, waves / math.ceil(waves)))
        previous = tiles
    peak = max(efficiency for tiles, efficiency in options)
    tiles = next(t for t, efficiency in options if efficiency >= .85 * peak)
    return min(128, math.ceil((PAGE // 128) * pages / tiles))


def _paged_attention(module, query, key, value, attention_mask, *, scaling, tree_step, **kwargs):
    """Transformers attention interface. Q/K are already normalized and rotated."""
    session, rows, width, ancestors, slots, lengths, tables, splits = tree_step
    layer = module.layer_idx
    bank = session.bank[layer]
    pages = session.pages[layer]
    suffix = pages[:, session.base_pages:session.base_pages + rows * width].view(
        2, rows, width * PAGE, *key.shape[1:2], key.shape[-1])
    start = session.offset
    pos = start + ancestors.shape[1]
    if pos > start:
        suffix[:, :, start:pos].copy_(bank[:, ancestors])
    suffix[0, :, pos].copy_(key[:, :, 0])
    suffix[1, :, pos].copy_(value[:, :, 0])
    bank[:, slots] = suffix[:, :, pos]
    # Each row contains only its own history and this one token. No future
    # token can be attended to, and no two rows write to a shared page.
    out = flash_attn_with_kvcache(
        query.transpose(1, 2), pages[0], pages[1], block_table=tables,
        cache_seqlens=lengths, softmax_scale=scaling, causal=False, num_splits=splits)
    return out, None


def _stable_decode_reductions(text):
    """Match native BF16 reduction order while batching attention and MLP.

    On this H200, cuBLAS selects different accumulation orders for the
    4096-wide attention projections and for MLPs larger than 16 rows. PyTorch
    also changes its mean reduction for multi-row RMSNorm. Keep those
    reductions at stable shapes, leaving all original prefill calls intact.
    """
    def linear(module, ordinary, chunk):
        def forward(x):
            if x.shape[0] <= chunk or text.config._attn_implementation != ATTENTION:
                return ordinary(x)
            if chunk == 1:
                return torch.stack([torch.nn.functional.linear(row, module.weight)
                                    for row in x.unbind(0)])
            return torch.cat([ordinary(part) for part in x.split(chunk)])
        return forward

    def norm(module, ordinary):
        def forward(x):
            if x.shape[0] == 1 or text.config._attn_implementation != ATTENTION:
                return ordinary(x)
            values = x.float()
            means = torch.stack([r.mean(-1, keepdim=True) for r in values.square().unbind(0)])
            scaled = values * torch.rsqrt(means + module.variance_epsilon)
            return module.weight * scaled.to(x.dtype)
        return forward

    for layer in text.layers:
        attn = layer.self_attn
        for projection in (attn.q_proj, attn.k_proj, attn.v_proj, attn.o_proj):
            if projection.bias is not None:
                raise ValueError("Unexpected attention projection bias")
            projection.forward = linear(projection, projection.forward, 1)
        for projection in (layer.mlp.gate_proj, layer.mlp.up_proj, layer.mlp.down_proj):
            projection.forward = linear(projection, projection.forward, 16)
        for rms in (layer.input_layernorm, layer.post_attention_layernorm):
            rms.forward = norm(rms, rms.forward)
    text.norm.forward = norm(text.norm, text.norm.forward)


class Engine:
    """One model per process. Pipeline one CPU prepare with the current GPU query."""

    def __init__(self):
        _verify_backbone()
        torch.set_num_threads(2)
        self.processor = AutoProcessor.from_pretrained(MODEL, local_files_only=True, do_resize=False)
        self.tokenizer = self.processor.tokenizer
        self.model = AutoModelForImageTextToText.from_pretrained(
            MODEL, local_files_only=True, dtype=torch.bfloat16,
            attn_implementation="flash_attention_2", device_map={"": "cuda:0"}).eval()
        ALL_ATTENTION_FUNCTIONS.register(ATTENTION, _paged_attention)
        _stable_decode_reductions(self.model.model.language_model)

    def prepare(self, sample_key, query):
        """Use the original RGB hashes, PTS and all four deterministic tensor hashes."""
        start = time.monotonic()
        prior, cache, frames = source_frames({"sample_key": sample_key})
        plan = cache["plans"]["2"]
        if not (prior["fps"] == 2 and prior["order"] == "video_query"
                and prior["sample_key"] == sample_key and prior["hw"] == cache["hw"]
                and prior["plan"] == plan and prior["uses_gt"] is False
                and prior["source_sha256"] == cache["source_sha256"]):
            raise ValueError(f"Frame plan or source mismatch for {sample_key}")
        cpu = processor_input(self.processor, frames, plan["frame_ids"], plan["source_pts"],
                              cache["source_fps"], cache["N"], query=query)
        hashes = {name: tensorhash(t) for name, t in cpu.items()}
        if hashes != prior["hashes"] or cpu.video_grid_thw[0].tolist() != prior["grid"]:
            raise ValueError(f"Deterministic input mismatch for {sample_key}")
        return cpu, dict(sample_key=sample_key, hashes=hashes, input_tokens=prior["input_tokens"],
                         prepare_seconds=time.monotonic() - start)

    def prefill(self, prepared):
        return Session(self.model, self.tokenizer, *prepared)


def _event():
    event = torch.cuda.Event(enable_timing=True)
    event.record()
    return event


def _elapsed(start):
    stop = _event()
    stop.synchronize()
    return start.elapsed_time(stop) / 1000


class Session:
    """One query. KV is entirely GPU-resident and released by close()."""

    @torch.inference_mode()
    def __init__(self, model, tokenizer, cpu, info):
        self.model, self.tokenizer, self.info = model, tokenizer, info
        self.text = model.model.language_model
        self.n = info["input_tokens"]
        cfg = self.text.config
        self.max_depth = cfg.max_position_embeddings - self.n
        if self.max_depth <= 0 or self.n != cpu.input_ids.shape[1]:
            raise ValueError(f"Context overflow or length mismatch at {self.n} tokens")
        self.prefixes = {}
        self.width = 0
        self.replay_tokens = self.calls = self.tokens = self.resets = self.max_batch_used = 0
        self.decode_seconds = self.smoke_seconds = 0.0
        torch.cuda.reset_peak_memory_stats()
        started = _event()
        # Do not mutate the caller's CPU object into a retained GPU video.
        gpu = {key: val.to("cuda") for key, val in cpu.items()}
        out = model(**gpu, use_cache=True, logits_to_keep=1)
        self.rope_start = model.model.rope_deltas + self.n
        self.root = out.logits[0, -1].float()
        self.cache = out.past_key_values
        del gpu, out
        self.base_pages, self.offset = divmod(self.n, PAGE)
        self.sm_count = torch.cuda.get_device_properties(0).multi_processor_count
        self.shape = (len(self.text.layers), 2)
        self.kv_shape = (cfg.num_key_value_heads, cfg.head_dim)
        self.token_bytes = math.prod(self.shape + self.kv_shape) * 2
        # Reserve room for the original prefill KV, activations, allocator
        # fragmentation and other GPU clients. Never reduce the video budget.
        free = torch.cuda.mem_get_info()[0] + torch.cuda.memory_reserved() - torch.cuda.memory_allocated()
        available = int(free * .70) // self.token_bytes - self.n
        self.capacity = min(65536, max(4096, available // 3))
        limit = int(os.environ.get("ROLLOUT_TREE_BATCH", "128"))
        self.batch_size = min(limit, (available - self.capacity) // (2 * PAGE))
        if self.batch_size < 1:
            raise torch.cuda.OutOfMemoryError("Insufficient VRAM for shared prompt and one decoder row")
        self.bank = torch.empty(*self.shape, self.capacity, *self.kv_shape, device="cuda", dtype=torch.bfloat16)
        self._allocate_pages(self.batch_size * 2)
        self.prefill_seconds = _elapsed(started)

    def _allocate_pages(self, tail_pages):
        self.pages = torch.empty(*self.shape, self.base_pages + tail_pages, PAGE, *self.kv_shape,
                                 dtype=torch.bfloat16, device="cuda")
        for i, layer in enumerate(self.cache.layers):
            for j, data in enumerate((layer.keys, layer.values)):
                prompt = self.pages[i, j].view(-1, *self.kv_shape)[:self.n]
                prompt.copy_(data[0].transpose(0, 1))
                # Native validation and page resizing read these same pages.
                setattr(layer, ("keys", "values")[j], prompt.transpose(0, 1).unsqueeze(0))
        self.tail_pages = tail_pages
        self.width = 0

    def _layout(self, width):
        """A row spans the shared pages followed by its private writable pages."""
        if width == self.width:
            return
        if width > self.tail_pages:
            del self.pages
            self._allocate_pages(width)
        max_rows = min(self.batch_size, self.tail_pages // width)
        self.width = width
        shared = torch.arange(self.base_pages, device="cuda", dtype=torch.int32).expand(max_rows, -1)
        private = torch.arange(self.base_pages, self.base_pages + max_rows * width,
                               device="cuda", dtype=torch.int32).view(max_rows, width)
        self.tables = torch.cat((shared, private), dim=1)
        if self.offset and max_rows > 1:
            # Only the unaligned end (<256 tokens) is copied. Its source lies
            # before any answer KV and is immutable even across width changes.
            tail = self.pages[:, :, self.base_pages:]
            tail[:, :, width:max_rows * width:width, :self.offset].copy_(tail[:, :, :1, :self.offset])

    def _forward(self, paths, ids, rows, depth, need_logits):
        """Replay or infer one layer of the prefix trie, one token per row."""
        nrows = len(rows)
        self.calls += 1
        self.tokens += nrows
        self.max_batch_used = max(self.max_batch_used, nrows)
        self.replay_tokens += 0 if need_logits else nrows
        slots = torch.tensor([ids[i][depth-1] for i in rows], device="cuda")
        ancestors = torch.tensor([ids[i][:depth-1] for i in rows], device="cuda", dtype=torch.long)
        lengths = torch.full((nrows,), self.n + depth, device="cuda", dtype=torch.int32)
        tokens = torch.tensor([[paths[i][depth-1]] for i in rows], device="cuda")
        splits = _native_splits(self.n + depth, self.tables.shape[1], self.kv_shape[0], self.sm_count)
        step = (self, nrows, self.width, ancestors, slots, lengths, self.tables[:nrows], splits)
        hidden = self.text.embed_tokens(tokens)
        positions = (self.rope_start + depth - 1).expand(3, nrows, 1)
        rotary = self.text.rotary_emb(hidden, positions)
        # Invoke the actual Qwen decoder blocks unchanged. Only their attention
        # interface differs from HF dynamic-cache replay.
        cfg = self.text.config
        previous = cfg._attn_implementation
        cfg._attn_implementation = ATTENTION
        try:
            for layer in self.text.layers:
                hidden = layer(hidden, attention_mask=None, position_embeddings=rotary, tree_step=step)
            if need_logits:
                return self.model.lm_head(self.text.norm(hidden))[:, 0].float()
        finally:
            cfg._attn_implementation = previous

    def _batch(self, paths):
        depth = len(paths[0])
        if depth < 1:
            return self.root.expand(len(paths), -1)
        if len(self.prefixes) + len(paths) * depth > self.capacity:
            self.prefixes.clear()
            self.resets += 1
        # Integer parent IDs preserve exact identity with linear memory even
        # for an unusually long answer. Shared ancestors are replayed once.
        ids, todo = [], {}
        for row, path in enumerate(paths):
            chain, parent = [], -1
            for j, token in enumerate(path, 1):
                edge = (parent, token)
                slot = self.prefixes.get(edge)
                if slot is None:
                    slot = self.prefixes[edge] = len(self.prefixes)
                    if j < depth:
                        todo.setdefault(j, []).append(row)
                chain.append(slot)
                parent = slot
            ids.append(chain)
        for j in sorted(todo):
            self._forward(paths, ids, todo[j], j, False)
        return self._forward(paths, ids, range(len(paths)), depth, True)

    def _logits(self, paths):
        depth = len(paths[0])
        if depth > self.max_depth or any(len(path) != depth for path in paths):
            raise ValueError(f"Expected equal depths within remaining context {self.max_depth}")
        if depth > self.capacity:
            # Beyond the pilot's 32,768-node limit, for later arbitrary replay.
            del self.bank
            self.prefixes.clear()
            self.capacity = depth
            self.bank = torch.empty(*self.shape, depth, *self.kv_shape, device="cuda", dtype=torch.bfloat16)
        self._layout(max(1, math.ceil((self.offset + depth) / PAGE)))
        chunk = min(self.tables.shape[0], self.capacity // max(1, depth))
        return torch.cat([self._batch(paths[i:i+chunk]) for i in range(0, len(paths), chunk)])

    @torch.inference_mode()
    def predict(self, paths):
        """Return descending top-30 token ID -> original T=1 softmax probability."""
        if not paths:
            return []
        paths = [tuple(p) for p in paths]
        unique = list(dict.fromkeys(paths))
        start = _event()
        probabilities = self._logits(unique).softmax(dim=-1)
        values, tokens = probabilities.topk(30, dim=-1, sorted=True)
        self.decode_seconds += _elapsed(start)
        result = {p: dict(zip(ids, probs)) for p, ids, probs in zip(unique, tokens.tolist(), values.tolist())}
        if any(not math.isfinite(max(row.values())) for row in result.values()):
            raise FloatingPointError(f"Nonfinite logits for {self.info['sample_key']}")
        return [result[p] for p in paths]

    def _native_reference(self, paths, anchor_size, *, batch):
        """Independent stock HF DynamicCache replay. Reuse the sole video prefill."""
        original = [(layer.keys, layer.values) for layer in self.cache.layers]
        native = []
        try:
            for group in ([paths] if batch else [[p] for p in paths]):
                size = len(group)
                if not native:
                    for layer, (k, v) in zip(self.cache.layers, original):
                        layer.keys = k.expand(size, -1, -1, -1)
                        layer.values = v.expand(size, -1, -1, -1)
                else:
                    self.cache.crop(self.n + anchor_size)
                for j in range(anchor_size if native else 0, len(group[0])):
                    result = self.model(
                        input_ids=torch.tensor([[p[j]] for p in group], device="cuda"),
                        past_key_values=self.cache, use_cache=True, logits_to_keep=1,
                        cache_position=torch.tensor([self.n + j], device="cuda"),
                        attention_mask=torch.ones((size, self.n + j + 1), dtype=torch.long, device="cuda"))
                    if j == len(group[0]) - 1:
                        native.append(result.logits[:, -1].float().softmax(-1))
        finally:
            for layer, (k, v) in zip(self.cache.layers, original):
                layer.keys, layer.values = k, v
        return torch.cat(native)

    @torch.inference_mode()
    def smoke(self):
        """Compare distinct branch histories against scalar and batched HF replay."""
        if self.tokens or self.smoke_seconds:
            raise RuntimeError("Run smoke only once, directly after prefill")
        started = _event()
        encode = lambda text: tuple(self.tokenizer.encode(text, add_special_tokens=False))
        anchor = encode("The event happens in ")
        paths = [anchor + encode(f"{i}.") for i in [1, 2, 3, 4]]
        if not all(len(p) == len(anchor) + 2 for p in paths):
            raise ValueError("Unexpected tokenization for decimal probe")
        native = self._native_reference(paths, len(anchor), batch=False)
        native_batch = self._native_reference(paths, len(anchor), batch=True)
        scalar = torch.cat([self._logits([p]).softmax(-1) for p in paths])
        self.prefixes.clear()
        batched = self._logits(paths).softmax(-1)
        reverse = self._logits(paths[::-1]).softmax(-1).flip(0)

        width = min(self.batch_size, 128)
        probes = [anchor + encode(f"{i:03d}.") for i in range(width)]
        selected = sorted({0, width // 3, width // 2, width - 1})
        self.prefixes.clear()
        control = torch.cat([self._logits([probes[i]]).softmax(-1) for i in selected])
        self.prefixes.clear()
        wide = self._logits(probes)[selected].softmax(-1)

        def compare(a, b):
            error = (a - b).abs()
            # Accept a tie only if the two top-1 sets actually intersect.
            common = ((a == a.amax(-1, keepdim=True)) & (b == b.amax(-1, keepdim=True))).any(-1)
            return dict(max_abs=float(error.max()), max_tv=float(error.sum(-1).max() / 2),
                        top1_agreement=int(common.sum()), rows=len(a))

        stats = dict(sample_key=self.info["sample_key"], verified_input_hashes=self.info["hashes"],
                     prefill_count=1, batch_capacity=self.batch_size, prompt_tokens=self.n,
                     shared_prompt_pages=self.base_pages, checked_paths=len(paths),
                     scalar_vs_hf=compare(scalar, native), batch_vs_hf=compare(batched, native),
                     batch_vs_hf_batch=compare(batched, native_batch),
                     hf_batch_vs_hf=compare(native_batch, native),
                     batch_vs_scalar=compare(batched, scalar), reordered=compare(batched, reverse),
                     wide_batch_rows=width, wide_vs_scalar=compare(wide, control))
        self.smoke_seconds = _elapsed(started)
        self.prefixes.clear()
        self.tokens = self.calls = self.max_batch_used = self.replay_tokens = self.resets = 0
        for name in ("scalar_vs_hf", "batch_vs_hf", "batch_vs_scalar", "reordered", "wide_vs_scalar"):
            limit = 1e-6 if name == "reordered" else .005
            if not (stats[name]["max_abs"] < limit and stats[name]["top1_agreement"] == stats[name]["rows"]):
                raise RuntimeError(f"Shared KV smoke check failed ({name}): {stats}")
        return dict(stats, passed=True, validation_gpu_seconds=self.smoke_seconds)

    def cost(self):
        return dict(gpu_seconds=self.prefill_seconds + self.decode_seconds,
                    prefill_gpu_seconds=self.prefill_seconds, decode_gpu_seconds=self.decode_seconds,
                    validation_gpu_seconds=self.smoke_seconds, input_tokens=self.n, prefill_count=1,
                    prepare_seconds=self.info["prepare_seconds"], forwards=self.calls,
                    decoder_inputs=self.tokens, replay_tokens=self.replay_tokens, kv_resets=self.resets,
                    batch_capacity=self.batch_size, max_actual_batch=self.max_batch_used,
                    peak_bytes=torch.cuda.max_memory_allocated())

    def close(self):
        self.prefixes.clear()
        self.bank = self.pages = self.cache = self.root = self.rope_start = self.tables = None

