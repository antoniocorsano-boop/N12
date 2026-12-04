import json
import os
from pathlib import Path
import unittest
from xyz01_source_audit import audit_pdf, classify_visual_review, build_inventory_increment, EXPECTED_TAV5_SHA256

ROOT = Path(__file__).resolve().parent.parent
PDF = Path(os.environ.get('CEW_XYZ01_PRIMARY_TAV5', ROOT / 'source/tav5-primary.pdf'))

@unittest.skipUnless(PDF.exists(), "frozen TAV5 primary PDF not mounted")
class SourceAudit(unittest.TestCase):
    def test_exact_frozen_source_and_page(self):
        r=audit_pdf(PDF)
        self.assertEqual(r['source_content_sha256'],EXPECTED_TAV5_SHA256)
        self.assertEqual(r['source_bytes'],744562)
        self.assertEqual(r['page_count'],1)
        self.assertEqual(r['pages'][0]['native_text_characters'],0)

    def test_wrong_digest_is_refused(self):
        with self.assertRaisesRegex(ValueError,'SOURCE_SHA256_MISMATCH'):
            audit_pdf(PDF,'f'*64)

    def test_visual_role_does_not_promote_z(self):
        r=classify_visual_review(audit_pdf(PDF),'STRUCTURAL_PLAN','TAV5_P0_RENDER_VISUAL_EXAMINATION_2026-12-04')
        self.assertEqual(r['pages'][0]['page_role'],'STRUCTURAL_PLAN')
        self.assertFalse(r['z_datum_documented'])
        self.assertFalse(r['metric_calibration_authorized'])

    def test_role_unrecognized_refused(self):
        with self.assertRaisesRegex(ValueError,'UNKNOWN_DRAWING_ROLE'):
            classify_visual_review(audit_pdf(PDF),'CERTIFIED_ELEVATIONS','any')

    def test_source_must_be_in_frozen_inventory(self):
        r=audit_pdf(PDF)
        with self.assertRaisesRegex(ValueError,'SOURCE_NOT_IN_FROZEN_INVENTORY'):
            build_inventory_increment([],r)

    def test_partial_review_never_means_missing_vertical_evidence(self):
        r=classify_visual_review(audit_pdf(PDF),'STRUCTURAL_PLAN','TAV5_P0_RENDER_VISUAL_EXAMINATION_2026-12-04')
        inventory=[{'path':r['source_path']}] + [{'path':f'pending-{i}.pdf'} for i in range(17)]
        out=build_inventory_increment(inventory,r)
        self.assertEqual(out['pdfs_content_inspected'],1)
        self.assertEqual(out['pdfs_pending_content_inspection'],17)
        self.assertTrue(out['remaining_sources_do_not_equal_absent_evidence'])
        self.assertEqual(out['qualified_xyz_nodes'],0)


class PureContract(unittest.TestCase):
    def test_primary_content_hash_is_frozen(self):
        self.assertEqual(len(EXPECTED_TAV5_SHA256),64)

    def test_no_model_promotion_from_unreviewed_audit(self):
        from xyz01_source_audit import build_inventory_increment
        r={'source_path':'archive/documentazione_originaria/tavola 5.pdf','archive_commit':'78c20a52db4f391ce0d13b9705b9f04737e218c9','source_content_sha256':EXPECTED_TAV5_SHA256,'z_datum_documented':False}
        outcome=build_inventory_increment([{'path':r['source_path']}],r)
        self.assertEqual(outcome['qualified_xyz_nodes'],0)
        self.assertFalse(outcome['metric_calibration_authorized'])

if __name__=='__main__':unittest.main()