import copy
import json
import os
import unittest
from pathlib import Path

from experiments.cew_cal01.source_axis_witness import acquire_witnesses, locate_source_axis, REGIONS
from experiments.cew_cal01.source_axis_bridge import replay_with_source_witnesses
from experiments.cew_cal01.workflow_router import route

ROOT=Path(__file__).resolve().parents[2]
SOURCES=Path(os.environ['CEW_CROSS02_SOURCE_ROOT']) if os.environ.get('CEW_CROSS02_SOURCE_ROOT') else None
INPUT=json.loads((ROOT/'governance/cew-cal01/CEW_CROSS01_INPUT_v1.json').read_text())

class SourceAxisBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if SOURCES is None:
            raise unittest.SkipTest('Frozen source rasters not supplied: set CEW_CROSS02_SOURCE_ROOT')
        cls.witnesses=acquire_witnesses(source_root=SOURCES)
        cls.result=replay_with_source_witnesses(SOURCES,base_input=INPUT,source_witnesses=cls.witnesses)

    def test_all_five_source_geometry_projection_candidates_are_observed(self):
        self.assertEqual(self.result['source_geometry_matched_count'],5)
        self.assertEqual(self.result['pending_geometry_count'],0)
        self.assertEqual([x['review_id'] for x in self.result['relations']], sorted(['SG-T01-01','SG-T01-02','SG-T02-01','SG-T02-02','SG-T02-05']))

    def test_all_roi_witnesses_reference_original_rasters(self):
        w=self.witnesses
        self.assertEqual(len(w['witnesses']),7)
        self.assertEqual(w['authority']['primary_anchor_count'],0)
        for entry in w['witnesses'].values():
            self.assertEqual(len(entry['source_roi_pixel_sha256']),64)
            self.assertTrue(entry['centerline_segment_length_px']>=40)
            self.assertFalse(entry['professional_signoff'])

    def test_residuals_are_measured_and_not_concealed(self):
        matches=[x for x in self.result['relations'] if 'axis_crossing_evidence' in x]
        self.assertEqual(len(matches),4)
        for row in matches:
            self.assertEqual(len(row['axis_crossing_evidence']),2)
            self.assertTrue(all(v['tick_residual_px']<=10 for v in row['axis_crossing_evidence']))
            self.assertFalse(row['eligible_for_metric_calibration'])
            self.assertFalse(row['professional_engineering_signoff'])
        t01=next(x for x in matches if x['review_id']=='SG-T01-01')
        self.assertEqual(t01['review_priority'],'ELEVATED_LONG_RANGE_EXTRAPOLATION')
        self.assertEqual([v['tick_residual_px'] for v in t01['axis_crossing_evidence']],[7,6])

    def test_two_consecutive_segments_share_source_pillar_32_witness(self):
        rows={r['review_id']:r for r in self.result['relations']}
        a=rows['SG-T02-02']['axis_crossing_evidence'][1]
        b=rows['SG-T02-01']['axis_crossing_evidence'][0]
        self.assertEqual(a['source_witness_key'],b['source_witness_key'])
        self.assertEqual(a['tick_px'],b['tick_px'])
        self.assertEqual(a['crossing_px'],b['crossing_px'])
        self.assertAlmostEqual(rows['SG-T02-02']['documented_value_m']+rows['SG-T02-01']['documented_value_m'],11.2)

    def test_existing_two_metre_match_is_preserved(self):
        row=next(x for x in self.result['relations'] if x['review_id']=='SG-T01-02')
        self.assertEqual(row['crossings_px'],[[6346,11837],[6875,11837]])
        self.assertEqual(row['status'],'SOURCE_GEOMETRY_MATCH')

    def test_reject_modified_witness_payload(self):
        tampered=copy.deepcopy(self.witnesses)
        tampered['witnesses']['T02_P31']['observed_centerline_coordinate_px']+=3
        with self.assertRaisesRegex(ValueError,'SOURCE_WITNESS_DRIFT'):
            replay_with_source_witnesses(SOURCES,base_input=INPUT,source_witnesses=tampered)

    def test_reject_altered_pillar_label(self):
        tampered=copy.deepcopy(self.witnesses)
        tampered['witnesses']['T02_P31']['pillar_number']=999
        with self.assertRaisesRegex(ValueError,'SOURCE_WITNESS_DRIFT'):
            replay_with_source_witnesses(SOURCES,base_input=INPUT,source_witnesses=tampered)

    def test_reject_unauthorized_metric_authority_in_input(self):
        altered=copy.deepcopy(INPUT)
        altered['authority']['primary_anchor_count']=1
        with self.assertRaisesRegex(ValueError,'UNAUTHORIZED_METRIC_AUTHORITY'):
            replay_with_source_witnesses(SOURCES,base_input=altered,source_witnesses=self.witnesses)

    def test_source_region_out_of_bounds_fails_closed(self):
        import cv2
        img=cv2.imread(str(SOURCES/'TAV-02S-primary-300dpi.png'),cv2.IMREAD_GRAYSCALE)
        src,num,orientation,probe,bbox=REGIONS['T02_P31']
        altered=(src,num,orientation,(-1,probe[1],probe[2],probe[3]),bbox)
        with self.assertRaisesRegex(ValueError,'SOURCE_REGION_OUTSIDE_FRAME'):
            locate_source_axis(img,key='T02_P31',region=altered)

    def test_router_does_not_run_without_original_rasters(self):
        self.assertEqual(route({'stage':'SOURCE_AXIS_WITNESS_ACQUISITION'})['status'],'EVIDENCE_REQUIRED')
        self.assertEqual(route({'stage':'CANONICAL_WRITE'})['status'],'REJECTED_UNAUTHORIZED_STAGE')
        obj=route({'stage':'SOURCE_AXIS_WITNESS_ACQUISITION',
                   'source_root':str(SOURCES),'source_evidence':INPUT})
        self.assertEqual(obj['source_geometry_matched_count'],5)
        self.assertFalse(obj['authority']['canonical_write_authorized'])

    def test_deterministic_digest_no_auto_approval(self):
        next_=replay_with_source_witnesses(SOURCES,base_input=copy.deepcopy(INPUT),source_witnesses=self.witnesses)
        self.assertEqual(self.result['result_digest'],next_['result_digest'])
        self.assertEqual(self.result['professional_review_status'],'ALL_FIVE_PAIRS_AWAITING_EXPLICIT_PROFESSIONAL_SIGNOFF')
        self.assertFalse(self.result['authority']['metric_calibration_authorized'])
        self.assertEqual(self.result['authority']['primary_anchor_count'],0)

