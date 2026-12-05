"""CEW workflow selection: qualified tools are dispatched by stage and prerequisites.

The router does not claim that a component is installed in ChatGPT or any agent;
it is a command-line executable that can be invoked in a controlled Python runtime.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from experiments.cew_cal01.crossing_engine import cross_axes_and_chains,select_stage_tool,describe_tool


def route(request:dict)->dict:
    stage=request.get('stage')
    if not isinstance(stage,str):raise ValueError('STAGE_REQUIRED')
    if stage=='INDEPENDENT_REMOTE_STROKE_DIRECTION':
        replay=request.get('source_replay')
        root=request.get('source_root')
        if replay is None or root is None:
            return {'status':'EVIDENCE_REQUIRED',
                    'tool_id':'cew.cross.multistroke-axis-direction',
                    'mandatory_evidence':['frozen_300dpi_source_rasters','qualified_source_replay'],
                    'metric_calibration_authorized':False}
        if not isinstance(replay,dict) or not isinstance(root,str):
            raise ValueError('REMOTE_STROKE_SOURCE_EVIDENCE_INVALID')
        import cv2
        from experiments.cew_cal01.multi_stroke_axis import (
            read_separated_strokes, assess_multistroke_projections,
        )
        image=cv2.imread(str(Path(root)/'TAV-01S-primary-300dpi.png'),cv2.IMREAD_GRAYSCALE)
        candidates={key:read_separated_strokes(image,pillar=key)
                    for key in ('T01_P18','T01_P19')}
        return assess_multistroke_projections(replay,candidates)
    if stage=='DIRECTION_SENSITIVITY_QUALIFICATION':
        evidence=request.get('source_replay')
        if evidence is None:
            return {'status':'EVIDENCE_REQUIRED',
                    'tool_id':'cew.cross.direction-sensitivity',
                    'mandatory_evidence':['source_replay_with_frozen_source_sha'],
                    'metric_calibration_authorized':False}
        if not isinstance(evidence,dict):raise ValueError('SOURCE_REPLAY_INVALID')
        from experiments.cew_cal01.crossing_engine import SOURCE_SHA
        from experiments.cew_cal01.direction_sensitivity import qualify_directions
        return qualify_directions(evidence,expected_source_sha=SOURCE_SHA)
    if stage=='SOURCE_AXIS_WITNESS_ACQUISITION':
        evidence=request.get('source_evidence')
        source_root=request.get('source_root')
        if evidence is None or source_root is None:
            return {'status':'EVIDENCE_REQUIRED',
                    'tool_id':'cew.cross.source-axis-acquisition',
                    'mandatory_evidence':['source_evidence','source_root_with_frozen_300dpi_rasters'],
                    'metric_calibration_authorized':False}
        if not isinstance(evidence,dict) or not isinstance(source_root,str):
            raise ValueError('SOURCE_EVIDENCE_INVALID')
        from experiments.cew_cal01.source_axis_bridge import replay_with_source_witnesses
        return replay_with_source_witnesses(Path(source_root),base_input=evidence)
    chosen=select_stage_tool({'stage':stage})
    if chosen['status']!='ROUTED':return chosen
    if stage!='AXIS_CHAIN_CROSSING':
        return {'status':'DELEGATED_TO_QUALIFIED_COMPONENT',
                'stage':stage,'component':chosen['tool_id'],
                'automatic_execution':False,
                'reason':'EXISTING_COMPONENT_HAS_ITS_OWN_SOURCE_AND_AUTHORITY_CONTRACT',
                'metric_calibration_authorized':False}
    evidence=request.get('source_evidence')
    if evidence is None:
        return {'status':'EVIDENCE_REQUIRED',
                'tool_id':describe_tool()['tool_id'],
                'mandatory_evidence':chosen['preconditions']['mandatory_evidence'],
                'metric_calibration_authorized':False}
    if not isinstance(evidence,dict):raise ValueError('SOURCE_EVIDENCE_INVALID')
    return cross_axes_and_chains(evidence)


def main()->int:
    a=argparse.ArgumentParser(description='CEW iterative reading workflow router')
    a.add_argument('--request',required=True);a.add_argument('--output',required=True)
    opts=a.parse_args()
    r=route(json.loads(Path(opts.request).read_text(encoding='utf-8')))
    p=Path(opts.output);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(r,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({'status':r.get('status','EXECUTED'),'stage':opts.request,'tool':r.get('tool_id','')}))
    return 0

if __name__=='__main__':raise SystemExit(main())