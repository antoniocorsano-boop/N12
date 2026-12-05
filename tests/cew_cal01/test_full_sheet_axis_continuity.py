import copy
import hashlib
import json
import os
import unittest
from pathlib import Path

from experiments.cew_cal01.full_sheet_axis_continuity import (
    reconcile_full_sheet_column_axes,
    verify_full_sheet_raster_regions,
)

ROOT = Path(__file__).resolve().parents[2]
GOV = ROOT / 'governance' / 'cew-cal01'


def inputs():
    prior = json.loads((GOV / 'CEW_CAL01_INDEPENDENT_AXIS_QUALIFICATION_v1.json').read_text(encoding='utf-8'))
    observation = json.loads((GOV / 'CEW_CAL01_INDEPENDENT_AXIS_SOURCE_ATTESTATION_v1.json').read_text(encoding='utf-8'))
    replay = json.loads((GOV / 'CEW_CAL01_STRUCTURAL_ENDPOINT_SOURCE_REPLAY_v1.json').read_text(encoding='utf-8'))
    witness = json.loads((GOV / 'CEW_CAL01_TAV01_FULL_SHEET_AXIS_CONTINUITY_v1.json').read_text(encoding='utf-8'))
    return prior, observation, replay, witness


class FullSheetAxisContinuityTests(unittest.TestCase):
    def test_wide_source_reconnects_2m_to_pillars_8_and_4(self):
        report = reconcile_full_sheet_column_axes(*inputs())
        self.assertEqual(report['confirmed_documental_column_interaxis_count'], 5)
        self.assertEqual(report['unidentified_outboard_reference_count'], 0)
        edge = next(x for x in report['interaxes'] if x['review_id'] == 'SG-T01-02')
        self.assertEqual(edge['column_axis_numbers_in_tick_order'], [8, 4])
        self.assertEqual(edge['value_m'], 2.0)
        self.assertEqual(edge['source_tick_pair_px'], [[6346, 11837], [6875, 11837]])
        self.assertEqual(edge['basis'], 'FULL_SHEET_SOURCE_WING_CONTINUITY')
        self.assertFalse(edge['eligible_for_metric_calibration'])
        self.assertFalse(edge['primary_anchor_authorized'])

    def test_preserve_old_report_and_distinguish_supersession(self):
        prior, observation, replay, witness = inputs()
        original = copy.deepcopy(prior)
        report = reconcile_full_sheet_column_axes(prior, observation, replay, witness)
        self.assertEqual(prior, original)
        self.assertEqual(prior['qualified_column_interaxis_count'], 4)
        self.assertEqual(report['supersedes_interpretation_in'], 'CEW_CAL01_INDEPENDENT_AXIS_QUALIFICATION_v1.json')
        self.assertFalse(report['edits_original_v1'])
        self.assertEqual(report['documented_measurement_count'], 7)
        self.assertEqual(report['documented_column_networks']['TAV-02S']['chain_31_32_33']['total_dimension_m'], 11.2)

    def test_no_blind_reinterpretation_of_balcony_or_beam(self):
        report = reconcile_full_sheet_column_axes(*inputs())
        self.assertEqual(report['exclusions'], {'SG-T02-03': 'BALCONY_PROJECTION_LENGTH', 'SG-T02-04': 'BEAM_CROSS_SECTION_HEIGHT'})
        self.assertEqual(report['primary_anchor_count'], 0)
        self.assertFalse(report['authority']['canonical_geometry_authorized'])
        self.assertFalse(report['authority']['metric_calibration_authorized'])
        self.assertFalse(report['authority']['engineering_authority_authorized'])

    def test_conflicting_pillar_id_fails_closed(self):
        prior, obs, replay, witness = inputs()
        witness['new_source_visual_association']['upper_wing_column_number'] = 7
        with self.assertRaisesRegex(ValueError, 'FULL_SHEET_AXIS_IDENTIFICATION_DRIFT'):
            reconcile_full_sheet_column_axes(prior, obs, replay, witness)

    def test_shifted_source_marker_fails_closed(self):
        prior, obs, replay, witness = inputs()
        witness['new_source_visual_association']['source_tick_pair_px'][1][0] += 9
        with self.assertRaisesRegex(ValueError, 'FULL_SHEET_SOURCE_TICK_DRIFT'):
            reconcile_full_sheet_column_axes(prior, obs, replay, witness)

    def test_frozen_source_hash_or_crop_hash_drift_fails_closed(self):
        prior, obs, replay, witness = inputs()
        witness['source_raster_pixel_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'FULL_SHEET_SOURCE_DIGEST_DRIFT'):
            reconcile_full_sheet_column_axes(prior, obs, replay, witness)
        prior, obs, replay, witness = inputs()
        witness['source_regions']['pillar_4']['pixel_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'FULL_SHEET_SOURCE_REGION_WITNESS_DRIFT'):
            reconcile_full_sheet_column_axes(prior, obs, replay, witness)

    def test_region_bounds_drift_fails_closed(self):
        prior, obs, replay, witness = inputs()
        witness['source_regions']['pillar_4']['bbox_source_px'][0] += 1
        with self.assertRaisesRegex(ValueError, 'FULL_SHEET_SOURCE_REGION_WITNESS_DRIFT'):
            reconcile_full_sheet_column_axes(prior, obs, replay, witness)

    @unittest.skipUnless(os.environ.get('CEW_CAL01_STRUCTURAL_EVIDENCE_ROOT'), 'frozen raster not mounted')
    def test_actual_raster_and_wing_regions_reproduce_witness(self):
        import cv2
        _, _, _, witness = inputs()
        root = Path(os.environ['CEW_CAL01_STRUCTURAL_EVIDENCE_ROOT'])
        result = verify_full_sheet_raster_regions(root / 'TAV-01S-primary-300dpi.png', witness)
        self.assertEqual(result['verified_source_region_count'], 3)
        self.assertTrue(result['full_sheet_pixel_sha256_verified'])


if __name__ == '__main__':
    unittest.main()