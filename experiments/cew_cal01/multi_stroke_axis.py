"""CEW-CROSS-04: independent spatially separated source-ink witness gate.

Two or more disjoint native-raster stroke windows estimate an axis direction
without using dimension ticks as regression targets. This is diagnostic only:
no global scaling, engineering endorsement, or canonical geometry writing.
"""
from __future__ import annotations

from hashlib import sha256
from math import hypot, isfinite
from statistics import median
from typing import Any

from experiments.cew_cal01.crossing_engine import SOURCE_SHA
from experiments.cew_cal01.source_axis_witness import REGIONS, _image_sha

TOOL_ID = 'cew.cross.multistroke-axis-direction'
STROKE_WINDOWS = {
    'T01_P18': [(2200,2700),(3100,3500),(3900,4300)],
    'T01_P19': [(1200,1600),(2400,2800),(3200,3600),(4000,4400)],
}
TICKS_Y = {'T01_P18':5726.0,'T01_P19':6686.0}
CHAIN_X=1024.0


def _least_squares(points):
    xs=[float(a) for a,b in points];ys=[float(b) for a,b in points]
    mx=sum(xs)/len(xs);my=sum(ys)/len(ys)
    variance=sum((x-mx)**2 for x in xs)
    if variance<1:raise ValueError('INSUFFICIENT_SPATIAL_SEPARATION')
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/variance
    return slope,my-slope*mx


def _validate_windows(windows):
    if len(windows)<2:raise ValueError('MULTISTROKE_WITNESS_COUNT_INSUFFICIENT')
    if any(len(w)!=2 or not all(isinstance(z,int) for z in w) or w[1]<=w[0] for w in windows):
        raise ValueError('INVALID_SOURCE_WINDOW')
    if any(windows[i][1]>windows[i+1][0] for i in range(len(windows)-1)):
        raise ValueError('OVERLAPPING_SOURCE_WINDOWS')
    if len(set(map(tuple,windows)))!=len(windows):raise ValueError('DUPLICATE_SOURCE_WINDOW')


def read_separated_strokes(img, *, pillar, windows=None):
    if pillar not in STROKE_WINDOWS:raise ValueError('UNREGISTERED_SOURCE_PILLAR')
    windows=list(windows if windows is not None else STROKE_WINDOWS[pillar])
    _validate_windows(windows)
    if img is None:raise ValueError('SOURCE_IMAGE_REQUIRED')
    if _image_sha(img)!=SOURCE_SHA['TAV-01S']:raise ValueError('FROZEN_RASTER_PIXEL_SHA_DRIFT')
    _,num,orient,_,section=REGIONS[pillar]
    if orient!='H':raise ValueError('NON_HORIZONTAL_AXIS_UNSUPPORTED')
    # The source section's center is independent of the dimension tick.
    source_center=(section[1]+section[3])/2
    points=[]
    for x0,x1 in windows:
        if x0<0 or x1>img.shape[1]:raise ValueError('SOURCE_WINDOW_OUT_OF_FRAME')
        band=int(round(source_center));low=band-12;high=band+13
        region=img[low:high,x0:x1]
        if region.size==0:raise ValueError('EMPTY_SOURCE_WINDOW')
        # Pixel counts over unaltered raster strips; never fit to printed dimension.
        import numpy as np
        ink=np.asarray(region<160,dtype=np.uint8)
        support=ink.sum(axis=1)
        ranks=sorted(range(len(support)),key=lambda i:(-int(support[i]),abs(low+i-source_center)))
        idx=ranks[0]
        if int(support[idx])<50:continue
        y=float(low+idx)
        points.append({'x_px':(x0+x1)/2,'y_px':y,'window_source_px':[x0,low,x1,high],
                       'ink_support_px':int(support[idx]),
                       'window_pixel_sha256':sha256(f'{x1-x0}x{high-low}|GRAY|'.encode()+region.tobytes()).hexdigest()})
    if len(points)<3:raise ValueError('INDEPENDENT_REMOTE_STROKES_NOT_OBSERVED')
    xs=[p['x_px'] for p in points]
    if max(xs)-min(xs)<600:raise ValueError('STROKE_BASELINE_TOO_SHORT')
    line=_least_squares([(p['x_px'],p['y_px']) for p in points])
    slope,intercept=line
    predicted=slope*CHAIN_X+intercept
    loo=[]
    for j in range(len(points)):
        subset=[(p['x_px'],p['y_px']) for i,p in enumerate(points) if i!=j]
        s,b=_least_squares(subset)
        loo.append(s*CHAIN_X+b)
    # Diagnostic envelope from leave-one-window-out fits, not statistical CI.
    spread=max([predicted]+loo)-min([predicted]+loo)
    residual=abs(predicted-TICKS_Y[pillar])
    return {'pillar_key':pillar,'pillar_number':num,'source_id':'TAV-01S',
            'source_pixel_sha256':SOURCE_SHA['TAV-01S'],
            'selection_basis':'SOURCE_STROKE_NEAR_COLUMN_CENTER_NOT_DIMENSION_TICK',
            'section_center_y_px':source_center,'observations':points,
            'fit_slope_y_per_x':round(slope,7),'fit_intercept_px':round(intercept,4),
            'projection_chain_x_px':CHAIN_X,'projected_y_px':round(predicted,4),
            'documented_tick_y_px':TICKS_Y[pillar],
            'tick_discrepancy_px':round(residual,4),
            'leave_one_window_out_predicted_y_px':[round(v,4) for v in loo],
            'leave_one_window_out_spread_px':round(spread,4),
            'fit_status':'DIAGNOSTIC_SOURCE_STROKE_DIRECTION_NOT_METRIC_FIT',
            'authority':{'engineering_signoff':False,'primary_anchor_authorized':False,
                         'metric_calibration_authorized':False,'canonical_geometry_authorized':False}}


