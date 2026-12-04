"""CEW-CROSS-02: source-derived pillar centerline witnesses into CROSS-01 kernel.

Read-only, fail-closed. No fabricated centerline coordinates, no automatic
professional approval, global pixel-to-metre fit or canonical geometry write.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from math import hypot
from pathlib import Path

from experiments.cew_cal01.crossing_engine import (
    EXPECTED, EXPECTED_TICKS, SOURCE_SHA, _line_intersection,
    _hash, cross_axes_and_chains,
)
from experiments.cew_cal01.source_axis_witness import acquire_witnesses

# Source-identified pillar labels reviewed previously from original full sheets.
# These *labels* do not certify the geometric source witness and do not confer
# engineering authority. Geometric evidence is independently extracted anew.
ASSOCIATIONS={
 'SG-T01-01':('T01_P18','T01_P19'),
 'SG-T02-02':('T02_P31','T02_P32'),
 'SG-T02-01':('T02_P32','T02_P33'),
 'SG-T02-05':('T02_P9','T02_P1'),
}
MAX_SOURCE_TICK_RESIDUAL_PX=10.0


def _position(witness):
    if witness['axis_orientation']=='H':
        x=witness['observed_centerline_segment_px'][0]
        return [float(x),float(witness['observed_centerline_coordinate_px'])],[1.0,0.0]
    y=witness['observed_centerline_segment_px'][1]
    return [float(witness['observed_centerline_coordinate_px']),float(y)],[0.0,1.0]


def replay_with_source_witnesses(source_root:Path, *, base_input:dict, source_witnesses=None)->dict:
    if source_witnesses is None:
        source_witnesses=acquire_witnesses(source_root=source_root)
    if source_witnesses.get('source_pixel_sha256')!=SOURCE_SHA:raise ValueError('SOURCE_DIGEST_MISMATCH')
    if set(source_witnesses.get('witnesses',{}))!=set(k for pair in ASSOCIATIONS.values() for k in pair):
        raise ValueError('SOURCE_WITNESS_INVENTORY_DRIFT')
    # Full-raster hash is rechecked for each replay, no trust in a copied JSON field.
    checked=acquire_witnesses(source_root=source_root)
    if checked['witnesses']!=source_witnesses['witnesses']:
        raise ValueError('SOURCE_WITNESS_DRIFT')
    if checked['authority']['primary_anchor_count']!=0:raise ValueError('UNAUTHORIZED_METRIC_AUTHORITY')
    # Reuse exact qualified legacy contract for the pre-existing verified 8--4 relation.
    base=cross_axes_and_chains(base_input)
    if base['source_geometry_matched_count']!=1 or base['pending_geometry_count']!=4:
        raise ValueError('BASE_CONTRACT_DRIFT')
    rows={r['review_id']:r for r in base['relations']}
    for rid,keys in ASSOCIATIONS.items():
        ticks=EXPECTED_TICKS[rid]
        src,val,nums=EXPECTED[rid]
        source_witness_rows=[checked['witnesses'][k] for k in keys]
        if [x['source_id'] for x in source_witness_rows]!=[src,src]:
            raise ValueError('CROSS_SOURCE_AXIS_WITNESS')
        if [x['pillar_number'] for x in source_witness_rows]!=list(nums):
            raise ValueError('PILLAR_LABEL_PROVENANCE_DRIFT')
        # Dimension chain is finite: start/end are pad extensions of two observed
        # source ticks, not invented physical column geometry.
        t1,t2=ticks
        is_vertical=abs(t1[0]-t2[0])<abs(t1[1]-t2[1])
        if is_vertical:
            chain_start=[t1[0],min(t1[1],t2[1])-50]
            chain_end=[t2[0],max(t1[1],t2[1])+50]
        else:
            chain_start=[min(t1[0],t2[0])-50,t1[1]]
            chain_end=[max(t1[0],t2[0])+50,t2[1]]
        results=[]
        for w,tick in zip(source_witness_rows,ticks):
            point,direction=_position(w)
            crossing=_line_intersection(point,direction,chain_start,chain_end)
            if crossing is None:raise ValueError(f'AXIS_CHAIN_NO_PERPENDICULAR_CROSSING:{rid}')
            residual=round(hypot(crossing[0]-tick[0],crossing[1]-tick[1]),4)
            if residual>MAX_SOURCE_TICK_RESIDUAL_PX:
                raise ValueError(f'SOURCE_TICK_RESIDUAL_EXCEEDS_BUDGET:{rid}')
            extrapolation=hypot(crossing[0]-point[0],crossing[1]-point[1])
            results.append({'pillar_number':w['pillar_number'],
              'source_axis_point_px':point,'source_axis_direction':direction,
              'source_centerline_coordinate_px':w['observed_centerline_coordinate_px'],
              'section_bbox_source_px':w['section_bbox_source_px'],
              'crossing_px':[round(x,3) for x in crossing],
              'tick_px':tick,'tick_residual_px':residual,
              'extrapolation_length_px':round(extrapolation,2),
              'source_witness_key':w['key'],
              'source_roi_pixel_sha256':w['source_roi_pixel_sha256']})
        rows[rid]={**rows[rid],
          'status':'SOURCE_GEOMETRY_MATCH',
          'axis_crossing_evidence':results,
          'crossings_px':[v['crossing_px'] for v in results],
          'source_witness_status':'FROZEN_PIXEL_LINE_CANDIDATE_CONFIRMED_BY_BOUNDED_ROI',
          'direction_model':'SOURCE_ORTHOGONAL_LINE_APPROXIMATION',
          'review_priority':'ELEVATED_LONG_RANGE_EXTRAPOLATION' if max(v['extrapolation_length_px'] for v in results)>1000 else 'NORMAL_SOURCE_WITNESS_REVIEW',
          'professional_engineering_signoff':False,
          'primary_anchor_authorized':False,'eligible_for_metric_calibration':False,
          'canonical_geometry_authorized':False,
          'metric_scale_fit':False}
    result=copy.deepcopy(base)
    result['schema']='CEW_CROSS02_SOURCE_WITNESS_REPLAY_v1'
    result['tool_id']='cew.cross.source-axis-acquisition'
    result['workflow_stage']='SOURCE_AXIS_WITNESS_ACQUISITION_THEN_CROSSING'
    result['relations']=[rows[k] for k in sorted(rows)]
    result['source_geometry_matched_count']=sum(r['status']=='SOURCE_GEOMETRY_MATCH' for r in result['relations'])
    result['pending_geometry_count']=sum(r['status']=='PENDING_GEOMETRIC_AXIS_WITNESS' for r in result['relations'])
    result['source_witnesses']=checked
    result['source_tick_tolerance_px']=MAX_SOURCE_TICK_RESIDUAL_PX
    result['professional_review_status']='ALL_FIVE_PAIRS_AWAITING_EXPLICIT_PROFESSIONAL_SIGNOFF'
    result['semantic_limit']='NUMBERS_AND_SOURCE_PROJECTIONS_NOT_AUTHORITATIVE_ENGINEERING_MODEL'
    result['authority']=copy.deepcopy(base['authority'])
    result['result_digest']=_hash({k:v for k,v in result.items() if k!='result_digest'})
    return result


def main():
    parser=argparse.ArgumentParser(description='Read-only frozen-source column-axis acquisition and crossing replay')
    parser.add_argument('--source-root',required=True)
    parser.add_argument('--input',required=True)
    parser.add_argument('--output',required=True)
    a=parser.parse_args()
    body=json.loads(Path(a.input).read_text(encoding='utf-8'))
    replay=replay_with_source_witnesses(Path(a.source_root),base_input=body)
    Path(a.output).write_text(json.dumps(replay,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps({'matched':replay['source_geometry_matched_count'],
                      'pending':replay['pending_geometry_count'],
                      'authority':replay['authority'],'digest':replay['result_digest']}))

if __name__=='__main__':main()