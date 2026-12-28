"""One true Qwen image per turn, from the full measured presentation clock.

The initial 2 FPS video is prepared elsewhere. No query text, previous frame
inventory, labels, scores, or policy output other than the requested second is
used here. Each Grid cell is independently matched to its nearest eligible PTS
before resolving collisions. Never search farther to fill a duplicate cell.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import OrderedDict, Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import math
import os
from pathlib import Path
from threading import Lock, get_ident

import av
from PIL import Image
import numpy as np

from provenance import sha

GRAY = 128
GUTTER = 8
HALF = Fraction(1, 2)
LAYOUT = {
    'Single': 'The new image shows the single frame closest to the requested time. Ignore gray padding or an empty image.',
    'Grid': 'The new image is a 3 by 3 grid in chronological order from top left to bottom right. The center is the frame closest to the requested time. Surrounding cells sample the half second before and after it at 0.125-second intervals. Distinguish the center from earlier or later cells. Ignore empty gray cells and gray padding.',
}


def _require(test, label):
    if not test:
        raise ValueError('Image observation: ' + label)


def _request(t):
    if t is None or isinstance(t, bool):
        return None
    try:
        number = float(t)
        if not math.isfinite(number):
            return None
        return Fraction(str(number))
    except (TypeError, ValueError, OverflowError):
        return None


def _geometry(plan, arm):
    _require(arm in LAYOUT, 'arm must be Single or Grid')
    h, w = [2 * int(v) for v in plan['hw']]
    _require(h % 32 == w % 32 == 0, 'not a Qwen3-VL 32-pixel grid')
    rows = 3 if arm == 'Grid' else 1
    def bounds(i, extent):
        # Divide the remainder across columns/rows without resizing the canvas.
        space = extent - (rows - 1) * GUTTER
        return (i * space // rows + i * GUTTER, (i + 1) * space // rows + i * GUTTER)
    boxes = []
    for y in range(rows):
        y0, y1 = bounds(y, h)
        for x in range(rows):
            x0, x1 = bounds(x, w)
            boxes.append([x0, y0, x1, y1])
    return [h, w], boxes


def _fit(box, source_hw):
    x, y, xmax, ymax = box
    h, w = source_hw
    scale = min((xmax-x) / w, (ymax-y) / h)
    a, b = max(1, round(w * scale)), max(1, round(h * scale))
    x += (xmax-x-a)//2
    y += (ymax-y-b)//2
    return [x, y, x+a, y+b]


def select(plan, t, arm):
    """Choose discrete source frame IDs using exact time-base comparisons."""
    hw, boxes = _geometry(plan, arm)
    clock, rate, end = (plan[k] for k in ('pts_units','units_per_second','end_units'))
    center, request = len(boxes)//2, _request(t)
    if request is not None:
        low = bisect_left(clock, (request-HALF)*rate)
        high = bisect_right(clock, (request+HALF)*rate)
    cells = []
    for j, box in enumerate(boxes):
        target = request + Fraction(j-center, 8) if request is not None else None
        frame = None
        reason = None
        if target is None:
            reason = 'invalid'
        elif not 0 <= target*rate <= end:
            reason = 'outside_video'
        elif low == high:
            reason = 'no_pts_in_window'
        else:
            goal = target*rate
            p = bisect_left(clock, goal, low, high)
            frame = min((i for i in (p-1,p) if low<=i<high),
                        key=lambda i:(abs(clock[i]-goal),i))
        cells.append(dict(target=float(target) if target is not None else None,
                          frame_id=frame, pts=None, box=box, padded_box=None,
                          reason=reason, blank=True))
    used = set()
    for j in sorted(range(len(cells)), key=lambda z:(abs(z-center), z)):
        cell = cells[j]
        i = cell['frame_id']
        if i is None:
            continue
        if i in used:
            cell.update(frame_id=None, reason='duplicate')
            continue
        used.add(i)
        cell.update(pts=clock[i]/rate, padded_box=_fit(cell['box'],plan['source_hw']), blank=False)
    ids = [c['frame_id'] for c in cells if not c['blank']]
    _require(ids == sorted(used), 'non-monotone source identities')
    original = cells[center]
    return dict(arm=arm, hw=hw, seconds=float(request) if request is not None else None,
                in_range=bool(request is not None and 0<=request*rate<=end),
                frame_ids=ids, source_pts=[clock[i]/rate for i in ids],
                cells=cells, center_frame_id=original['frame_id'],center_pts=original['pts'],
                source_hw=list(plan['source_hw']), gutter=GUTTER if arm=='Grid' else 0,
                image_grid_thw=[1,hw[0]//16,hw[1]//16],
                visual_tokens=hw[0]*hw[1]//1024)


@lru_cache(maxsize=2048)
def _check_source(path, expected, signature):
    _require(sha(path)==expected, 'source SHA256 mismatch')


def _frame_batch(plan, ids):
    """Sparse native resolution decode. Verify every decoded frame's actual PTS.

    Seek to a keyframe at or before the first required PTS. If a decoder cannot
    seek accurately for a particular file, retry the exact IDs from the start.
    Never substitute an adjacent image or a resized video tensor.
    """
    if not ids:
        return {}
    filename=plan['video_path']
    num, den=plan['time_base']
    first=plan['first_pts_ticks']
    wants = {plan['pts_units'][i]:i for i in ids}
    with av.open(filename) as container:
        stream=container.streams.video[0]
        _require(stream.time_base==Fraction(num,den) and den==plan['units_per_second'],'clock changed')
        stream.thread_count=2
        stream.thread_type='SLICE'
        for seek_pts in (min(wants)//num + first, first):
            container.seek(seek_pts, stream=stream, backward=True, any_frame=False)
            found={}
            for f in container.decode(stream):
                if f.pts is None:
                    continue
                units=(f.pts-first)*num
                if units>max(wants):
                    break
                if units not in wants:
                    continue
                _require(f.time_base==stream.time_base and [f.height,f.width]==plan['source_hw'],'decoded clock or dimensions changed')
                found[wants[units]]=f.to_image()
                if len(found)==len(wants):
                    return found
    raise ValueError(f"Cannot decode exact frame IDs {sorted(set(ids)-found.keys())} for {filename}")


def _check_plan(sample,plan):
    for field in ('sample_key','video_id','video_path','source_sha256'):
        _require(sample[field]==plan[field],'wrong source '+field)
    path=Path(plan['video_path'])
    st=path.stat()
    _check_source(path,plan['source_sha256'],(st.st_ino,st.st_size,st.st_mtime_ns))


class ObservationPool:
    """A CPU worker pool with bounded source-frame and processed-image LRUs."""
    def __init__(self,processor,run=None,workers=4,frame_cache_mib=512,image_cache=64):
        if run is None:
            from .core import RUN
            run=RUN
        self.run=Path(run)
        self.processor=processor.image_processor
        _require((self.processor.patch_size,self.processor.merge_size)==(16,2),'unexpected image processor')
        self.executor=ThreadPoolExecutor(max_workers=workers,thread_name_prefix='observe')
        self.frames=OrderedDict()
        self.tensors=OrderedDict()
        self.frame_bytes=0
        self.max_bytes=frame_cache_mib*1024**2
        self.max_tensors=image_cache
        self.lock=Lock()
        self.guards=[Lock() for _ in range(257)]
        self.stats=Counter()

    def close(self):
        self.executor.shutdown(wait=True)
        with self.lock:
            self.frames.clear()
            self.tensors.clear()
            self.frame_bytes=0

    def submit(self,sample,plan,t,arm):
        return self.executor.submit(self.process,sample,plan,t,arm)

    def _source(self,plan,ids):
        prefix=plan['source_sha256']
        rgb={}
        with self.lock:
            for i in ids:
                k=(prefix,i)
                if k in self.frames:
                    self.frames.move_to_end(k)
                    rgb[i]=self.frames[k]
            self.stats['source_hits']+=len(rgb)
        fresh=_frame_batch(plan,[i for i in ids if i not in rgb])
        with self.lock:
            self.stats['source_decoded']+=len(fresh)
            for i,frame in fresh.items():
                key=(prefix,i)
                if key not in self.frames:
                    self.frames[key]=frame
                    self.frame_bytes+=frame.width*frame.height*3
                while self.frames and self.frame_bytes>self.max_bytes:
                    _,old=self.frames.popitem(last=False)
                    self.frame_bytes-=old.width*old.height*3
        rgb.update(fresh)
        return rgb

    def _compose(self,plan,meta):
        rgb=self._source(plan,meta['frame_ids'])
        h,w=meta['hw']
        canvas=Image.new('RGB',(w,h),(GRAY,GRAY,GRAY))
        for cell in meta['cells']:
            if cell['blank']:
                continue
            x,y,xmax,ymax=cell['padded_box']
            frame=rgb[cell['frame_id']]
            tile=frame.resize((xmax-x,ymax-y),Image.Resampling.BICUBIC)
            canvas.paste(tile,(x,y))
        buf=BytesIO()
        canvas.save(buf,format='PNG',compress_level=1)
        blob=buf.getvalue()
        key=sha256(blob).hexdigest()
        rel=f'media/observations/{key[:2]}/{key}.png'
        path=self.run/rel
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            tmp=path.with_suffix(f'.{os.getpid()}.{get_ident()}.tmp')
            try:
                tmp.write_bytes(blob)
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        else:
            _require(sha(path)==key,'stored PNG changed')
        meta.update(image=rel,images=[rel],image_sha256=key)
        return canvas

    def prepare(self,sample,plan,t,arm):
        _check_plan(sample,plan)
        meta=select(plan,t,arm)
        return meta,self._compose(plan,meta)

    def process(self,sample,plan,t,arm):
        _check_plan(sample,plan)
        meta=select(plan,t,arm)
        cachekey=(plan['source_sha256'],arm,tuple(meta['hw']),tuple(c['frame_id'] for c in meta['cells']))
        with self.guards[hash(cachekey)%len(self.guards)]:
            with self.lock:
                self.stats['requests']+=1
                if cachekey in self.tensors:
                    self.tensors.move_to_end(cachekey)
                    info,cpu=self.tensors[cachekey]
                    self.stats['image_hits']+=1
                    return dict(meta,**info),cpu
            canvas=self._compose(plan,meta)
            # Exactly one PIL RGB input. The official processor owns patch packing.
            out=self.processor(images=[canvas],do_resize=False,return_tensors='pt')
            cpu={k:out[k] for k in ('pixel_values','image_grid_thw')}
            grid=cpu['image_grid_thw']
            _require(grid.tolist()==[meta['image_grid_thw']],'unexpected image_grid_thw')
            _require(cpu['pixel_values'].device.type=='cpu' and cpu['pixel_values'].shape[0]==meta['visual_tokens']*4,
                     'processor patch count mismatch')
            with self.lock:
                self.tensors[cachekey]=({k:meta[k] for k in ('image','images','image_sha256')},cpu)
                while len(self.tensors)>self.max_tensors:
                    self.tensors.popitem(last=False)
            return meta,cpu


def verify_observation(meta,plan,pil=None):
    """Independent brute-force clock and RGB mask audit, suitable for smoke runs."""
    request=_request(meta['seconds'])
    cells=meta['cells']
    expected=select(plan,meta['seconds'],meta['arm'])
    for field,v in expected.items():
        _require(meta[field]==v,'invalid '+field)
    ctr=len(cells)//2
    rate=plan['units_per_second']
    if request is not None:
        allowed=[(i,k) for i,k in enumerate(plan['pts_units']) if abs(k-request*rate)<=HALF*rate]
        used=set()
        for j in sorted(range(len(cells)),key=lambda j:(abs(j-ctr),j)):
            target=(request+Fraction(j-ctr,8))*rate
            fid=None
            if 0<=target<=plan['end_units'] and allowed:
                nearest=min(allowed,key=lambda ik:(abs(ik[1]-target),ik[0]))[0]
                if nearest not in used:
                    fid=nearest
                    used.add(fid)
            _require(cells[j]['frame_id']==fid, 'nearest PTS mismatch')
    for field in ('center_frame_id','center_pts'):
        _require(meta[field]==select(plan,meta['seconds'],'Single')[field], 'grid center differs from Single')
    if pil is not None:
        a=np.asarray(pil)
        _require(a.shape==(*meta['hw'],3),'PNG dimensions')
        occupied=np.zeros(a.shape[:2],dtype=bool)
        for cell in cells:
            if not cell['blank']:
                x,y,u,v=cell['padded_box']
                occupied[y:v,x:u]=True
                h,w=plan['source_hw']
                _require(abs((u-x)*h-(v-y)*w)<=max(w,h),'distorted aspect ratio')
        _require(bool((a[~occupied]==GRAY).all()),'gray margins or missing-cell fill')
        if len(cells)==9:
            for i,c in enumerate(cells):
                if i%3:
                    _require(c['box'][0]-cells[i-1]['box'][2]==8,'column gap')
                if i>=3:
                    _require(c['box'][1]-cells[i-3]['box'][3]==8,'row gap')
    return True
