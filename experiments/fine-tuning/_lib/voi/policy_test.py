"""Run with `source env.sh; CUDA_VISIBLE_DEVICES='' "$PY" -B -m voi.policy_test`.

Uses the installed Qwen3-VL architecture at tiny scale with random weights.
Compares both values and gradients with independent dense full-vocabulary
teacher forcing on each list and real synthetic video pixels.
"""
from pathlib import Path

import torch
from transformers import AutoTokenizer
from transformers.models.qwen3_vl.configuration_qwen3_vl import Qwen3VLConfig
from transformers.models.qwen3_vl.modeling_qwen3_vl import Qwen3VLForConditionalGeneration
from .policy import sample, log_probs, grammar, _tokens


def reference(model,tok,x,duration,k,r):
    width,last = grammar(duration)
    assert len(r['ticks']) == k
    assert tok.encode(r['text'],add_special_tokens=False) == r['ids']
    ids = torch.cat((x['input_ids'],torch.tensor([r['ids'][:-1]],dtype=torch.long)),1)
    kw = dict(x,input_ids=ids,attention_mask=torch.ones_like(ids))
    logits = model(**kw,use_cache=False).logits[0,x['input_ids'].shape[1]-1:]
    choices = _tokens(tok)
    digit_prefix = ''
    scores = []
    for c,z in zip(r['text'],logits):
        if c==',':
            digit_prefix = ''
            continue
        allowed = [choices[j] for j in range(10)
                   if int((digit_prefix+str(j)).ljust(width,'0')) <= last]
        scores.append(z[allowed].log_softmax(-1)[int(c)])
        digit_prefix += c
    return torch.stack(scores).sum()


def main():
    torch.set_num_threads(1)
    torch.manual_seed(42)
    cfg=Qwen3VLConfig(
        text_config=dict(vocab_size=128,hidden_size=32,intermediate_size=96,num_hidden_layers=3,
                         num_attention_heads=4,num_key_value_heads=2,head_dim=8,
                         rope_scaling=dict(rope_type="default",mrope_section=[2,1,1])),
        vision_config=dict(depth=2,hidden_size=32,intermediate_size=64,num_heads=4,
                           patch_size=2,spatial_merge_size=2,temporal_patch_size=2,
                           out_hidden_size=32,num_position_embeddings=16,deepstack_visual_indexes=[0]),
        video_token_id=99,image_token_id=98,vision_start_token_id=97,vision_end_token_id=96,
        attn_implementation='sdpa')
    m = Qwen3VLForConditionalGeneration(cfg).eval().requires_grad_(False)
    params=[getattr(layer.self_attn,name).weight.requires_grad_()
            for layer in m.model.language_model.layers for name in ('q_proj','v_proj')]
    tok=AutoTokenizer.from_pretrained('/home/irteam/backbones/models/Qwen3-VL-8B-Instruct',local_files_only=True)
    ids=torch.tensor([[1,97,99,99,99,99,96,7,97,99,99,99,99,96,2,3,4,5]])
    x=dict(input_ids=ids,attention_mask=torch.ones_like(ids),video_grid_thw=torch.tensor([[2,4,4]]),
           pixel_values_videos=torch.randn(32,3*2*2*2))
    for duration,k in [(12.34,6),(0.7,1),(9.99,4),(40.,20)]:
        rows=sample(m,tok,x,duration,k,seed=42)
        assert rows==sample(m,tok,x,duration,k,seed=42)
        assert len(rows)==4
        if k>1:
            assert len(set(r['text'] for r in rows))==4
        logp=log_probs(m,tok,x,duration,k,rows)
        ref=torch.stack([reference(m,tok,x,duration,k,r) for r in rows])
        torch.testing.assert_close(logp,ref,atol=2e-5,rtol=1e-6)
        adv=torch.tensor([.7,1.2,-.4,-1.5])
        grads=torch.autograd.grad(-(adv*logp).mean(),params)
        gold=torch.autograd.grad(-(adv*ref).mean(),params)
        for a,b in zip(grads,gold):
            torch.testing.assert_close(a,b,atol=1e-5,rtol=5e-5)
        for r in rows:
            assert r['replay_max_abs']<1e-4
            assert abs(sum(r['token_logp'])-r['logp'])<1e-5
        greedy=sample(m,tok,x,duration,k,seed=42,greedy=True)
        assert len(greedy)==1 and greedy==sample(m,tok,x,duration,k,seed=9,greedy=True)
        print('CPU dense reference matched',duration,k,'max_grad_err',max(float((a-b).abs().max()) for a,b in zip(grads,gold)))
    check_bounds()


def check_bounds():
    import json
    root = Path(__file__).resolve().parents[2]/'artifacts/common/charades_timelens'
    split = json.loads((root/'split_manifest.json').read_text())
    n = 0
    for scope in ('train','val','test'):
        for s in split[scope]:
            p=json.loads((root/'plans'/(s['sample_key']+'.json')).read_text())
            assert grammar(s['D'])[1]==10*p['end_units']//p['units_per_second']
            n+=1
    print('tick bounds verified',n)


if __name__=='__main__':
    main()
