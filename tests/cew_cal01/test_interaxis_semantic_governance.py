import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GOV = ROOT / "governance" / "cew-cal01"


class TestColumnInteraxisHumanGovernance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = json.loads((GOV / "CEW_CAL01_COLUMN_INTERAXIS_HUMAN_CONFIRMATION_v1.json").read_text(encoding="utf-8"))
        cls.summary = json.loads((GOV / "CEW_CAL01_STRUCTURAL_GRID_PRIMARY_SOURCE_RESULT_v1.json").read_text(encoding="utf-8"))
        cls.checkpoint = json.loads((GOV / "CEW_CAL01_STRUCTURAL_ENDPOINT_CHECKPOINT_v1.json").read_text(encoding="utf-8"))

    def test_five_confirmed_interaxes_have_source_ticks_and_no_named_axes(self):
        rows = self.receipt["confirmed_relations"]
        expected = {"SG-T01-01": 4.05, "SG-T01-02": 2.00, "SG-T02-01": 4.95, "SG-T02-02": 6.25, "SG-T02-05": 5.60}
        self.assertEqual({r["review_id"]: r["documented_value_m"] for r in rows}, expected)
        self.assertTrue(all(len(r["source_tick_pair_px"]) == 2 for r in rows))
        self.assertTrue(all(r["column_axis_id_a"] is None and r["column_axis_id_b"] is None for r in rows))
        self.assertTrue(all(r["primary_anchor_authorized"] is False for r in rows))
        self.assertEqual(self.receipt["confirmed_semantic_class"], "COLUMN_AXIS_TO_COLUMN_AXIS_SPACING")

    def test_balcony_and_beam_section_remain_excluded(self):
        excluded = {r["review_id"]: r["reason"] for r in self.receipt["excluded_relations"]}
        self.assertEqual(set(excluded), {"SG-T02-03", "SG-T02-04"})
        groups = {r["review_group_id"]: r for source in self.summary["sources"] for r in source["candidate_location_groups"]}
        self.assertEqual(groups["SG-T02-03"]["property"], "BALCONY_PROJECTION_LENGTH")
        self.assertEqual(groups["SG-T02-04"]["property"], "BEAM_CROSS_SECTION_HEIGHT")
        self.assertEqual(groups["SG-T02-04"]["calibration_role"], "SECTION_MEASURE")

    def test_full_sheet_correction_preserves_old_receipt_and_source_trace(self):
        rows = self.receipt["confirmed_relations"]
        groups = {r["review_group_id"]: r for source in self.summary["sources"] for r in source["candidate_location_groups"]}
        self.assertEqual(len(rows), 5)
        for row in rows:
            group = groups[row["review_id"]]
            self.assertEqual(group["source_tick_pair_px"], row["source_tick_pair_px"])
            self.assertEqual(group["human_interaxis_semantics"], "COLUMN_AXIS_TO_COLUMN_AXIS_SPACING")
            self.assertFalse(group["eligible_for_structural_grid_spacing"])
            self.assertFalse(group["eligible_for_metric_calibration"])
            self.assertFalse(group["primary_anchor_authorized"])
        corrected = groups["SG-T01-02"]
        self.assertEqual(corrected["human_reading"], "2.00 m")
        self.assertEqual(corrected["source_visual_column_numbers"], [8, 4])
        self.assertEqual(corrected["second_pillar_number"], 4)
        self.assertEqual(corrected["source_independent_qualification"], "FULL_SHEET_WING_COLUMN_8_TO_COLUMN_4_CORROBORATED_V2")
        self.assertEqual(corrected["previous_narrow_crop_classification"], "COLUMN_AXIS_8_TO_UNIDENTIFIED_OUTBOARD_REFERENCE_HOLD")
        receipt = json.loads((GOV / "CEW_CAL01_DOCUMENTED_AXIS_RECONCILIATION_v2.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["confirmed_documental_column_interaxis_count"], 5)
        self.assertEqual(receipt["unidentified_outboard_reference_count"], 0)
        self.assertEqual(receipt["primary_anchor_count"], 0)
        review = self.summary["human_review"]
        self.assertTrue(review["original_general_interaxis_human_statement_preserved"])
        self.assertEqual(review["original_general_interaxis_candidate_count"], 5)
        self.assertEqual(review["column_interaxis_semantics_confirmed_count"], 5)
        self.assertEqual(review["column_axis_to_external_reference_count"], 0)
        self.assertEqual(review["structural_grid_spacing_promoted_count"], 0)

    def test_closed_geometry_and_source_axis_identity(self):
        self.assertEqual(self.checkpoint["blocked"]["primary_anchor_count"], 0)
        self.assertFalse(self.checkpoint["blocked"]["grid_axis_endpoints_verified"])
        self.assertFalse(self.checkpoint["blocked"]["canonical_geometry_authorized"])
        self.assertFalse(self.checkpoint["blocked"]["canonical_write_authorized"])
        self.assertFalse(self.checkpoint["blocked"]["metric_calibration_authorized"])
        self.assertFalse(self.summary["authority"]["m0g_authorized"])
        self.assertEqual(self.summary["cross_sheet"]["cross_sheet_relation_count"], 0)
        self.assertEqual(self.receipt["limits"]["primary_anchor_count"], 0)
        self.assertFalse(self.receipt["limits"]["grid_axis_endpoints_verified"])


if __name__ == "__main__":
    unittest.main()
