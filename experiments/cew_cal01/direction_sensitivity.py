"""CEW-CROSS-03: independent source-axis direction sensitivity gate.

Read-only validation of geometric robustness, not professional or engineering
approval. Distinguishes visual correctness from stability of extrapolation.
No dimensional fit, no canonical writes, no automatic metric anchors.
"""
from __future__ import annotations

import hashlib
import json
from math import hypot, atan, degrees, isfinite
from typing import Any, Mapping

TOOL_ID = 'cew.cross.direction-sensitivity'
LONG_EXTRAPOLATION_PX = 1000.0
ENDPOINT_LOCALIZATION_PX = 1.0
REVIEW_BUDGET_PX = 12.0
CONFIRMED_VISUAL = {'SG-T01-01', 'SG-T02-01', 'SG-T02-02', 'SG-T02-05'}
EXCLUDED = {'SG-T02-03', 'SG-T02-04'}


def canonical_digest(value: Any) -> str:
    return 'sha256:' + hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,
                        separators=(',',':'),allow_nan=False).encode()).hexdigest()


def _finite_nonnegative(value: Any, label: str) -> float:
    if type(value) not in (int,float) or not isfinite(value) or value<0:
        raise ValueError(f'INVALID_{label}')
    return float(value)


def orientation_uncertainty(*, span_px: float, distance_px: float,
                            residual_px: float, localization_px: float = ENDPOINT_LOCALIZATION_PX) -> dict:
    """Diagnostic: two source-stroke endpoints may each shift ±localization_px.

    This is a geometric sensitivity analysis, NOT a statistical confidence interval:
    it assumes an unknown tilt bounded by 2*localization/span. For a distant
    extrapolation, even visually convincing line/tick agreement can be fragile.
    """
    span = _finite_nonnegative(span_px,'SEGMENT_SPAN')
    distance = _finite_nonnegative(distance_px,'PROJECTION_DISTANCE')
    residual = _finite_nonnegative(residual_px,'TICK_RESIDUAL')
    localization = _finite_nonnegative(localization_px,'LOCALIZATION')
    if span<=0:raise ValueError('DEGENERATE_SOURCE_STROKE')
    angular = degrees(atan(2*localization/span))
    propagated = distance*(2*localization/span)
    envelope = residual+localization+propagated
    return {'source_stroke_span_px':span, 'projection_length_px':distance,
            'observed_tick_residual_px':residual,
            'assumed_endpoint_pixel_localization_px':localization,
            'diagnostic_max_angle_error_degrees':round(angular,6),
            'diagnostic_direction_displacement_px':round(propagated,4),
            'diagnostic_total_envelope_px':round(envelope,4),
            'sensitivity_model':'NON_PROBABILISTIC_ONE_PIXEL_ENDPOINT_PERTURBATION',
            'source_based_orientation_fully_validated':False}


