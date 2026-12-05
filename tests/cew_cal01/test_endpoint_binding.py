import unittest
import os
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None

from experiments.cew_cal01.structural_grid_endpoint_binding import (
    detect_perpendicular_ticks, bind_candidate_to_ticks, compare_legacy_endpoints,
    chain_ratio_check, classify_reviewed_relation, discover_reviewed_endpoint_bindings,
)


class SourceEndpointBindingTests(unittest.TestCase):
    @unittest.skipIf(np is None, "numpy not installed in contract-only runner")
    def test_detect_distinct_perpendicular_markers_not_text_noise(self):
        gray=np.full((320,160),255,dtype=np.uint8)
        gray[20:290,64:66]=80
        for y in (35,120,255):
            gray[y:y+2,43:91]=40
        gray[188:196,78:89]=30  # numeric annotation far from tick strip
        points=detect_perpendicular_ticks(gray,axis="VERTICAL",cross_strip=[42,76],axis_window=[0,320],threshold=145,min_ink=27,min_separation=50)
        self.assertEqual(len(points),3)
        self.assertTrue(all(abs(p["axis_coordinate_px"]-q)<=2 for p,q in zip(points,(35,120,255))))

    def test_match_only_bracketing_consecutive_ticks(self):
        ticks=[{"axis_coordinate_px":x,"ink_score":40} for x in (100,450,900)]
        result=bind_candidate_to_ticks(text_bbox=[200,500,240,550],axis="VERTICAL",ticks=ticks,cross_coordinate_px=50)
        self.assertEqual([p[1] for p in result["endpoint_coords_px"]], [450,900])
        self.assertEqual(result["span_px"],450)
        self.assertEqual(result["binding_status"],"SOURCE_TICK_PAIR_OBSERVED")
        self.assertEqual(bind_candidate_to_ticks(text_bbox=[200,950,240,980],axis="VERTICAL",ticks=ticks,cross_coordinate_px=50)["binding_status"],"NO_BRACKETING_TICKS")

    def test_legacy_misassignment_cannot_qualify(self):
        actual=[[486,6308],[486,7806]]
        legacy=[[724,6966],[724,7134]]
        self.assertFalse(compare_legacy_endpoints(actual,legacy,tolerance_px=12)["consistent"])
        self.assertTrue(compare_legacy_endpoints(actual,[[485,6307],[486,7807]])["consistent"])

    def test_scale_ratio_is_diagnostic_not_calibration(self):
        rows=[{"review_id":"a","value_m":6.25,"span_px":1498},{"review_id":"b","value_m":4.95,"span_px":1170}]
        ok=chain_ratio_check(rows,max_relative_spread=0.03)
        self.assertEqual(ok["status"],"SOURCE_PIXEL_RATIO_CONSISTENT_DIAGNOSTIC_ONLY")
        self.assertFalse(ok["calibration_authorized"])
        poor=chain_ratio_check(rows + [{"review_id":"c","value_m":2,"span_px":529}],max_relative_spread=0.03)
        self.assertEqual(poor["status"],"SOURCE_PIXEL_RATIO_INCONSISTENT_HOLD")

    def test_semantics_do_not_promote_balcony_or_beam(self):
        self.assertEqual(classify_reviewed_relation("BALCONY_PROJECTION_LENGTH"),"LINEAR_NON_GRID")
        self.assertEqual(classify_reviewed_relation("BEAM_CROSS_SECTION_HEIGHT"),"SECTION_EXCLUDED")
        self.assertEqual(classify_reviewed_relation("STRUCTURAL_GRID_LINEAR_DIMENSION"),"LINEAR_REFERENCE_IDENTIFICATION_PENDING")

    @unittest.skipUnless(os.environ.get("CEW_CAL01_STRUCTURAL_EVIDENCE_ROOT"), "source raster artifact not supplied")
    def test_exact_frozen_source_replay(self):
        root=Path(os.environ["CEW_CAL01_STRUCTURAL_EVIDENCE_ROOT"])
        receipts=Path(os.environ["CEW_CAL01_RECEIPT_ROOT"])
        first=discover_reviewed_endpoint_bindings(raster_root=root,discovery_root=root/"discovery",receipt_root=receipts)
        again=discover_reviewed_endpoint_bindings(raster_root=root,discovery_root=root/"discovery",receipt_root=receipts)
        self.assertEqual(first["evidence_sha256"],again["evidence_sha256"])
        self.assertEqual(first["reviewed_location_count"],7)
        self.assertEqual(first["graphic_tick_pair_observed_count"],5)
        self.assertEqual(first["machine_legacy_disagreement_count"],2)
        self.assertEqual(first["tav02_shared_chain"]["source_pixel_ratio_check"]["status"],"SOURCE_PIXEL_RATIO_CONSISTENT_DIAGNOSTIC_ONLY")
        self.assertTrue(first["tav02_shared_chain"]["shared_terminal_tick"])
        self.assertEqual(first["authority"]["primary_anchor_count"],0)
        self.assertFalse(first["authority"]["canonical_write_authorized"])
        self.assertFalse(first["authority"]["structural_identity_authorized"])

    @unittest.skipIf(np is None, "numpy not installed in contract-only runner")
    def test_invalid_windows_fail_closed(self):
        img=np.full((100,100),255,dtype=np.uint8)
        with self.assertRaises(ValueError):
            detect_perpendicular_ticks(img,axis="VERTICAL",cross_strip=[50,150],axis_window=[0,100],threshold=170,min_ink=20,min_separation=5)

if __name__=='__main__':unittest.main()