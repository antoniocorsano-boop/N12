"""Versioned correction of a narrow-crop axis interpretation, never a metric fit.

This component uses the original frozen raster's attested wide crop and the
immutable independent-source v1 verdict. It adds one newly observed column axis
identity without rewriting historical receipts or relaxing authority gates.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping

_EXACT_SOURCE_SHA = '4f29df671e2f641315ad23a1e01ce3d5271b8a3aba8674c5aaae0269c02559a0'
_REGION_SHA = {
    'full_sheet_continuity': 'c1379a8d9ed802632399f4778ea88bb54d945cd2f39e1327872bfe1096c06bb2',
    'pillar_4': 'ad3c80675dceb07e413e1f87ff47f2bd93f84f811aeaec6dc2d170d262a350a7',
    'pillar_8': '048a4714cc31eab03dbd6bb957351ed1044624311f85a7b583eb03aaf48c712e',
}
_REGION_BOUNDS = {'full_sheet_continuity': [6020,5650,7290,12160], 'pillar_4': [6800,7820,6960,8030], 'pillar_8': [6250,11150,6460,11380]}
_TICK_PAIR = [[6346, 11837], [6875, 11837]]
_REVIEW_ID = 'SG-T01-02'
_EXCLUSIONS = {'SG-T02-03':'BALCONY_PROJECTION_LENGTH', 'SG-T02-04':'BEAM_CROSS_SECTION_HEIGHT'}


def _digest(payload: Mapping[str, Any]) -> str:
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return 'sha256:'+hashlib.sha256(data.encode('utf-8')).hexdigest()


def reconcile_full_sheet_column_axes(prior: Mapping[str,Any], observation: Mapping[str,Any], replay: Mapping[str,Any], witness: Mapping[str,Any]) -> dict[str,Any]:
    """Produce v2 without mutating v1, freeze signoff/metric gates closed."""
    if prior.get('qualified_column_interaxis_count') != 4 or prior.get('source_external_reference_count') != 1:
        raise ValueError('HISTORICAL_INDEPENDENT_QUALIFICATION_DRIFT')
    if prior.get('reviewed_location_count') != 7 or prior.get('documented_other_linear_dimension_count') != 1:
        raise ValueError('HISTORICAL_DIMENSION_INVENTORY_DRIFT')
    if prior.get('excluded_measurements') != _EXCLUSIONS or observation.get('excluded_measurements') != _EXCLUSIONS:
        raise ValueError('UNAUTHORIZED_MEASUREMENT_RECLASSIFICATION')
    if prior.get('primary_anchor_count') != 0:
        raise ValueError('UNAUTHORIZED_PRIMARY_ANCHOR')
    for auth in (prior.get('authority',{}),observation.get('authority',{}),replay.get('authority',{}),witness.get('authority',{})):
        if auth.get('canonical_geometry_authorized') is not False or auth.get('canonical_write_authorized') is not False:
            raise ValueError('UNAUTHORIZED_CANONICAL_GEOMETRY')
        if auth.get('metric_calibration_authorized') is not False:
            raise ValueError('UNAUTHORIZED_METRIC_FIT')
    if (witness.get('source_raster_pixel_sha256') != _EXACT_SOURCE_SHA
            or observation.get('source_raster_pixel_sha256',{}).get('TAV-01S') != _EXACT_SOURCE_SHA
            or replay.get('source_pixel_digests',{}).get('TAV-01S') != _EXACT_SOURCE_SHA):
        raise ValueError('FULL_SHEET_SOURCE_DIGEST_DRIFT')
    for region, expected in _REGION_SHA.items():
        data=witness.get('source_regions',{}).get(region,{})
        bounds=data.get('bbox_source_px')
        if not (isinstance(bounds,list) and len(bounds)==4 and all(isinstance(v,int) for v in bounds) and bounds[2]>bounds[0] and bounds[3]>bounds[1]) or bounds != _REGION_BOUNDS[region] or data.get('pixel_sha256') != expected:
            raise ValueError('FULL_SHEET_SOURCE_REGION_WITNESS_DRIFT')
    pair=witness.get('new_source_visual_association',{})
    if pair.get('source_tick_pair_px') != _TICK_PAIR:
        raise ValueError('FULL_SHEET_SOURCE_TICK_DRIFT')
    if (pair.get('lower_wing_column_number') != 8 or pair.get('upper_wing_column_number') != 4
          or pair.get('source_tick_order_column_numbers') != [8,4]):
        raise ValueError('FULL_SHEET_AXIS_IDENTIFICATION_DRIFT')
    if witness.get('review_id') != _REVIEW_ID or witness.get('documented_value_m') != 2.0:
        raise ValueError('FULL_SHEET_VALUE_OR_REFERENCE_DRIFT')
    old = next((r for r in prior.get('reviewed_relations',[]) if r.get('review_id')==_REVIEW_ID),None)
    source = observation.get('non_column_interaxis',{}).get(_REVIEW_ID)
    raster = next((r for r in replay.get('reviewed_relations',[]) if r.get('review_id')==_REVIEW_ID),None)
    if not old or not source or not raster:
        raise ValueError('HISTORICAL_SOURCE_EVIDENCE_MISSING')
    if (old.get('column_axis_numbers') != [8,None] or old.get('qualified_column_interaxis') is not False
          or old.get('source_tick_pair_px') != _TICK_PAIR
          or source.get('axis_numbers') != [8,None]
          or raster.get('binding',{}).get('endpoint_coords_px') != _TICK_PAIR
          or raster.get('reviewed_value_m') != 2.0):
        raise ValueError('FROZEN_PREDECESSOR_OR_TICK_DRIFT')
    edges=[]
    for row in prior.get('reviewed_relations',[]):
        if row.get('review_id') == _REVIEW_ID:continue
        if row.get('qualified_column_interaxis') is not True:raise ValueError('PREVIOUS_QUALIFIED_EDGE_DRIFT')
        edges.append({'review_id':row['review_id'],'source_id':row['source_id'],'value_m':row['documented_value_m'],
                      'column_axis_numbers_in_tick_order':deepcopy(row['column_axis_numbers']),
                      'source_tick_pair_px':deepcopy(row['source_tick_pair_px']),
                      'basis':'HISTORICAL_PRIMARY_SOURCE_VISUAL_CROSSCHECK',
                      'eligible_for_metric_calibration':False,'primary_anchor_authorized':False})
    edges.append({'review_id':_REVIEW_ID,'source_id':'TAV-01S','value_m':2.0,
                  'column_axis_numbers_in_tick_order':[8,4], 'source_tick_pair_px':deepcopy(_TICK_PAIR),
                  'basis':'FULL_SHEET_SOURCE_WING_CONTINUITY',
                  'eligible_for_metric_calibration':False,'primary_anchor_authorized':False})
    if len(edges)!=5 or len({e['review_id'] for e in edges})!=5:raise ValueError('NEW_COLUMN_INTERAXIS_NETWORK_INVALID')
    result={
        'schema':'CEW_CAL01_DOCUMENTED_AXIS_RECONCILIATION_v2',
        'program':'CEW-CAL-01',
        'qualification':'FIVE_SOURCE_CORROBORATED_DOCUMENTAL_INTERAXES_NO_METRIC_AUTHORITY',
        'source_visual_status':'FULL_SHEET_REFERENCE_MATCH_CORROBORATED',
        'supersedes_interpretation_in':'CEW_CAL01_INDEPENDENT_AXIS_QUALIFICATION_v1.json',
        'edits_original_v1':False,
        'source_continuity_witness':'CEW_CAL01_TAV01_FULL_SHEET_AXIS_CONTINUITY_v1.json',
        'confirmed_documental_column_interaxis_count':5,
        'unidentified_outboard_reference_count':0,
        'documented_measurement_count':7,
        'interaxes':sorted(edges,key=lambda r:r['review_id']),
        'documented_column_networks':deepcopy(prior['networks']),
        'exclusions':dict(_EXCLUSIONS),
        'external_axis_in_prior_report_now_connected_to_upper_wing_column_4':True,
        'independent_professional_engineering_signoff':False,
        'cross_sheet_equivalence_authorized':False,
        'primary_anchor_count':0,
        'authority':{'engineering_authority_authorized':False,'canonical_geometry_authorized':False,
                     'canonical_write_authorized':False,'metric_calibration_authorized':False,
                     'm0g_authorized':False},
        'next_gate':'PROFESSIONAL_REVIEW_OF_ALL_COLUMN_LABEL_IDENTITIES_AND_SOURCE_METRIC_NETWORK; NO_AUTOMATIC_FIT'
    }
    result['documented_column_networks']['TAV-01S']['edges'].append({'review_id':_REVIEW_ID,'between_column_axes':[8,4],'value_m':2.0})
    result['documented_column_networks']['TAV-01S']['edges'].sort(key=lambda row:row['review_id'])
    result['reconciliation_digest']=_digest(result)
    return result


def verify_full_sheet_raster_regions(path:Path, witness:Mapping[str,Any]) -> dict[str,Any]:
    import cv2
    gray=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if gray is None:raise ValueError('FROZEN_RASTER_NOT_AVAILABLE')
    h,w=gray.shape
    digest=hashlib.sha256(f'{w}x{h}|GRAY|'.encode()+gray.tobytes()).hexdigest()
    if digest!=_EXACT_SOURCE_SHA or witness.get('source_raster_pixel_sha256')!=digest:
        raise ValueError('FULL_SHEET_SOURCE_DIGEST_DRIFT')
    count=0
    for region,expected in _REGION_SHA.items():
        obj=witness.get('source_regions',{}).get(region,{})
        l,t,r,b=obj.get('bbox_source_px',[])
        if not (0<=l<r<=w and 0<=t<b<=h):raise ValueError('FULL_SHEET_CROP_OUTSIDE_RASTER')
        crop=gray[t:b,l:r]
        ch,cw=crop.shape
        hashed=hashlib.sha256(f'{cw}x{ch}|GRAY|'.encode()+crop.tobytes()).hexdigest()
        if hashed!=expected or obj.get('pixel_sha256')!=hashed:
            raise ValueError('FULL_SHEET_SOURCE_REGION_WITNESS_DRIFT')
        count+=1
    return {'verified_source_region_count':count,'full_sheet_pixel_sha256_verified':True,'primary_anchor_count':0}