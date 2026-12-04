import copy
import json
import unittest
from pathlib import Path

from experiments.cew_cal01.professional_axis_review import build_review_packet, validate_unapproved_packet

ROOT=Path(__file__).resolve().parents[2]
GOV=ROOT/'governance'/'cew-cal01'
RECEIPTS=GOV

def inputs():
    reconc=json.loads((GOV/'CEW_CAL01_DOCUMENTED_AXIS_RECONCILIATION_v2.json').read_text(encoding='utf-8'))
    replay=json.loads((GOV/'CEW_CAL01_STRUCTURAL_ENDPOINT_SOURCE_REPLAY_v1.json').read_text(encoding='utf-8'))
    witness=json.loads((GOV/'CEW_CAL01_TAV01_FULL_SHEET_AXIS_CONTINUITY_v1.json').read_text(encoding='utf-8'))
    receipts={}
    for p in RECEIPTS.glob('CEW_CAL01_PRIMARY_VISUAL_CLASSIFICATION_SG_*_v1.json'):
        row=json.loads(p.read_text(encoding='utf-8'));receipts[row['review_id']]=row
    return reconc,replay,witness,receipts

class ProfessionalColumnAxisReviewTests(unittest.TestCase):
    def test_five_separately_reviewable_cases_no_automatic_acceptance(self):
        packet=build_review_packet(*inputs())
        validate_unapproved_packet(packet)
        self.assertEqual(len(packet['cases']),5)
        self.assertTrue(all(x['professional_decision']=='PENDING' for x in packet['cases']))
        self.assertFalse(packet['professional_signoff_collected'])
        self.assertEqual(packet['authority']['primary_anchor_count'],0)

    def test_all_five_pillar_pairs_values_exact_as_primary(self):
        packet=build_review_packet(*inputs())
        expect={'SG-T01-01':(4.05,[18,19]),'SG-T01-02':(2,[8,4]),'SG-T02-01':(4.95,[32,33]),'SG-T02-02':(6.25,[31,32]),'SG-T02-05':(5.6,[9,1])}
        self.assertEqual({x['review_id']:(x['documented_value_m'],x['candidate_column_numbers_in_tick_order']) for x in packet['cases']},expect)

    def test_same_numeric_text_is_not_its_identity(self):
        recon,replay,continuity,receipts=inputs()
        v=copy.deepcopy(replay)
        row=next(x for x in v['reviewed_relations'] if x['review_id']=='SG-T01-02')
        row['binding']['endpoint_coords_px'][1][0]+=1
        with self.assertRaisesRegex(ValueError,'PRIMARY_SOURCE_TICK_OR_ORIENTATION_MISMATCH'):
            build_review_packet(recon,v,continuity,receipts)

    def test_full_sheet_wing_axis_id_cannot_be_substituted(self):
        recon,replay,continuity,receipts=inputs()
        c=copy.deepcopy(continuity);c['new_source_visual_association']['source_tick_order_column_numbers']=[8,7]
        with self.assertRaisesRegex(ValueError,'UPPER_WING_COLUMN_IDENTITY_DRIFT'):
            build_review_packet(recon,replay,c,receipts)

    def test_raster_sha_drift_rejected(self):
        recon,replay,continuity,receipts=inputs()
        v=copy.deepcopy(replay);v['source_pixel_digests']['TAV-01S']='0'*64
        with self.assertRaisesRegex(ValueError,'PRIMARY_RASTER_PROVENANCE_DRIFT'):
            build_review_packet(recon,v,continuity,receipts)

    def test_ocr_receipt_drift_rejected(self):
        recon,replay,continuity,receipts=inputs()
        r=copy.deepcopy(receipts);r['SG-T02-01']['human_reading']='0.01'
        r['SG-T02-01']['value']['length_m']=0.01
        with self.assertRaisesRegex(ValueError,'HUMAN_OCR_RECEIPT_MISMATCH'):
            build_review_packet(recon,replay,continuity,r)

    def test_reconciliation_digest_drift_rejected(self):
        recon,replay,continuity,receipts=inputs()
        r=copy.deepcopy(recon);r['interaxes'][0]['value_m']=400
        with self.assertRaisesRegex(ValueError,'RECONCILIATION_CONTENT_DRIFT'):
            build_review_packet(r,replay,continuity,receipts)

    def test_chain_shared_axis_and_balcony_beam_separate(self):
        packet=build_review_packet(*inputs())
        chain=packet['shared_chain_validation']
        self.assertEqual(chain['shared_tick_px'],[486,7806])
        self.assertAlmostEqual(sum(chain['candidate_interaxes_m']),chain['documented_total_m'])
        self.assertEqual(set(packet['other_documented_measurements']),{'SG-T02-03','SG-T02-04'})

    def test_unilateral_signoff_injection_fails(self):
        packet=build_review_packet(*inputs())
        packet['cases'][0]['professional_decision']='CONFIRMED'
        with self.assertRaisesRegex(ValueError,'UNAUTHORIZED_PROFESSIONAL_APPROVAL'):
            validate_unapproved_packet(packet)

    def test_automatic_calibration_injection_fails(self):
        packet=build_review_packet(*inputs())
        packet['authority']['metric_calibration_authorized']=True
        with self.assertRaisesRegex(ValueError,'METRIC_AUTHORITY_NOT_CLOSED'):
            validate_unapproved_packet(packet)

    def test_deterministic_digest(self):
        a=build_review_packet(*inputs());b=build_review_packet(*inputs());self.assertEqual(a,b)
        a['review_scope']='OTHER'
        with self.assertRaisesRegex(ValueError,'REVIEW_PACKET_CONTENT_DRIFT'):
            validate_unapproved_packet(a)

if __name__=='__main__':unittest.main()