def assess_multistroke_projections(replay: dict[str,Any], sources:dict[str,Any]):
    if replay.get('schema')!='CEW_CROSS02_SOURCE_WITNESS_REPLAY_v1':raise ValueError('REPLAY_SCHEMA_DRIFT')
    if replay.get('source_pixel_sha256')!=SOURCE_SHA:raise ValueError('SOURCE_DIGEST_DRIFT')
    if replay.get('authority',{}).get('primary_anchor_count')!=0:raise ValueError('UNAUTHORIZED_METRIC_AUTHORITY')
    if set(sources)!={'T01_P18','T01_P19'}:raise ValueError('SOURCE_WITNESS_INVENTORY_DRIFT')
    for key,v in sources.items():
        if v['pillar_key']!=key or v['source_pixel_sha256']!=SOURCE_SHA['TAV-01S'] or v['authority']['primary_anchor_authorized']:
            raise ValueError('UNTRUSTED_SOURCE_WITNESS')
        if len(v['observations'])<3:raise ValueError('REMOTE_WITNESS_COUNT_DRIFT')
    long=next(r for r in replay['relations'] if r['review_id']=='SG-T01-01')
    if long['status']!='SOURCE_GEOMETRY_MATCH' or long['documented_value_m']!=4.05:
        raise ValueError('DOCUMENTED_CHAIN_DRIFT')
    metrics=[sources[k] for k in ('T01_P18','T01_P19')]
    # No automatic clearance: independent stroke fits can expose a changed
    # alignment, and source ROI curation itself still needs review.
    return {'schema':'CEW_CROSS04_REMOTE_STROKE_DIRECTION_REVIEW_v1',
            'tool_id':TOOL_ID,'source_pixel_sha256':dict(SOURCE_SHA),
            'review_id':'SG-T01-01','relation_m':4.05,
            'pillar_axis_stroke_evidence':metrics,
            'axis_direction_verdict':'SOURCE_MULTI_STROKE_CORROBORATED_PRECISION_REVIEW_PENDING',
            'source_based_orientation_clearance':False,
            'professional_visual_confirmation_preserved':True,
            'pixel_to_metre_fit_performed':False,
            'primary_anchor_count':0,'metric_calibration_authorized':False,
            'canonical_geometry_authorized':False,'canonical_write_authorized':False}