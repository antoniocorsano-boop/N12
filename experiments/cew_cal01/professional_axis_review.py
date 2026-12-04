"""CEW-CAL-01 — controlled review packet; does not issue professional approval.

The five column axis matches already present in primary-source reconciliation v2
are carried into an inspectable per-relation checklist. The packet must remain
unsigned, non-fit-eligible and noncanonical until a professional supplies five
explicit review decisions; an unqualified 'proceed' is not a decision.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from typing import Any, Mapping

EXPECTED = {
    "SG-T01-01": ("TAV-01S", 4.05, [18, 19], [[1024,5726],[1024,6686]], "VERTICAL"),
    "SG-T01-02": ("TAV-01S", 2.00, [8, 4], [[6346,11837],[6875,11837]], "HORIZONTAL"),
    "SG-T02-01": ("TAV-02S", 4.95, [32, 33], [[486,7806],[486,8976]], "VERTICAL"),
    "SG-T02-02": ("TAV-02S", 6.25, [31, 32], [[486,6308],[486,7806]], "VERTICAL"),
    "SG-T02-05": ("TAV-02S", 5.60, [9, 1], [[4828,3946],[6150,3946]], "HORIZONTAL"),
}
EXCLUDED = {"SG-T02-03": "BALCONY_PROJECTION_LENGTH", "SG-T02-04": "BEAM_CROSS_SECTION_HEIGHT"}
RASTER_SHA = {
    "TAV-01S": "4f29df671e2f641315ad23a1e01ce3d5271b8a3aba8674c5aaae0269c02559a0",
    "TAV-02S": "8f8a66a3d158b2d6ee64d9f9d64c7fd63122fef528eab05d22babd8916b7b82c",
}
IMAGE_NAME = {
    "SG-T01-01": "SG-T01-01_source_review.png",
    "SG-T01-02": "SG-T01-02_source_review.png",
    "SG-T02-01": "SG-T02-01_source_review.png",
    "SG-T02-02": "SG-T02-02_source_review.png",
    "SG-T02-05": "SG-T02-05_source_review.png",
}


def _digest(body: Mapping[str, Any]) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",",":")).encode("utf-8")).hexdigest()


def build_review_packet(reconciliation: Mapping[str, Any],
                        replay: Mapping[str, Any],
                        continuity: Mapping[str, Any],
                        receipts: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Fail closed on mismatched source, value, tick coordinates, or authority."""
    if reconciliation.get("confirmed_documental_column_interaxis_count") != 5 or reconciliation.get("primary_anchor_count") != 0:
        raise ValueError("DOCUMENTAL_NETWORK_OR_ANCHOR_DRIFT")
    if reconciliation.get("exclusions") != EXCLUDED or reconciliation.get("independent_professional_engineering_signoff") is not False:
        raise ValueError("EXCLUDED_MEASUREMENT_OR_SIGNOFF_DRIFT")
    for flag in ("canonical_geometry_authorized", "canonical_write_authorized", "metric_calibration_authorized", "engineering_authority_authorized"):
        if reconciliation.get("authority",{}).get(flag) is not False:
            raise ValueError("UNAUTHORIZED_METRIC_OR_ENGINEERING_AUTHORITY")
    if reconciliation.get("cross_sheet_equivalence_authorized") is not False:
        raise ValueError("UNAUTHORIZED_CROSS_SHEET_EQUIVALENCE")
    if reconciliation.get("reconciliation_digest") != _digest({k:v for k,v in reconciliation.items() if k != "reconciliation_digest"}):
        raise ValueError("RECONCILIATION_CONTENT_DRIFT")
    if replay.get("source_pixel_digests") != RASTER_SHA or continuity.get("source_raster_pixel_sha256") != RASTER_SHA["TAV-01S"]:
        raise ValueError("PRIMARY_RASTER_PROVENANCE_DRIFT")
    if continuity.get("new_source_visual_association",{}).get("source_tick_order_column_numbers") != [8,4]:
        raise ValueError("UPPER_WING_COLUMN_IDENTITY_DRIFT")
    if continuity.get("new_source_visual_association",{}).get("source_tick_pair_px") != EXPECTED["SG-T01-02"][3]:
        raise ValueError("UPPER_WING_SOURCE_TICK_DRIFT")
    if len(reconciliation.get("interaxes",[])) != 5 or len(replay.get("reviewed_relations",[])) != 7:
        raise ValueError("SOURCE_REVIEW_INVENTORY_DRIFT")
    source_rows = {r["review_id"]:r for r in replay["reviewed_relations"]}
    if len(source_rows) != 7 or {r:source_rows[r].get("property") for r in EXCLUDED} != EXCLUDED:
        raise ValueError("MISSING_EXCLUDED_SOURCE_ITEMS")
    if len(receipts) != 7 or set(receipts) != set(source_rows):
        raise ValueError("PRIMARY_HUMAN_REVIEW_RECEIPT_SET_DRIFT")
    rows = []
    for raw in sorted(reconciliation["interaxes"], key=lambda v:v["review_id"]):
        id = raw["review_id"]
        if id not in EXPECTED or id in {r["review_id"] for r in rows}:
            raise ValueError("UNEXPECTED_OR_DUPLICATED_INTERAXIS")
        source, value, pillar_ids, ticks, direction = EXPECTED[id]
        if (raw.get("source_id") != source or raw.get("value_m") != value or raw.get("column_axis_numbers_in_tick_order") != pillar_ids or raw.get("source_tick_pair_px") != ticks):
            raise ValueError("DOCUMENTAL_RELATION_MISMATCH:"+id)
        observed = source_rows[id]
        if (observed.get("source") != source or observed.get("reviewed_value_m") != value or observed.get("binding",{}).get("endpoint_coords_px") != ticks or observed.get("orientation") != direction):
            raise ValueError("PRIMARY_SOURCE_TICK_OR_ORIENTATION_MISMATCH:"+id)
        receipt = receipts[id]
        human_value = receipt.get("value",{}).get("length_m", receipt.get("human_reading"))
        if (receipt.get("review_id") != id or float(human_value) != value or receipt.get("primary_anchor_authorized") is not False):
            raise ValueError("HUMAN_OCR_RECEIPT_MISMATCH:"+id)
        rows.append({
          "review_id":id,"source_id":source,"source_raster_pixel_sha256":RASTER_SHA[source],
          "documented_value_m":value,"candidate_column_numbers_in_tick_order":pillar_ids,
          "observed_source_tick_pair_px":ticks,"source_dimension_orientation":direction,
          "primary_ocr_receipt":f"governance/cew-cal01/CEW_CAL01_PRIMARY_VISUAL_CLASSIFICATION_{id.replace('-','_')}_v1.json",
          "source_visualization":IMAGE_NAME[id],
          "source_interpretation_state":"SOURCE_CORROBORATED_CANDIDATE",
          "professional_decision":"PENDING",
          "professional_corrected_column_numbers":None,
          "professional_review_evidence":None,
          "professional_reviewer_identity":None,
          "professional_review_timestamp":None,
          "calibration_eligible":False,"canonical_geometry_authorized":False,
          "engineering_authority_authorized":False,"primary_anchor_authorized":False
        })
    if {r['review_id'] for r in rows} != set(EXPECTED):
        raise ValueError("INCOMPLETE_INTERAXIS_REVIEW_SET")
    shared=next(x for x in rows if x["review_id"]=="SG-T02-02")['observed_source_tick_pair_px'][1]
    another=next(x for x in rows if x["review_id"]=="SG-T02-01")['observed_source_tick_pair_px'][0]
    if shared != another or shared != [486,7806] or abs(6.25+4.95-11.20)>1e-8:
        raise ValueError("TAV02_SHARED_AXIS_NETWORK_DRIFT")
    packet={
      "schema":"CEW_CAL01_INDEPENDENT_PROFESSIONAL_COLUMN_AXIS_REVIEW_v1",
      "program":"CEW-CAL-01", "work_unit":"CEW-PROF-AXIS-01",
      "source_reconciliation":"governance/cew-cal01/CEW_CAL01_DOCUMENTED_AXIS_RECONCILIATION_v2.json",
      "source_reconciliation_digest":reconciliation["reconciliation_digest"],
      "frozen_source_raster_pixel_sha256":deepcopy(RASTER_SHA),
      "review_scope":"FIVE_SOURCE_CORROBORATED_COLUMN_NUMBER_AND_AXIS_ASSOCIATIONS",
      "review_status":"AWAITING_EXPLICIT_PROFESSIONAL_DECISIONS",
      "professional_signoff_collected":False,
      "review_unit":"ONE_GRAPHIC_INTERAXIS_PER_DECISION",
      "cases":rows,
      "shared_chain_validation":{"source":"TAV-02S","column_numbers":[31,32,33],"candidate_interaxes_m":[6.25,4.95],"documented_total_m":11.20,"shared_tick_px":[486,7806],"professional_confirmation":"PENDING"},
      "other_documented_measurements":deepcopy(EXCLUDED),
      "outstanding_review_count":5,
      "authority":{"primary_anchor_count":0,"metric_calibration_authorized":False,"canonical_geometry_authorized":False,"canonical_write_authorized":False,"cross_sheet_equivalence_authorized":False,"m0g_authorized":False,"engineering_authority_effect":"NONE"},
      "next_gate":"RECORD_FIVE_EXPLICIT_HUMAN_COLUMN_ID_DECISIONS_THEN_INDEPENDENT_QUALIFICATION_NO_AUTOMATIC_METRIC_FIT"
    }
    packet["packet_digest"]=_digest(packet)
    return packet


