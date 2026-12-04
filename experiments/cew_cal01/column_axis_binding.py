"""Fail-closed, source-bound column-axis association for reviewed CEW-CAL-01 quotes.

This component **does not** recognize handwritten labels automatically. It consumes
explicit source-visual attestations and rejects any mismatch against source-graphic
endpoints. Its result has no canonical geometry, metric-fitting or M0-G authority.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping


def _digest(payload: dict[str, Any]) -> str:
    content=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return 'sha256:'+hashlib.sha256(content.encode('utf-8')).hexdigest()


def _point_key(source: str, point: list[int]) -> tuple[str,int,int]:
    if not isinstance(point,list) or len(point)!=2 or not all(type(v) is int for v in point):
        raise ValueError('SOURCE_TICK_INVALID')
    return (source,point[0],point[1])


def bind_source_column_axes(
    replay: Mapping[str,Any],
    human_semantics: Mapping[str,Any],
    source_visual_axis_labels: Mapping[str,Mapping[str,Any]],
) -> dict[str,Any]:
    """Associate explicitly observed pillar labels with pre-validated tick pairs.

    - No historic coordinates, affine transform or OCR guessed pillar ids.
    - Unknown identifiers remain null; source-visual classifications are not
      the same as an engineering-approved absolute grid or a calibration anchor.
    """
    if replay.get('authority',{}).get('primary_anchor_count')!=0 or human_semantics.get('limits',{}).get('primary_anchor_count')!=0:
        raise ValueError('CALIBRATION_AUTHORITY_NOT_CLOSED')
    reviewed={row.get('review_id'):row for row in replay.get('reviewed_relations',[])}
    semantics=human_semantics.get('confirmed_relations',[])
    if len(semantics)!=5 or len({x.get('review_id') for x in semantics})!=5:
        raise ValueError('SOURCE_INTERAXIS_RECEIPTS_INVALID')
    semantic_ids={r['review_id'] for r in semantics}
    if not set(source_visual_axis_labels).issubset(semantic_ids):
        raise ValueError('UNEXPECTED_VISUAL_ID')
    excluded={x.get('review_id') for x in human_semantics.get('excluded_relations',[])}
    if excluded!={'SG-T02-03','SG-T02-04'}:
        raise ValueError('SOURCE_NON_GRID_EXCLUSION_DRIFT')
    if reviewed['SG-T02-03'].get('property')!='BALCONY_PROJECTION_LENGTH' or reviewed['SG-T02-04'].get('property')!='BEAM_CROSS_SECTION_HEIGHT':
        raise ValueError('SOURCE_CLASSIFICATION_DRIFT')
    seen:dict[tuple[str,int,int],int]={}
    result=[]
    for semantic in sorted(semantics,key=lambda r:r['review_id']):
        rid=semantic['review_id']
        row=reviewed.get(rid)
        if not row or row.get('property')!='STRUCTURAL_GRID_LINEAR_DIMENSION' or row.get('source')!=semantic.get('source_id'):
            raise ValueError(f'SOURCE_RELATION_MISMATCH:{rid}')
        if row.get('reviewed_value_m')!=semantic.get('documented_value_m'):
            raise ValueError(f'SOURCE_VALUE_DRIFT:{rid}')
        if row.get('binding',{}).get('binding_status')!='SOURCE_TICK_PAIR_OBSERVED':
            raise ValueError(f'SOURCE_TICK_BINDING_MISSING:{rid}')
        ticks=row['binding'].get('endpoint_coords_px')
        if ticks!=semantic.get('source_tick_pair_px') or len(ticks)!=2:
            raise ValueError(f'SOURCE_TICK_DRIFT:{rid}')
        labels=source_visual_axis_labels.get(rid)
        numbers=[None,None] if labels is None else labels.get('axis_numbers')
        if not isinstance(numbers,list) or len(numbers)!=2 or any(x is not None and (type(x) is not int or x<=0) for x in numbers):
            raise ValueError(f'INVALID_COLUMN_AXIS_IDENTIFIERS:{rid}')
        crop=None if labels is None else labels.get('evidence_crop')
        if labels is not None and (not isinstance(crop,str) or not crop.startswith(row['source']+'_') or not crop.endswith('.png')):
            raise ValueError(f'SOURCE_CROP_PROVENANCE_INVALID:{rid}')
        if numbers[0] is not None and numbers[0]==numbers[1]:
            raise ValueError(f'DUPLICATE_COLUMN_AXIS:{rid}')
        for p,number in zip(ticks,numbers):
            key=_point_key(row['source'],p)
            if number is not None:
                previous=seen.setdefault(key,number)
                if previous!=number:
                    raise ValueError('SHARED_TICK_COLUMN_CONFLICT')
        state=('SOURCE_VISUAL_COLUMN_PAIR_OBSERVED' if all(n is not None for n in numbers)
               else 'SOURCE_VISUAL_PARTIAL_COLUMN_ID' if any(n is not None for n in numbers)
               else 'COLUMN_IDS_UNRESOLVED')
        result.append({
          'review_id':rid,'source_id':row['source'],'documented_value_m':row['reviewed_value_m'],
          'source_tick_pair_px':ticks,'axis_numbers':numbers,'axis_label_status':state,
          'source_crop':crop,'source_visual_attestation':'ASSISTANT_RASTER_INSPECTION' if labels else None,
          'calibration_authorized':False,'primary_anchor_authorized':False,
          'canonical_geometry_authorized':False,
        })
    byid={r['review_id']:r for r in result}
    first=byid.get('SG-T02-02');second=byid.get('SG-T02-01')
    if first is None or second is None or first['source_tick_pair_px'][1]!=second['source_tick_pair_px'][0]:
        raise ValueError('CHAIN_NOT_CONTIGUOUS')
    shared=first['axis_numbers'][1]
    if shared is not None and second['axis_numbers'][0] is not None and shared!=second['axis_numbers'][0]:
        raise ValueError('SHARED_TICK_COLUMN_CONFLICT')
    a,b=first['source_tick_pair_px'];c=second['source_tick_pair_px'][1]
    span=abs(b[1]-a[1])+abs(c[1]-b[1]);total=round(first['documented_value_m']+second['documented_value_m'],2)
    chain={
      'review_ids':['SG-T02-02','SG-T02-01'],
      'ordered_column_numbers':[first['axis_numbers'][0],shared,second['axis_numbers'][1]],
      'shared_source_tick_px':b,'documented_total_length_m':total,
      'source_total_span_px':span,
      'chain_status':'SOURCE_VISUAL_COLUMN_LABELS_AND_TICKS_MATCH' if all(n is not None for n in [first['axis_numbers'][0],shared,second['axis_numbers'][1]]) else 'CHAIN_TICKS_MATCH_SOURCE_COLUMN_IDS_PARTIAL',
      'global_scale_fitted':False,
      'calibration_authorized':False
    }
    pairs=sum(all(n is not None for n in r['axis_numbers']) for r in result)
    partials=sum(sum(n is not None for n in r['axis_numbers'])==1 for r in result)
    unresolved=sum(all(n is None for n in r['axis_numbers']) for r in result)
    payload={
       'schema':'CEW_CAL01_COLUMN_AXIS_BINDING_v1','program':'CEW-CAL-01',
       'method':'SOURCE_RASTER_VISUAL_NUMBER_READING_ON_PRECONFIRMED_TICK_PAIR',
       'source_pixel_sha256':dict(replay.get('source_pixel_digests',{})),
       'relations':result,'excluded':[{'review_id':rid,'property':reviewed[rid]['property']} for rid in sorted(excluded)],
       'chain':chain,'verified_pair_count':pairs,'partially_identified_count':partials,'unidentified_count':unresolved,
       'authority':{'primary_anchor_count':0,'canonical_geometry_authorized':False,
                    'canonical_write_authorized':False,'metric_calibration_authorized':False,
                    'cross_sheet_equivalence_authorized':False,'engineering_authority_effect':'NONE'},
       'pending':'SOURCE_OBJECT_IDENTITY_REVIEW_FOR_TAV01_AND_INDEPENDENT_QUALIFICATION_OF_VISUAL_TAV02_LABELS'
    }
    payload['binding_digest']=_digest(payload)
    return payload


def main() -> int:
    """Replay source-visual attestations without any metric fitting."""
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description='CEW-CAL-01 source-bound column-axis label review')
    parser.add_argument('--endpoint-replay',required=True)
    parser.add_argument('--semantic-receipt',required=True)
    parser.add_argument('--visual-witness',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    replay=json.loads(Path(args.endpoint_replay).read_text(encoding='utf-8'))
    semantic=json.loads(Path(args.semantic_receipt).read_text(encoding='utf-8'))
    witness=json.loads(Path(args.visual_witness).read_text(encoding='utf-8'))
    if witness.get('source_pixel_sha256')!=replay.get('source_pixel_digests'):
        raise ValueError('SOURCE_PIXEL_SHA256_DRIFT')
    result=bind_source_column_axes(replay,semantic,witness['visual_axis_records'])
    result['evidence_witness_path']='governance/cew-cal01/'+Path(args.visual_witness).name
    result['binding_digest']=_digest({k:v for k,v in result.items() if k!='binding_digest'})
    output=Path(args.output)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({'verified_pairs':result['verified_pair_count'],'partial':result['partially_identified_count'],'unresolved':result['unidentified_count'],'binding_digest':result['binding_digest']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())