def qualify_directions(replay: Mapping[str,Any], *, expected_source_sha: Mapping[str,str],
                       source_derived_anchors: Mapping[str,Any] | None = None) -> dict:
    if replay.get('schema')!='CEW_CROSS02_SOURCE_WITNESS_REPLAY_v1':raise ValueError('REPLAY_SCHEMA_DRIFT')
    if replay.get('source_pixel_sha256')!=dict(expected_source_sha):raise ValueError('SOURCE_DIGEST_DRIFT')
    if replay.get('source_witnesses',{}).get('source_pixel_sha256')!=dict(expected_source_sha):
        raise ValueError('WITNESS_SOURCE_DIGEST_DRIFT')
    if replay.get('authority',{}).get('primary_anchor_count')!=0 or replay.get('authority',{}).get('metric_calibration_authorized') is not False:
        raise ValueError('UNAUTHORIZED_METRIC_AUTHORITY')
    if source_derived_anchors is not None and source_derived_anchors:
        raise ValueError('UNAPPROVED_EXTERNAL_ANCHORS')
    relations=replay.get('relations',[])
    expected={'SG-T01-01','SG-T01-02','SG-T02-01','SG-T02-02','SG-T02-05'}
    if len(relations)!=5 or {r.get('review_id') for r in relations}!=expected:
        raise ValueError('RELATION_INVENTORY_DRIFT')
    witnesses=replay['source_witnesses']['witnesses']
    items=[]
    seen={}
    for r in sorted(relations,key=lambda x:x['review_id']):
        rid=r['review_id']
        if r.get('status')!='SOURCE_GEOMETRY_MATCH' or r.get('primary_anchor_authorized') is not False:
            raise ValueError('SOURCE_GEOMETRY_NOT_VERIFIED')
        if r.get('professional_engineering_signoff') is not False or r.get('eligible_for_metric_calibration') is not False:
            raise ValueError('UNAUTHORIZED_RELATION_PROMOTION')
        checks=[]
        if rid=='SG-T01-02':
            if r.get('crossings_px')!=[[6346,11837],[6875,11837]]:raise ValueError('WING_CROSSING_DRIFT')
            verdict='VISUAL_VALIDATED_DIRECTION_WITNESS_NOT_INDEPENDENTLY_STRESS_TESTED'
        else:
            evidence=r.get('axis_crossing_evidence',[])
            if len(evidence)!=2:raise ValueError('AXIS_WITNESS_PAIR_MISSING')
            for v in evidence:
                key=v.get('source_witness_key')
                w=witnesses.get(key)
                if w is None or w.get('pillar_number')!=v.get('pillar_number') or w.get('source_id')!=r['source_id']:
                    raise ValueError('AXIS_WITNESS_PROVENANCE_DRIFT')
                if w.get('source_roi_pixel_sha256')!=v.get('source_roi_pixel_sha256'):
                    raise ValueError('SOURCE_ROI_DIGEST_DRIFT')
                x0,y0,x1,y1=w['observed_centerline_segment_px']
                span=hypot(x1-x0,y1-y0)
                actual_ink_span=_finite_nonnegative(w['centerline_segment_length_px'],'OBSERVED_STROKE_SUPPORT')
                if actual_ink_span<40 or actual_ink_span>span+3:
                    raise ValueError('SOURCE_STROKE_SPAN_DRIFT')
                # Obstructed/partly inked strokes (e.g. T02_P1) can have fewer
                # actual ink pixels than the reported envelope endpoints. Use
                # the shorter *observed support*, never the optimistic envelope.
                span=min(span,actual_ink_span)
                dist=_finite_nonnegative(v['extrapolation_length_px'],'PROJECTION_DISTANCE')
                residual=_finite_nonnegative(v['tick_residual_px'],'TICK_RESIDUAL')
                c=orientation_uncertainty(span_px=span,distance_px=dist,residual_px=residual)
                c.update(pillar_number=w['pillar_number'],witness_key=key,
                         source_roi_sha256=w['source_roi_pixel_sha256'])
                checks.append(c)
                seen.setdefault(key,w['observed_centerline_coordinate_px'])
                if seen[key]!=w['observed_centerline_coordinate_px']:
                    raise ValueError('SHARED_PILLAR_AXIS_DRIFT')
            long=any(c['projection_length_px']>LONG_EXTRAPOLATION_PX for c in checks)
            safe=all(c['diagnostic_total_envelope_px']<=REVIEW_BUDGET_PX for c in checks)
            if long:
                verdict='HOLD_LONG_PROJECTION_DIRECTION_EVIDENCE_INSUFFICIENT'
            elif safe:
                verdict='SHORT_PROJECTION_DIAGNOSTIC_STABLE_PENDING_ENGINEERING_REVIEW'
            else:
                verdict='HOLD_DIRECTION_SENSITIVITY_EXCEEDS_BUDGET'
        items.append({'review_id':rid,'source_id':r['source_id'],
                      'documented_interaxis_m':r['documented_value_m'],
                      'visual_confirmation_status':('EXPLICIT_USER_VISUAL_CONFIRMATION_OF_SHOWN_OVERLAY'
                                                    if rid in CONFIRMED_VISUAL else
                                                    'PREVIOUS_SOURCE_REVIEW_CORROBORATION'),
                      'direction_sensitivity_verdict':verdict,'endpoint_checks':checks,
                      'metric_calibration_authorized':False,
                      'engineering_signoff_authorized':False,
                      'canonical_write_authorized':False,
                      'primary_anchor_authorized':False})
    if not {x['review_id'] for x in items if x['direction_sensitivity_verdict'].startswith('HOLD_')}=={'SG-T01-01'}:
        raise ValueError('EXPECTED_DIRECTION_RISK_PROFILE_DRIFT')
    result={'schema':'CEW_CROSS03_DIRECTION_SENSITIVITY_v1',
            'tool_id':TOOL_ID,'source_pixel_sha256':dict(expected_source_sha),
            'previous_replay_digest':replay['result_digest'],
            'visual_confirmation_scope':sorted(CONFIRMED_VISUAL),
            'professional_statement_type':'SOURCE_OVERLAY_CORRECTNESS_NOT_STRUCTURAL_DESIGN_SIGNOFF',
            'diagnostic_budget_px':REVIEW_BUDGET_PX,
            'endpoint_localization_assumption_px':ENDPOINT_LOCALIZATION_PX,
            'results':items,'visual_confirmed_count':len(CONFIRMED_VISUAL),
            'hold_long_projection_count':1,'short_projection_diagnostic_stable_count':3,
            'not_independently_stress_tested_count':1,
            'authority':{'engineering_authority_effect':'NONE',
                         'primary_anchor_count':0,'metric_calibration_authorized':False,
                         'canonical_geometry_authorized':False,'canonical_write_authorized':False,
                         'm0g_authorized':False}}
    result['result_digest']=canonical_digest(result)
    return result