import copy
import json
import unittest
from pathlib import Path
from experiments.cew_cal01.crossing_engine import cross_axes_and_chains, describe_tool, select_stage_tool

ROOT=Path(__file__).resolve().parents[2]
FIX=json.loads((ROOT/'governance/cew-cal01/CEW_CROSS01_INPUT_v1.json').read_text())

class CrossingEngineTests(unittest.TestCase):
    def test_real_two_metre_interaxis_is_found_by_extending_pillar_axes(self):
        output=cross_axes_and_chains(FIX)
        row=next(x for x in output['relations'] if x['review_id']=='SG-T01-02')
        self.assertEqual(row['status'],'SOURCE_GEOMETRY_MATCH')
        self.assertEqual(row['pillar_numbers_in_tick_order'],[8,4])
        self.assertEqual(row['crossings_px'],[[6346,11837],[6875,11837]])
        self.assertEqual(output['authority']['primary_anchor_count'],0)
        self.assertFalse(output['authority']['canonical_write_authorized'])
    def test_five_documental_cases_dont_imply_five_proven_geometries(self):
        output=cross_axes_and_chains(FIX)
        self.assertEqual(output['reviewed_relation_count'],5)
        self.assertEqual(output['source_geometry_matched_count'],1)
        self.assertEqual(output['pending_geometry_count'],4)
    def test_parallel_axis_never_claims_an_intersection(self):
        payload=copy.deepcopy(FIX)
        payload['axes'][0]['direction']=[1,0]
        with self.assertRaisesRegex(ValueError,'AXIS_WITNESS_LINE_DRIFT'):
            cross_axes_and_chains(payload)
    def test_conflicting_axis_identity_fails_closed(self):
        payload=copy.deepcopy(FIX)
        payload['axes'][1]['pillar_number']=44
        with self.assertRaisesRegex(ValueError,'PILLAR_LABEL_PROVENANCE_DRIFT'):
            cross_axes_and_chains(payload)
    def test_wrong_tick_coordinate_fails_closed(self):
        payload=copy.deepcopy(FIX)
        payload['chains'][0]['ticks'][1]['point_px'][0]+=25
        with self.assertRaisesRegex(ValueError,'SOURCE_TICK_DRIFT'):
            cross_axes_and_chains(payload)
    def test_other_source_digest_is_rejected(self):
        payload=copy.deepcopy(FIX)
        payload['axes'][0]['source_pixel_sha256']='f'*64
        with self.assertRaisesRegex(ValueError,'SOURCE_DIGEST_MISMATCH'):
            cross_axes_and_chains(payload)
    def test_unrelated_section_cannot_be_transformed_into_grid_edge(self):
        payload=copy.deepcopy(FIX)
        payload['relations'].append({'review_id':'SG-T02-04','source_id':'TAV-02S','value_m':70,'pillar_numbers_in_tick_order':[1,2], 'chain_id':'T01_DIM_H_2M','tick_ids':['T01_A','T01_B']})
        with self.assertRaisesRegex(ValueError,'RELATION_INVENTORY_DRIFT'):
            cross_axes_and_chains(payload)
    def test_invalid_missing_visual_evidence_fails_closed(self):
        payload=copy.deepcopy(FIX)
        payload['axes'][0]['evidence_ref']=''
        with self.assertRaisesRegex(ValueError,'MISSING_AXIS_EVIDENCE'):
            cross_axes_and_chains(payload)
    def test_empty_tool_preconditions_do_not_trigger_computation(self):
        self.assertEqual(select_stage_tool({'stage':'OCR_VALUE_VALIDATION'})['status'],'NEEDS_QUALIFIED_OCR_COMPONENT')
        self.assertEqual(select_stage_tool({'stage':'AXIS_CHAIN_CROSSING'})['tool_id'],'cew.cross.intersections')
        self.assertEqual(select_stage_tool({'stage':'CANONICAL_WRITE'})['status'],'REJECTED_UNAUTHORIZED_STAGE')
        self.assertEqual(describe_tool()['tool_id'],'cew.cross.intersections')
    def test_deterministic_digest_and_no_mutation(self):
        before=copy.deepcopy(FIX)
        x=cross_axes_and_chains(FIX)
        self.assertEqual(FIX,before)
        self.assertEqual(x,cross_axes_and_chains(copy.deepcopy(FIX)))
        self.assertTrue(x['result_digest'].startswith('sha256:'))
    def test_second_sheet_without_coordinates_remains_pending(self):
        data=cross_axes_and_chains(FIX)
        for rid in ['SG-T01-01','SG-T02-01','SG-T02-02','SG-T02-05']:
            row=next(x for x in data['relations'] if x['review_id']==rid)
            self.assertEqual(row['status'],'PENDING_GEOMETRIC_AXIS_WITNESS')
            self.assertFalse(row['eligible_for_metric_calibration'])

if __name__=='__main__': unittest.main()

# Geometry kernel accepts new, unrelated drawings; the CEW source adapter above
# provides the strict frozen-source and professional-evidence guardrails.
class GeometryKernelReuseTests(unittest.TestCase):
    def test_horizontal_chain_with_vertical_axis(self):
        from experiments.cew_cal01.crossing_engine import _line_intersection
        self.assertEqual(_line_intersection([7,20],[0,-1],[0,2],[10,2]),(7.0,2.0))
    def test_vertical_chain_with_horizontal_axis(self):
        from experiments.cew_cal01.crossing_engine import _line_intersection
        self.assertEqual(_line_intersection([20,13],[-1,0],[4,0],[4,30]),(4.0,13.0))
    def test_diagonal_perpendicular_crossing(self):
        from experiments.cew_cal01.crossing_engine import _line_intersection
        self.assertEqual(_line_intersection([6,0],[-1,1],[0,0],[6,6]),(3.0,3.0))
    def test_intersection_outside_bounded_chain_is_rejected(self):
        from experiments.cew_cal01.crossing_engine import _line_intersection
        self.assertIsNone(_line_intersection([11,20],[0,-1],[0,2],[10,2]))
    def test_parallel_and_oblique_unqualified_axes_rejected(self):
        from experiments.cew_cal01.crossing_engine import _line_intersection
        self.assertIsNone(_line_intersection([0,5],[1,0],[0,2],[10,2]))
        self.assertIsNone(_line_intersection([2,0],[1,1],[0,2],[10,2]))

class WorkflowRoutingTests(unittest.TestCase):
    def test_cross_stage_requires_source_data(self):
        from experiments.cew_cal01.workflow_router import route
        obj=route({'stage':'AXIS_CHAIN_CROSSING'})
        self.assertEqual(obj['status'],'EVIDENCE_REQUIRED')
        self.assertFalse(obj['metric_calibration_authorized'])
    def test_cross_stage_executes_only_with_full_evidence(self):
        from experiments.cew_cal01.workflow_router import route
        obj=route({'stage':'AXIS_CHAIN_CROSSING','source_evidence':FIX})
        self.assertEqual(obj['source_geometry_matched_count'],1)
    def test_other_available_stages_route_without_unqualified_autoexecution(self):
        from experiments.cew_cal01.workflow_router import route
        obj=route({'stage':'AXIS_IDENTIFICATION'})
        self.assertEqual(obj['status'],'DELEGATED_TO_QUALIFIED_COMPONENT')
        self.assertFalse(obj['automatic_execution'])
    def test_forbidden_canonical_write_is_not_routed(self):
        from experiments.cew_cal01.workflow_router import route
        self.assertEqual(route({'stage':'CANONICAL_WRITE'})['status'],'REJECTED_UNAUTHORIZED_STAGE')