def validate_unapproved_packet(packet: Mapping[str,Any]) -> None:
    if packet.get("review_status") != "AWAITING_EXPLICIT_PROFESSIONAL_DECISIONS":
        raise ValueError("UNAUTHORIZED_PROFESSIONAL_APPROVAL")
    if packet.get("professional_signoff_collected") is not False or packet.get("outstanding_review_count") != 5:
        raise ValueError("UNAUTHORIZED_PROFESSIONAL_APPROVAL")
    if len(packet.get("cases",[])) != 5 or any(row.get("professional_decision") != "PENDING" for row in packet["cases"]):
        raise ValueError("UNAUTHORIZED_PROFESSIONAL_APPROVAL")
    for row in packet["cases"]:
        if row.get("professional_reviewer_identity") is not None or row.get("professional_review_timestamp") is not None:
            raise ValueError("UNAUTHORIZED_PROFESSIONAL_APPROVAL")
        if any(row.get(k) is not False for k in ("calibration_eligible","canonical_geometry_authorized","engineering_authority_authorized","primary_anchor_authorized")):
            raise ValueError("METRIC_AUTHORITY_NOT_CLOSED")
    auth=packet.get("authority",{})
    if auth.get("primary_anchor_count")!=0 or any(auth.get(k) is not False for k in ("metric_calibration_authorized","canonical_geometry_authorized","canonical_write_authorized","cross_sheet_equivalence_authorized","m0g_authorized")):
        raise ValueError("METRIC_AUTHORITY_NOT_CLOSED")
    if packet.get("packet_digest")!=_digest({k:v for k,v in packet.items() if k!="packet_digest"}):
        raise ValueError("REVIEW_PACKET_CONTENT_DRIFT")