import copy
import hashlib
import os
import json
import unittest
from pathlib import Path

from experiments.cew_cal01.independent_axis_qualification import qualify_independent_axis_network

ROOT = Path(__file__).resolve().parents[2]
GOV = ROOT / 'governance' / 'cew-cal01'


def evidence():
    replay = json.loads((GOV / 'CEW_CAL01_STRUCTURAL_ENDPOINT_SOURCE_REPLAY_v1.json').read_text(encoding='utf-8'))
    existing = json.loads((GOV / 'CEW_CAL01_COLUMN_AXIS_SOURCE_BINDING_v1.json').read_text(encoding='utf-8'))
    observation = json.loads((GOV / 'CEW_CAL01_INDEPENDENT_AXIS_SOURCE_ATTESTATION_v1.json').read_text(encoding='utf-8'))
    return replay, existing, observation


class IndependentSourceAxisTests(unittest.TestCase):
    def test_external_reference_does_not_turn_into_named_pillar(self):
        replay, existing, observation = evidence()
        report = qualify_independent_axis_network(replay, existing, observation)
        self.assertEqual(report['qualified_column_interaxis_count'], 4)
        self.assertEqual(report['source_external_reference_count'], 1)
        held = next(row for row in report['reviewed_relations'] if row['review_id'] == 'SG-T01-02')
        self.assertEqual(held['source_visual_status'], 'COLUMN_AXIS_TO_UNIDENTIFIED_EXTERNAL_REFERENCE')
        self.assertEqual(held['column_axis_numbers'], [8, None])
        self.assertFalse(held['qualified_column_interaxis'])
        self.assertFalse(held['eligible_for_metric_calibration'])

    def test_chain_31_32_33_and_two_other_edges_only(self):
        report = qualify_independent_axis_network(*evidence())
        by_id = {r['review_id']: r for r in report['reviewed_relations']}
        self.assertEqual(by_id['SG-T02-02']['column_axis_numbers'], [31, 32])
        self.assertEqual(by_id['SG-T02-01']['column_axis_numbers'], [32, 33])
        self.assertEqual(by_id['SG-T01-01']['column_axis_numbers'], [18, 19])
        self.assertEqual(by_id['SG-T02-05']['column_axis_numbers'], [9, 1])
        self.assertEqual(report['networks']['TAV-02S']['chain_31_32_33']['total_dimension_m'], 11.20)
        self.assertEqual(report['networks']['TAV-02S']['chain_31_32_33']['source_span_px'], 2668)
        self.assertEqual(report['cross_sheet_relation_count'], 0)

    def test_existing_unverified_endpoint_cannot_be_promoted(self):
        replay, existing, observation = evidence()
        altered = copy.deepcopy(existing)
        for item in altered['relations']:
            if item['review_id'] == 'SG-T01-02':
                item['axis_numbers'] = [8, 24]
        with self.assertRaisesRegex(ValueError, 'PILLAR_NOT_OBSERVED_AT_REFERENCE'):
            qualify_independent_axis_network(replay, altered, observation)

    def test_disagreeing_read_source_label_fails_closed(self):
        replay, existing, observation = evidence()
        altered = copy.deepcopy(observation)
        altered['column_interaxes']['SG-T02-02']['axis_numbers'] = [31, 35]
        with self.assertRaisesRegex(ValueError, 'SOURCE_LABEL_CONFLICT'):
            qualify_independent_axis_network(replay, existing, altered)

    def test_tick_drift_fails_closed(self):
        replay, existing, observation = evidence()
        altered = copy.deepcopy(observation)
        altered['column_interaxes']['SG-T01-01']['source_tick_pair_px'][0][1] += 5
        with self.assertRaisesRegex(ValueError, 'SOURCE_TICK_MISMATCH'):
            qualify_independent_axis_network(replay, existing, altered)

    def test_source_digest_drift_fails_closed(self):
        replay, existing, observation = evidence()
        altered = copy.deepcopy(observation)
        altered['source_raster_pixel_sha256']['TAV-01S'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'SOURCE_RASTER_DRIFT'):
            qualify_independent_axis_network(replay, existing, altered)

    def test_measure_classification_separated_from_source_mappings(self):
        report = qualify_independent_axis_network(*evidence())
        self.assertEqual(report['excluded_measurements'], {'SG-T02-03': 'BALCONY_PROJECTION_LENGTH', 'SG-T02-04': 'BEAM_CROSS_SECTION_HEIGHT'})
        self.assertEqual(report['reviewed_location_count'], 7)
        self.assertEqual(report['primary_anchor_count'], 0)
        self.assertFalse(report['authority']['canonical_geometry_authorized'])
        self.assertFalse(report['authority']['canonical_write_authorized'])
        self.assertFalse(report['authority']['engineering_authority_authorized'])

    @unittest.skipUnless(os.environ.get("CEW_CAL01_STRUCTURAL_EVIDENCE_ROOT"), "frozen source rasters not supplied")
    def test_original_raster_and_reference_crop_pixel_integrity(self):
        import cv2
        _, _, source_review = evidence()
        base = Path(os.environ["CEW_CAL01_STRUCTURAL_EVIDENCE_ROOT"])
        for source_id in ("TAV-01S", "TAV-02S"):
            img = cv2.imread(str(base / f"{source_id}-primary-300dpi.png"), cv2.IMREAD_GRAYSCALE)
            self.assertIsNotNone(img)
            h, w = img.shape
            digest = hashlib.sha256(f"{w}x{h}|GRAY|".encode("ascii") + img.tobytes()).hexdigest()
            self.assertEqual(digest, source_review["source_raster_pixel_sha256"][source_id])
            if source_id == "TAV-01S":
                ext = source_review["non_column_interaxis"]["SG-T01-02"]
                l, t, r, b = ext["evidence_source_bounds_px"]
                cr = img[t:b, l:r]
                ch, cw = cr.shape
                crop_digest = hashlib.sha256(f"{cw}x{ch}|GRAY|".encode("ascii") + cr.tobytes()).hexdigest()
                self.assertEqual(crop_digest, ext["evidence_unmodified_crop_pixel_sha256"])

    def test_replay_determinism(self):
        replay, existing, observation = evidence()
        left = qualify_independent_axis_network(replay, existing, observation)
        right = qualify_independent_axis_network(copy.deepcopy(replay), copy.deepcopy(existing), copy.deepcopy(observation))
        self.assertEqual(left, right)
        self.assertTrue(left['review_digest'].startswith('sha256:'))


if __name__ == '__main__':
    unittest.main()