if __name__=='__main__':unittest.main()

class IndependentExtractorNegativeTests(unittest.TestCase):
    @unittest.skipUnless(__import__('os').environ.get('CEW_CROSS02_SOURCE_ROOT'), 'frozen raster absent')
    def test_blank_source_cannot_establish_axis(self):
        import cv2
        import numpy as np
        from experiments.cew_cal01.source_axis_witness import locate_source_axis
        img=np.full((12914,7016),255,np.uint8)
        with self.assertRaisesRegex(ValueError,'SOURCE_CENTERLINE_NOT_OBSERVED'):
            locate_source_axis(img,key='T02_P31')

    @unittest.skipUnless(__import__('os').environ.get('CEW_CROSS02_SOURCE_ROOT'), 'frozen raster absent')
    def test_transverse_section_center_not_derived_from_dimension_tick(self):
        from experiments.cew_cal01.source_axis_witness import acquire_witnesses
        from experiments.cew_cal01.crossing_engine import EXPECTED_TICKS
        witnesses=acquire_witnesses(source_root=SOURCES)['witnesses']
        self.assertEqual(witnesses['T01_P18']['observed_centerline_coordinate_px'],5733)
        self.assertNotEqual(witnesses['T01_P18']['observed_centerline_coordinate_px'],EXPECTED_TICKS['SG-T01-01'][0][1])