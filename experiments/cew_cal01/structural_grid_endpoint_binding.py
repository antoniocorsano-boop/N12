"""Conservative, source-raster-only dimension tick discovery for CEW-CAL-01.

This module observes graphic terminal ticks; it does not identify structural
objects, establish metric anchors, fit a transform or authorize engineering data.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from statistics import median
from typing import Any

FROZEN_SOURCE_COMMIT = "78c20a52db4f391ce0d13b9705b9f04737e218c9"
SOURCE_PDF_SHA256 = {
    "TAV-01S": "abd6061c305f2e7222f04659f519d7ee73ed0759b815ac994ff66215f060fec8",
    "TAV-02S": "cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f",
}
SOURCE_PIXEL_SHA256 = {
    "TAV-01S": "4f29df671e2f641315ad23a1e01ce3d5271b8a3aba8674c5aaae0269c02559a0",
    "TAV-02S": "8f8a66a3d158b2d6ee64d9f9d64c7fd63122fef528eab05d22babd8916b7b82c",
}

# Review corridors localized visually on the *frozen source* rasters.
# These are source pixel coordinates, NOT structural axes or calibration inputs.
CORRIDORS = {
    "TAV-01S-EXT-V": {"source_id": "TAV-01S", "axis": "VERTICAL", "cross_strip": [980, 1050], "axis_window": [5400, 6850], "cross_coordinate_px": 1024, "min_ink": 38},
    "TAV-01S-EXT-H": {"source_id": "TAV-01S", "axis": "HORIZONTAL", "cross_strip": [11820, 11860], "axis_window": [6000, 7200], "cross_coordinate_px": 11837, "min_ink": 28},
    "TAV-02S-CHAIN-V": {"source_id": "TAV-02S", "axis": "VERTICAL", "cross_strip": [440, 510], "axis_window": [5100, 9300], "cross_coordinate_px": 486, "min_ink": 34},
    "TAV-02S-EXT-H": {"source_id": "TAV-02S", "axis": "HORIZONTAL", "cross_strip": [3910, 4000], "axis_window": [4600, 6400], "cross_coordinate_px": 3946, "min_ink": 32},
}

REVIEW_BINDINGS = {
    "SG-T01-01": {"corridor": "TAV-01S-EXT-V", "machine_token": "4.90"},
    "SG-T01-02": {"corridor": "TAV-01S-EXT-H", "machine_token": "2.00"},
    "SG-T02-01": {"corridor": "TAV-02S-CHAIN-V", "machine_token": "5.67"},
    "SG-T02-02": {"corridor": "TAV-02S-CHAIN-V", "machine_token": "6.25"},
    "SG-T02-05": {"corridor": "TAV-02S-EXT-H", "machine_token": "5.60"},
}


def detect_perpendicular_ticks(gray: np.ndarray, *, axis: str, cross_strip: list[int], axis_window: list[int], threshold: int = 160, min_ink: int = 30, min_separation: int = 100) -> list[dict[str, int]]:
    """Detect perpendicular strokes crossing a known source-image dimension corridor."""
    if gray.ndim != 2 or axis not in ("VERTICAL", "HORIZONTAL"):
        raise ValueError("CAL01_ENDPOINT_IMAGE_OR_AXIS_INVALID")
    if len(cross_strip) != 2 or len(axis_window) != 2 or min_separation < 1 or min_ink < 1 or not 1 <= threshold <= 254:
        raise ValueError("CAL01_ENDPOINT_WINDOW_INVALID")
    c0, c1 = map(int, cross_strip)
    a0, a1 = map(int, axis_window)
    cross_bound, axis_bound = (gray.shape[1], gray.shape[0]) if axis == "VERTICAL" else (gray.shape[0], gray.shape[1])
    if not (0 <= c0 < c1 <= cross_bound and 0 <= a0 < a1 <= axis_bound):
        raise ValueError("CAL01_ENDPOINT_WINDOW_OUT_OF_FRAME")
    roi = gray[a0:a1, c0:c1] if axis == "VERTICAL" else gray[c0:c1, a0:a1]
    ink = roi < threshold
    scores = ink.sum(axis=1 if axis == "VERTICAL" else 0)
    candidates = []
    for i in range(2, len(scores) - 2):
        count = int(scores[i])
        if count >= min_ink and count == int(max(scores[i-2:i+3])):
            candidates.append((a0 + i, count))
    selected: list[tuple[int, int]] = []
    for coord, score in sorted(candidates, key=lambda x: (-x[1], x[0])):
        if all(abs(coord - prior) >= min_separation for prior, _ in selected):
            selected.append((coord, score))
    return [{"axis_coordinate_px": int(coord), "ink_score": int(score)} for coord, score in sorted(selected)]


def bind_candidate_to_ticks(*, text_bbox: list[float], axis: str, ticks: list[dict[str, int]], cross_coordinate_px: float) -> dict[str, Any]:
    if len(text_bbox) != 4 or axis not in ("HORIZONTAL", "VERTICAL"):
        raise ValueError("CAL01_ENDPOINT_TEXT_BBOX_INVALID")
    pos = (text_bbox[1] + text_bbox[3]) / 2 if axis == "VERTICAL" else (text_bbox[0] + text_bbox[2]) / 2
    ordered = sorted(ticks, key=lambda x: x["axis_coordinate_px"])
    for first, last in zip(ordered, ordered[1:]):
        a, b = first["axis_coordinate_px"], last["axis_coordinate_px"]
        if a < pos < b:
            points = [[cross_coordinate_px, a], [cross_coordinate_px, b]] if axis == "VERTICAL" else [[a, cross_coordinate_px], [b, cross_coordinate_px]]
            return {"binding_status": "SOURCE_TICK_PAIR_OBSERVED", "endpoint_coords_px": points, "span_px": b - a, "source_marker_scores": [first["ink_score"], last["ink_score"]], "structural_reference_binding_status": "PENDING_OBJECT_IDENTIFICATION", "metric_anchor_authorized": False}
    return {"binding_status": "NO_BRACKETING_TICKS", "structural_reference_binding_status": "PENDING_OBJECT_IDENTIFICATION", "metric_anchor_authorized": False}


def compare_legacy_endpoints(actual: list[list[float]], legacy: list[list[float]], *, tolerance_px: float = 12) -> dict[str, Any]:
    if len(actual) != 2 or len(legacy) != 2:
        return {"consistent": False, "reason": "MISSING_ENDPOINT_PAIR"}
    def distance(a, b):
        return ((a[0]-b[0])**2 + (a[1]-b[1])**2)**0.5
    alternatives = [[distance(actual[i], legacy[i]) for i in (0,1)], [distance(actual[i], legacy[1-i]) for i in (0,1)]]
    best = min(alternatives, key=lambda d: max(d))
    return {"consistent": max(best) <= tolerance_px, "endpoint_displacements_px": [round(x,2) for x in best], "tolerance_px": tolerance_px}


def chain_ratio_check(rows: list[dict[str, Any]], *, max_relative_spread: float = 0.03) -> dict[str, Any]:
    if len(rows) < 2 or not 0 < max_relative_spread < 1:
        return {"status": "INSUFFICIENT_SOURCE_RELATIONS_HOLD", "calibration_authorized": False}
    if any(row["span_px"] <= 0 or row["value_m"] <= 0 for row in rows):
        raise ValueError("CAL01_ENDPOINT_RATIO_INVALID")
    values = [float(row["span_px"]) / float(row["value_m"]) for row in rows]
    spread = (max(values)-min(values))/median(values)
    return {"status": "SOURCE_PIXEL_RATIO_CONSISTENT_DIAGNOSTIC_ONLY" if spread <= max_relative_spread else "SOURCE_PIXEL_RATIO_INCONSISTENT_HOLD", "ratios_px_per_m": [round(v,5) for v in values], "relative_spread": round(spread,6), "tolerance": max_relative_spread, "calibration_authorized": False}


def classify_reviewed_relation(property_name: str) -> str:
    roles = {"STRUCTURAL_GRID_LINEAR_DIMENSION": "LINEAR_REFERENCE_IDENTIFICATION_PENDING", "BALCONY_PROJECTION_LENGTH": "LINEAR_NON_GRID", "BEAM_CROSS_SECTION_HEIGHT": "SECTION_EXCLUDED"}
    if property_name not in roles:
        raise ValueError("CAL01_ENDPOINT_UNKNOWN_SEMANTIC_ROLE")
    return roles[property_name]


def discover_reviewed_endpoint_bindings(*, raster_root: Path, discovery_root: Path, receipt_root: Path) -> dict[str, Any]:
    """Replay source raster tick evidence; never infer structural identities or fit coefficients."""
    import cv2

    raster_root, discovery_root, receipt_root = map(Path,(raster_root,discovery_root,receipt_root))
    rasters={}
    discovers={}
    for source_id, expected in SOURCE_PIXEL_SHA256.items():
        gray=cv2.imread(str(raster_root/f"{source_id}-primary-300dpi.png"),cv2.IMREAD_GRAYSCALE)
        if gray is None:
            raise RuntimeError(f"CAL01_ENDPOINT_SOURCE_MISSING:{source_id}")
        digest=hashlib.sha256(f"{gray.shape[1]}x{gray.shape[0]}|GRAY|".encode("ascii")+gray.tobytes()).hexdigest()
        if digest != expected:
            raise RuntimeError(f"CAL01_ENDPOINT_SOURCE_DIGEST_DRIFT:{source_id}")
        rasters[source_id]=gray
        discovers[source_id]=json.loads((discovery_root/source_id/"structural-grid-dimension-discovery.json").read_text(encoding="utf-8"))
    receipts={}
    for review_id in ("SG-T01-01","SG-T01-02","SG-T02-01","SG-T02-02","SG-T02-03","SG-T02-04","SG-T02-05"):
        path=receipt_root/f"CEW_CAL01_PRIMARY_VISUAL_CLASSIFICATION_{review_id.replace('-', '_')}_v1.json"
        receipt=json.loads(path.read_text(encoding="utf-8"))
        if (receipt["review_id"] != review_id or receipt.get("metric_relation_state") != "PRIMARY_VISUAL_VALIDATED" or receipt.get("primary_anchor_authorized") is not False or receipt.get("eligible_for_metric_calibration") is not False or receipt.get("source_sha256") != SOURCE_PDF_SHA256[receipt["source_document"]] or receipt.get("source_commit") != FROZEN_SOURCE_COMMIT):
            raise RuntimeError(f"CAL01_ENDPOINT_REVIEW_RECEIPT_INVALID:{review_id}")
        receipts[review_id]=receipt
    tick_groups={}
    for name, cfg in CORRIDORS.items():
        tick_groups[name]=detect_perpendicular_ticks(rasters[cfg["source_id"]],axis=cfg["axis"],cross_strip=cfg["cross_strip"],axis_window=cfg["axis_window"],min_ink=cfg["min_ink"])
    rows=[]
    for review_id, receipt in receipts.items():
        role=classify_reviewed_relation(receipt["property"])
        if review_id not in REVIEW_BINDINGS:
            rows.append({"review_id":review_id,"property":receipt["property"],"source":receipt["source_document"],"reviewed_value":receipt["human_reading"],"status":"EXCLUDED_SECTION" if role=="SECTION_EXCLUDED" else "SOURCE_ENDPOINT_PENDING_NON_GRID","source_object_authorized":False,"metric_anchor_authorized":False})
            continue
        spec=REVIEW_BINDINGS[review_id];cfg=CORRIDORS[spec["corridor"]]
        if receipt["source_document"] != cfg["source_id"]:
            raise RuntimeError(f"CAL01_ENDPOINT_RECEIPT_SOURCE_MISMATCH:{review_id}")
        if float(receipt["value"]["length_m"]) <= 0:
            raise RuntimeError(f"CAL01_ENDPOINT_VALUE_INVALID:{review_id}")
        cand=next((x for x in discovers[cfg["source_id"]]["candidates"] if x["normalized_metric_text"]==spec["machine_token"]),None)
        if cand is None:
            raise RuntimeError(f"CAL01_ENDPOINT_DISCOVERY_CANDIDATE_MISSING:{review_id}")
        human_bbox=receipt.get("source_bbox_union_px") or receipt.get("source_bbox_px")
        if not human_bbox or len(human_bbox)!=4:
            raise RuntimeError(f"CAL01_ENDPOINT_RECEIPT_BBOX_MISSING:{review_id}")
        intersect_w=max(0,min(human_bbox[2],cand["bbox_px"][2])-max(human_bbox[0],cand["bbox_px"][0]))
        intersect_h=max(0,min(human_bbox[3],cand["bbox_px"][3])-max(human_bbox[1],cand["bbox_px"][1]))
        cand_area=(cand["bbox_px"][2]-cand["bbox_px"][0])*(cand["bbox_px"][3]-cand["bbox_px"][1])
        if cand_area<=0 or intersect_w*intersect_h/cand_area<0.7:
            raise RuntimeError(f"CAL01_ENDPOINT_RECEIPT_BBOX_DRIFT:{review_id}")
        bound=bind_candidate_to_ticks(text_bbox=cand["bbox_px"],axis=cfg["axis"],ticks=tick_groups[spec["corridor"]],cross_coordinate_px=cfg["cross_coordinate_px"])
        if bound["binding_status"]!="SOURCE_TICK_PAIR_OBSERVED":
            raise RuntimeError(f"CAL01_ENDPOINT_TICK_PAIR_NOT_OBSERVED:{review_id}")
        rows.append({"review_id":review_id,"source":cfg["source_id"],"property":receipt["property"],"reviewed_value_m":float(receipt["value"]["length_m"]),"corridor_id":spec["corridor"],"orientation":cfg["axis"],"binding":bound,"legacy_detector_comparison":compare_legacy_endpoints(bound["endpoint_coords_px"],[cand["geometry"]["endpoint_a_px"],cand["geometry"]["endpoint_b_px"]]),"source_object_authorized":False,"metric_anchor_authorized":False})
    byid={r["review_id"]:r for r in rows}
    chain=[byid[x] for x in ("SG-T02-02","SG-T02-01")]
    shared=chain[0]["binding"]["endpoint_coords_px"][1]==chain[1]["binding"]["endpoint_coords_px"][0]
    if not shared:
        raise RuntimeError("CAL01_ENDPOINT_SHARED_MARKER_MISMATCH")
    ratio=chain_ratio_check([{"review_id":x["review_id"],"value_m":x["reviewed_value_m"],"span_px":x["binding"]["span_px"]} for x in chain])
    count=sum(1 for r in rows if r.get("binding",{}).get("binding_status")=="SOURCE_TICK_PAIR_OBSERVED")
    result={"schema":"CEW_CAL01_PRIMARY_SOURCE_ENDPOINT_OBSERVATIONS_v1","program":"CEW-CAL-01","source_pixel_digests":SOURCE_PIXEL_SHA256,"source_corridors":{name:{**cfg,"ticks":tick_groups[name]} for name,cfg in CORRIDORS.items()},"reviewed_location_count":len(rows),"graphic_tick_pair_observed_count":count,"pending_source_object_identity_count":count,"machine_legacy_disagreement_count":sum(1 for r in rows if "legacy_detector_comparison" in r and not r["legacy_detector_comparison"]["consistent"]),"reviewed_relations":rows,"tav02_shared_chain":{"relation_ids":["SG-T02-02","SG-T02-01"],"shared_terminal_tick":shared,"source_pixel_ratio_check":ratio,"source_grid_identity_status":"PENDING_SOURCE_OBJECT_VALIDATION","cross_sheet_equivalence_authorized":False},"authority":{"primary_anchor_count":0,"metric_calibration_authorized":False,"canonical_geometry_authorized":False,"canonical_write_authorized":False,"structural_identity_authorized":False,"m0g_authorized":False,"engineering_authority_effect":"NONE"}}
    result["evidence_sha256"]="sha256:"+hashlib.sha256(json.dumps(result,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    return result