import copy
import json
import unittest
from pathlib import Path
from experiments.cew_cal01.direction_sensitivity import orientation_uncertainty,qualify_directions,canonical_digest
from experiments.cew_cal01.crossing_engine import SOURCE_SHA

ROOT=Path(__file__).resolve().parents[2]
REPLAY=json.loads((ROOT/'governance/cew-cal01/CEW_CROSS02_REPLAY_v1.json').read_text())

class SensitivityUnitTests(unittest.TestCase):
    def test_long_line_very_sensitive_to_one_pixel_endpoint_error(self):
        x=orientation_uncertainty(span_px=62,distance_px=3260,residual_px=7)
        self.assertGreater(x['diagnostic_direction_displacement_px'],100)
        self.assertGreater(x['diagnostic_total_envelope_px'],110)
    def test_short_projection_remains_distinct(self):
        x=orientation_uncertainty(span_px=131,distance_px=219,residual_px=2)
        self.assertLess(x['diagnostic_total_envelope_px'],12)
    def test_reject_invalid_geometry_inputs(self):
        for val in [-1,float('nan'),float('inf'),True]:
            with self.assertRaises(ValueError):orientation_uncertainty(span_px=62,distance_px=val,residual_px=2)
        with self.assertRaises(ValueError):orientation_uncertainty(span_px=0,distance_px=100,residual_px=0)
    def test_risk_profile_and_pillar_32_sharing(self):
        out=qualify_directions(REPLAY,expected_source_sha=SOURCE_SHA)
        rows={r['review_id']:r for r in out['results']}
        self.assertEqual(out['hold_long_projection_count'],1)
        self.assertEqual(out['short_projection_diagnostic_stable_count'],3)
        self.assertEqual(out['not_independently_stress_tested_count'],1)
        self.assertEqual(rows['SG-T01-01']['direction_sensitivity_verdict'],'HOLD_LONG_PROJECTION_DIRECTION_EVIDENCE_INSUFFICIENT')
        self.assertEqual(rows['SG-T02-02']['endpoint_checks'][1]['witness_key'],rows['SG-T02-01']['endpoint_checks'][0]['witness_key'])
        self.assertEqual(rows['SG-T02-05']['direction_sensitivity_verdict'],'SHORT_PROJECTION_DIAGNOSTIC_STABLE_PENDING_ENGINEERING_REVIEW')
        self.assertEqual(out['visual_confirmed_count'],4)
        self.assertEqual(out['authority']['primary_anchor_count'],0)
        self.assertFalse(out['authority']['canonical_geometry_authorized'])
    def test_determinism(self):
        a=qualify_directions(REPLAY,expected_source_sha=SOURCE_SHA)
        b=qualify_directions(copy.deepcopy(REPLAY),expected_source_sha=SOURCE_SHA)
        self.assertEqual(a['result_digest'],b['result_digest'])
    def test_source_digest_drift_fails_closed(self):
        bad=copy.deepcopy(REPLAY);bad['source_pixel_sha256']['TAV-01S']='0'*64
        with self.assertRaisesRegex(ValueError,'SOURCE_DIGEST_DRIFT'):qualify_directions(bad,expected_source_sha=SOURCE_SHA)
    def test_tampered_axis_witness_fails_closed(self):
        bad=copy.deepcopy(REPLAY);bad['relations'][0]['axis_crossing_evidence'][0]['source_roi_pixel_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'SOURCE_ROI_DIGEST_DRIFT'):qualify_directions(bad,expected_source_sha=SOURCE_SHA)
    def test_no_promotions_are_possible(self):
        bad=copy.deepcopy(REPLAY);bad['relations'][0]['primary_anchor_authorized']=True
        with self.assertRaisesRegex(ValueError,'SOURCE_GEOMETRY_NOT_VERIFIED'):qualify_directions(bad,expected_source_sha=SOURCE_SHA)
    def test_external_anchor_disallowed(self):
        with self.assertRaisesRegex(ValueError,'UNAPPROVED_EXTERNAL_ANCHORS'):qualify_directions(REPLAY,expected_source_sha=SOURCE_SHA,source_derived_anchors={'historic':4.05})
    def test_nongrid_measurements_not_admitted(self):
        bad=copy.deepcopy(REPLAY);bad['relations'].append({'review_id':'SG-T02-03'})
        with self.assertRaisesRegex(ValueError,'RELATION_INVENTORY_DRIFT'):qualify_directions(bad,expected_source_sha=SOURCE_SHA)
    def test_stroke_missing_or_inconsistent_fails(self):
        bad=copy.deepcopy(REPLAY);bad['source_witnesses']['witnesses']['T01_P18']['centerline_segment_length_px']=2
        with self.assertRaisesRegex(ValueError,'SOURCE_STROKE_SPAN_DRIFT'):qualify_directions(bad,expected_source_sha=SOURCE_SHA)
    def test_workflow_router_calls_qualified_stage_and_requires_evidence(self):
        from experiments.cew_cal01.workflow_router import route
        missing=route({'stage':'DIRECTION_SENSITIVITY_QUALIFICATION'})
        self.assertEqual(missing['status'],'EVIDENCE_REQUIRED')
        result=route({'stage':'DIRECTION_SENSITIVITY_QUALIFICATION','source_replay':REPLAY})
        self.assertEqual(result['schema'],'CEW_CROSS03_DIRECTION_SENSITIVITY_v1')
        self.assertEqual(result['hold_long_projection_count'],1)
        self.assertFalse(result['authority']['canonical_write_authorized'])
    def test_workflow_router_rejects_bad_evidence(self):
        from experiments.cew_cal01.workflow_router import route
        with self.assertRaisesRegex(ValueError,'SOURCE_REPLAY_INVALID'):
            route({'stage':'DIRECTION_SENSITIVITY_QUALIFICATION','source_replay':'bad'})
    def test_user_confirmation_is_not_equivalent_to_engineering_signoff(self):
        result=qualify_directions(REPLAY,expected_source_sha=SOURCE_SHA)
        self.assertEqual(result['professional_statement_type'],'SOURCE_OVERLAY_CORRECTNESS_NOT_STRUCTURAL_DESIGN_SIGNOFF')
        for r in result['results']:
            self.assertFalse(r['engineering_signoff_authorized'])
            self.assertFalse(r['metric_calibration_authorized'])

if __name__=='__main__':unittest.main()