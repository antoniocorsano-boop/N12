"""CEW-CROSS-01: deterministic axis/chain intersection tool for staged drawing analysis.

This component consumes explicit *source-witnessed* axes, chains and reviewed metric
relations. It computes crossings, never guesses missing pillar center coordinates,
never performs an affine fit and never grants canonical or engineering authority.
No external dependency is required for geometric computations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from math import hypot, isfinite
from pathlib import Path
from typing import Any, Mapping

TOOL_ID = 'cew.cross.intersections'
SOURCE_SHA = {
 'TAV-01S':'4f29df671e2f641315ad23a1e01ce3d5271b8a3aba8674c5aaae0269c02559a0',
 'TAV-02S':'8f8a66a3d158b2d6ee64d9f9d64c7fd63122fef528eab05d22babd8916b7b82c',
}
EXPECTED = {
 'SG-T01-01':('TAV-01S',4.05,(18,19)),
 'SG-T01-02':('TAV-01S',2.00,(8,4)),
 'SG-T02-01':('TAV-02S',4.95,(32,33)),
 'SG-T02-02':('TAV-02S',6.25,(31,32)),
 'SG-T02-05':('TAV-02S',5.60,(9,1)),
}
EXPECTED_TICKS = {
 'SG-T01-01':[[1024,5726],[1024,6686]],
 'SG-T01-02':[[6346,11837],[6875,11837]],
 'SG-T02-01':[[486,7806],[486,8976]],
 'SG-T02-02':[[486,6308],[486,7806]],
 'SG-T02-05':[[4828,3946],[6150,3946]],
}
EXCLUDED={'SG-T02-03':'BALCONY_PROJECTION_LENGTH', 'SG-T02-04':'BEAM_CROSS_SECTION_HEIGHT'}


def _hash(obj:Mapping[str,Any])->str:
    return 'sha256:'+hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def _pt(x:Any,field:str)->tuple[float,float]:
    if not isinstance(x,list) or len(x)!=2 or not all(type(v) in (float,int) and isfinite(v) for v in x):
        raise ValueError(f'INVALID_POINT:{field}')
    return float(x[0]),float(x[1])


def _cross(a:tuple[float,float],b:tuple[float,float])->float:
    return a[0]*b[1]-a[1]*b[0]


def _sub(a:tuple[float,float],b:tuple[float,float])->tuple[float,float]:
    return a[0]-b[0],a[1]-b[1]


def _line_intersection(axis_point,axis_direction,chain_point,chain_end):
    a=_pt(axis_point,'axis_point'); d=_pt(axis_direction,'axis_direction')
    b=_pt(chain_point,'chain_start'); e=_pt(chain_end,'chain_end');v=_sub(e,b)
    if hypot(*d)<0.0001 or hypot(*v)<0.0001: raise ValueError('DEGENERATE_LINE')
    denom=_cross(d,v)
    if abs(denom)/(hypot(*d)*hypot(*v))<0.95:
        return None  # non-perpendicular or parallel is NOT evidence
    t=_cross(_sub(b,a),v)/denom
    s=_cross(_sub(b,a),d)/denom
    if s < -1e-8 or s > 1+1e-8:
        return None  # not on the finite chain
    return (a[0]+t*d[0],a[1]+t*d[1])


def describe_tool()->dict[str,Any]:
    return {
      'tool_id':TOOL_ID,'version':'1.0.0','stage':'AXIS_CHAIN_CROSSING',
      'input_schema':'CEW_CROSS01_INPUT_v1','output_schema':'CEW_CROSS01_RESULT_v1',
      'invocation':'python -m experiments.cew_cal01.crossing_engine --input INPUT.json --output RESULT.json',
      'requires':['frozen_source_pixel_digest','human_reviewed_dimension','source_tick_coordinates',
                  'source_visual_pillar_id','source_witnessed_axis_point_and_direction'],
      'can_return':['SOURCE_GEOMETRY_MATCH','PENDING_GEOMETRIC_AXIS_WITNESS'],
      'forbids':['historic_affine_inference','canonical_geometry_write','unapproved_pillar_number_guess',
                 'automatic_metric_anchor_promotion','engineering_signoff'],
      'no_network':True,'pure_geometry_stdlib':True,
    }


def select_stage_tool(context:Mapping[str,Any])->dict[str,Any]:
    stage=context.get('stage')
    routing={'TICK_DISCOVERY':'experiments.cew_cal01.structural_grid_endpoint_binding',
             'AXIS_IDENTIFICATION':'experiments.cew_cal01.column_axis_binding',
             'AXIS_CHAIN_CROSSING':TOOL_ID,
             'HUMAN_REVIEW':'experiments.cew_cal01.professional_axis_review',
             'CHAIN_COHERENCE':'experiments.cew_cal01.independent_axis_qualification'}
    if stage=='OCR_VALUE_VALIDATION':
        return {'status':'NEEDS_QUALIFIED_OCR_COMPONENT','required_module':'experiments.cew_cal01.anchor_discovery',
                'metric_calibration_authorized':False}
    if stage not in routing:
        return {'status':'REJECTED_UNAUTHORIZED_STAGE','requested_stage':stage,'metric_calibration_authorized':False}
    prereq={'stage':stage}
    if stage=='AXIS_CHAIN_CROSSING':
        prereq['mandatory_evidence']=['source_digest','tick_pair','axis_center_and_direction','reviewed_value']
    return {'status':'ROUTED','tool_id':routing[stage],'preconditions':prereq,'metric_calibration_authorized':False}


def cross_axes_and_chains(payload:Mapping[str,Any])->dict[str,Any]:
    if payload.get('schema')!='CEW_CROSS01_INPUT_v1':raise ValueError('INPUT_SCHEMA_INVALID')
    if payload.get('stage')!='AXIS_CHAIN_CROSSING':raise ValueError('UNAUTHORIZED_STAGE')
    if payload.get('source_pixel_sha256')!=SOURCE_SHA:raise ValueError('SOURCE_DIGEST_MISMATCH')
    if payload.get('exclusions')!=EXCLUDED:raise ValueError('EXCLUSION_DRIFT')
    if payload.get('authority',{}).get('primary_anchor_count')!=0 or payload.get('authority',{}).get('canonical_geometry_authorized') is not False:
        raise ValueError('UNAUTHORIZED_METRIC_AUTHORITY')
    relations=payload.get('relations',[])
    byid={r.get('review_id'):r for r in relations}
    if len(relations)!=5 or set(byid)!=set(EXPECTED):raise ValueError('RELATION_INVENTORY_DRIFT')
    for rid,r in byid.items():
        source,val,nums=EXPECTED[rid]
        if r.get('source_id')!=source or r.get('value_m')!=val or r.get('pillar_numbers_in_tick_order')!=list(nums):
            raise ValueError(f'RELATION_PROVENANCE_DRIFT:{rid}')
        if r.get('source_tick_pair_px')!=EXPECTED_TICKS[rid]:raise ValueError('SOURCE_TICK_DRIFT')
        if r.get('human_value_state')!='PRIMARY_VISUAL_VALIDATED':raise ValueError('UNREVIEWED_METRIC_VALUE')
    axes=payload.get('axes',[]);chains=payload.get('chains',[])
    axis_byid={x.get('axis_id'):x for x in axes}
    chain_byid={x.get('chain_id'):x for x in chains}
    if len(axis_byid)!=len(axes) or len(chain_byid)!=len(chains):raise ValueError('DUPLICATE_WITNESS_ID')
    # Only verified source pillar center witnesses are admissible, never a tick copied and relabelled as a center.
    source_axis_identities={('TAV-01S',8):(6346,11255),('TAV-01S',4):(6875,7910)}
    for a in axes:
        source=a.get('source_id');pillar=a.get('pillar_number')
        if source not in SOURCE_SHA or a.get('source_pixel_sha256')!=SOURCE_SHA[source]:raise ValueError('SOURCE_DIGEST_MISMATCH')
        if not a.get('evidence_ref'):raise ValueError('MISSING_AXIS_EVIDENCE')
        if a.get('visual_identity_status')!='SOURCE_VISUAL_CORROBORATED':raise ValueError('UNATTESTED_AXIS_IDENTITY')
        p=_pt(a.get('axis_point_px'),'axis_point');d=_pt(a.get('direction'),'axis_direction')
        ref=source_axis_identities.get((source,pillar))
        if ref is None or tuple(p)!=ref:raise ValueError('PILLAR_LABEL_PROVENANCE_DRIFT')
        if hypot(*d)<0.1 or abs(d[0])>1e-9 or abs(d[1])<0.5:raise ValueError('AXIS_WITNESS_LINE_DRIFT')
    for chain in chains:
        src=chain.get('source_id');cid=chain.get('chain_id')
        if src not in SOURCE_SHA or chain.get('source_pixel_sha256')!=SOURCE_SHA[src]:raise ValueError('SOURCE_DIGEST_MISMATCH')
        if not chain.get('source_evidence_ref'):raise ValueError('MISSING_CHAIN_EVIDENCE')
        cp=_pt(chain.get('point_a_px'),'chain_point');ce=_pt(chain.get('point_b_px'),'chain_endpoint')
        if hypot(*_sub(cp,ce))<1e-6:raise ValueError('DEGENERATE_CHAIN')
        ticks=chain.get('ticks') or []
        if len(ticks)<2:raise ValueError('INSUFFICIENT_SOURCE_TICKS')
        if len({t.get('tick_id') for t in ticks})!=len(ticks):raise ValueError('DUPLICATE_TICK')
        for t in ticks:
            q=_pt(t.get('point_px'),'tick');cross_dist=abs(_cross(_sub(q,cp),_sub(ce,cp)))/hypot(*_sub(ce,cp))
            if cross_dist>2:raise ValueError('TICK_OUTSIDE_CHAIN_LINE')
    result=[]
    for rid in sorted(byid):
        r=byid[rid];src,val,nums=EXPECTED[rid];cid=r.get('chain_id')
        default={'review_id':rid,'source_id':src,'documented_value_m':val,
                 'pillar_numbers_in_tick_order':list(nums),
                 'source_tick_pair_px':r['source_tick_pair_px'],
                 'eligible_for_metric_calibration':False,'primary_anchor_authorized':False,
                 'canonical_geometry_authorized':False,'canonical_write_authorized':False}
        if cid is None:
            result.append({**default,'status':'PENDING_GEOMETRIC_AXIS_WITNESS',
                           'reason':'EXACT_COLUMN_AXIS_CENTER_DIRECTION_AND_CHAIN_WITNESSES_NOT_YET_AVAILABLE'})
            continue
        chain=chain_byid.get(cid)
        if chain is None or chain['source_id']!=src:raise ValueError('CHAIN_NOT_FOUND_OR_SOURCE_MISMATCH')
        tids=r.get('tick_ids')
        tick_byid={t['tick_id']:t for t in chain['ticks']}
        if not isinstance(tids,list) or len(tids)!=2 or any(t not in tick_byid for t in tids):raise ValueError('TICK_IDS_MISSING')
        target=[tick_byid[t]['point_px'] for t in tids]
        if target!=EXPECTED_TICKS[rid]:raise ValueError('SOURCE_TICK_DRIFT')
        matched=[];matched_axis=[]
        for number,tick in zip(nums,target):
            candidates=[a for a in axes if a['source_id']==src and a['pillar_number']==number]
            if len(candidates)!=1:raise ValueError('PILLAR_AXIS_WITNESS_MISSING_OR_AMBIGUOUS')
            a=candidates[0]
            point=_line_intersection(a['axis_point_px'],a['direction'],chain['point_a_px'],chain['point_b_px'])
            if point is None or hypot(point[0]-tick[0],point[1]-tick[1])>float(payload.get('tick_snap_tolerance_px',6)):
                raise ValueError('AXIS_CHAIN_CROSSING_MISMATCH')
            matched.append([round(v,5) for v in point]);matched_axis.append(a['axis_id'])
        result.append({**default,'status':'SOURCE_GEOMETRY_MATCH','chain_id':cid,
                       'axis_ids':matched_axis,'tick_ids':tids,'crossings_px':matched,
                       'method':'INFINITE_AXIS_PROJECTION_ON_FINITE_DIMENSION_CHAIN_WITH_TICK_SNAP',
                       'metric_scale_fit':False,'professional_engineering_signoff':False})
    payload_out={
      'schema':'CEW_CROSS01_RESULT_v1','tool_id':TOOL_ID,'stage':'AXIS_CHAIN_CROSSING',
      'source_pixel_sha256':SOURCE_SHA,'reviewed_relation_count':len(result),
      'source_geometry_matched_count':sum(x['status']=='SOURCE_GEOMETRY_MATCH' for x in result),
      'pending_geometry_count':sum(x['status']=='PENDING_GEOMETRIC_AXIS_WITNESS' for x in result),
      'relations':result,'exclusions':EXCLUDED,
      'authority':{'primary_anchor_count':0,'metric_calibration_authorized':False,
                   'canonical_geometry_authorized':False,'canonical_write_authorized':False,
                   'engineering_authority_effect':'NONE','m0g_authorized':False},
      'next_stage':'SOURCE_WITNESS_ACQUISITION_THEN_INDEPENDENT_PROFESSIONAL_REVIEW',
      'purpose':'Geometry detection only; not a new signoff or a structural analysis.',
    }
    payload_out['result_digest']=_hash(payload_out)
    return payload_out


def verify_frozen_raster(path:Path, source_id:str)->str:
    import cv2
    img=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if img is None or source_id not in SOURCE_SHA:raise ValueError('SOURCE_RASTER_MISSING')
    h,w=img.shape
    sha=hashlib.sha256(f'{w}x{h}|GRAY|'.encode('ascii')+img.tobytes()).hexdigest()
    if sha!=SOURCE_SHA[source_id]:raise ValueError('FROZEN_RASTER_PIXEL_SHA_DRIFT')
    return sha


def main()->int:
    p=argparse.ArgumentParser(description='CEW CROSS tool, purely geometric, source bound')
    p.add_argument('--input',required=True);p.add_argument('--output',required=True)
    p.add_argument('--source-root',default=None,help='Optional exact frozen raster verification')
    args=p.parse_args()
    body=json.loads(Path(args.input).read_text(encoding='utf-8'))
    if args.source_root:
        for src in SOURCE_SHA:verify_frozen_raster(Path(args.source_root)/f'{src}-primary-300dpi.png',src)
    result=cross_axes_and_chains(body)
    path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'matched':result['source_geometry_matched_count'],'pending':result['pending_geometry_count'],'digest':result['result_digest']}))
    return 0

if __name__=='__main__':raise SystemExit(main())