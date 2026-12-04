"""Independent, fail-closed review of numbered column interaxes from frozen source rasters.

This qualification evaluates previously confirmed numeric observations against a
separately transcribed source-visual witness. It neither guesses labels nor
fits scale, and cannot authorize engineering/canonical output.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from typing import Any, Mapping


_EXPECTED_INTERAXES = {
    "SG-T01-01": ("TAV-01S", 4.05),
    "SG-T02-01": ("TAV-02S", 4.95),
    "SG-T02-02": ("TAV-02S", 6.25),
    "SG-T02-05": ("TAV-02S", 5.60),
}
_EXPECTED_HOLD = ("SG-T01-02", "TAV-01S", 2.00)
_EXPECTED_EXCLUSIONS = {
    "SG-T02-03": "BALCONY_PROJECTION_LENGTH",
    "SG-T02-04": "BEAM_CROSS_SECTION_HEIGHT",
}


def _digest(payload: Mapping[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _valid_tick_pair(pair: Any) -> bool:
    return (isinstance(pair, list) and len(pair) == 2
            and all(isinstance(p, list) and len(p) == 2
                    and all(type(v) is int and v >= 0 for v in p) for p in pair)
            and pair[0] != pair[1])


def qualify_independent_axis_network(
    replay: Mapping[str, Any],
    prior: Mapping[str, Any],
    source_review: Mapping[str, Any],
) -> dict[str, Any]:
    """Qualify only proven documented axis pairs without converting to fit authority.

    All previous measurements and OCR readings stay immutable. It is permissible
    to narrow (never silently enlarge) the application of a general human rule
    when a specific graphic reference is not demonstrably another column axis.
    """
    rp = replay.get("source_pixel_digests", {})
    if rp != source_review.get("source_raster_pixel_sha256") or rp != prior.get("source_pixel_sha256"):
        raise ValueError("SOURCE_RASTER_DRIFT")
    for payload in (replay.get("authority", {}), prior.get("authority", {}), source_review.get("authority", {})):
        if payload.get("primary_anchor_count") != 0:
            raise ValueError("UNAUTHORIZED_PRIMARY_ANCHOR")
        if payload.get("canonical_geometry_authorized") is True or payload.get("canonical_write_authorized") is True:
            raise ValueError("UNAUTHORIZED_CANONICAL_GEOMETRY")
    observed = source_review.get("column_interaxes", {})
    if set(observed) != set(_EXPECTED_INTERAXES):
        raise ValueError("INDEPENDENT_INTERAXIS_INVENTORY_DRIFT")
    if source_review.get("excluded_measurements") != _EXPECTED_EXCLUSIONS:
        raise ValueError("SOURCE_EXCLUSIONS_DRIFT")
    held = source_review.get("non_column_interaxis", {}).get(_EXPECTED_HOLD[0])
    if set(source_review.get("non_column_interaxis", {})) != {_EXPECTED_HOLD[0]} or not held:
        raise ValueError("EXTERNAL_REFERENCE_EVIDENCE_MISSING")
    if held.get("review_status") != "COLUMN_AXIS_TO_UNIDENTIFIED_EXTERNAL_REFERENCE":
        raise ValueError("UNSUPPORTED_EXTERNAL_REFERENCE_CLASSIFICATION")
    if held.get("axis_numbers") != [8, None]:
        raise ValueError("PILLAR_NOT_OBSERVED_AT_REFERENCE")
    if held.get("source_graphic_axis_at_b") != "OUTBOARD_REFERENCE_LINE_NO_COLUMN_IDENTIFIED_IN_INSPECTED_STRIP":
        raise ValueError("PILLAR_NOT_OBSERVED_AT_REFERENCE")
    if not isinstance(held.get("evidence_unmodified_crop_sha256"), str) or len(held["evidence_unmodified_crop_sha256"]) != 64:
        raise ValueError("EXTERNAL_REFERENCE_CROP_MISSING")

    replay_by_id = {row["review_id"]: row for row in replay.get("reviewed_relations", [])}
    prior_by_id = {row["review_id"]: row for row in prior.get("relations", [])}
    if set(prior_by_id) != set(_EXPECTED_INTERAXES) | {_EXPECTED_HOLD[0]}:
        raise ValueError("PREDECESSOR_INVENTORY_DRIFT")
    if set(replay_by_id) != set(_EXPECTED_INTERAXES) | {_EXPECTED_HOLD[0]} | set(_EXPECTED_EXCLUSIONS):
        raise ValueError("SOURCE_REPLAY_INVENTORY_DRIFT")

    qualified = []
    tick_identities: dict[tuple[str, int, int], int] = {}
    networks: dict[str, dict[str, Any]] = defaultdict(lambda: {"edges": []})
    for rid in sorted(_EXPECTED_INTERAXES):
        source, value = _EXPECTED_INTERAXES[rid]
        v = observed[rid]
        r = replay_by_id[rid]
        prev = prior_by_id[rid]
        if (v.get("source_id") != source or r.get("source") != source
                or prev.get("source_id") != source or r.get("reviewed_value_m") != value
                or prev.get("documented_value_m") != value):
            raise ValueError("SOURCE_OR_VALUE_MISMATCH")
        ticks = r.get("binding", {}).get("endpoint_coords_px")
        if (not _valid_tick_pair(ticks) or ticks != v.get("source_tick_pair_px")
                or ticks != prev.get("source_tick_pair_px")):
            raise ValueError("SOURCE_TICK_MISMATCH")
        nums = v.get("axis_numbers")
        if (not isinstance(nums, list) or len(nums) != 2 or
                any(type(n) is not int or n <= 0 for n in nums) or nums[0] == nums[1]):
            raise ValueError("INVALID_COLUMN_AXIS_IDENTIFIERS")
        if prev.get("axis_numbers") != nums:
            raise ValueError("SOURCE_LABEL_CONFLICT")
        if v.get("column_axis_numbers_engineering_authority") is not False:
            raise ValueError("UNAUTHORIZED_SOURCE_ATTESTATION")
        if not isinstance(v.get("evidence_crop_sha256"), str) or len(v["evidence_crop_sha256"]) != 64:
            raise ValueError("SOURCE_LABEL_CROP_MISSING")
        for p, label in zip(ticks, nums):
            key = source, p[0], p[1]
            old = tick_identities.setdefault(key, label)
            if old != label:
                raise ValueError("SHARED_TICK_COLUMN_CONFLICT")
        qualified.append({
            "review_id": rid, "source_id": source, "documented_value_m": value,
            "source_tick_pair_px": ticks, "column_axis_numbers": nums,
            "source_visual_status": "SOURCE_COLUMN_TO_COLUMN_INTERAXIS_CORROBORATED",
            "qualified_column_interaxis": True,
            "engineering_numbering_signoff": False,
            "eligible_for_metric_calibration": False,
            "primary_anchor_authorized": False,
        })
        networks[source]["edges"].append({"review_id": rid, "between_column_axes": nums, "value_m": value})

    held_r = replay_by_id[_EXPECTED_HOLD[0]]
    held_p = prior_by_id[_EXPECTED_HOLD[0]]
    if held_p.get("axis_numbers") != [8, None]:
        raise ValueError("PILLAR_NOT_OBSERVED_AT_REFERENCE")
    if (held_r.get("source") != _EXPECTED_HOLD[1]
            or held_r.get("reviewed_value_m") != _EXPECTED_HOLD[2]
            or not _valid_tick_pair(held_r.get("binding", {}).get("endpoint_coords_px"))
            or held_r["binding"]["endpoint_coords_px"] != held_p.get("source_tick_pair_px")
            or held_r["binding"]["endpoint_coords_px"] != held.get("source_tick_pair_px")):
        raise ValueError("EXTERNAL_REFERENCE_SOURCE_MISMATCH")
    non_grid = {
        "review_id": _EXPECTED_HOLD[0],
        "source_id": _EXPECTED_HOLD[1],
        "documented_value_m": _EXPECTED_HOLD[2],
        "source_tick_pair_px": held_r["binding"]["endpoint_coords_px"],
        "column_axis_numbers": [8, None],
        "source_visual_status": "COLUMN_AXIS_TO_UNIDENTIFIED_EXTERNAL_REFERENCE",
        "qualified_column_interaxis": False,
        "pending_reference_identity": True,
        "engineering_numbering_signoff": False,
        "eligible_for_metric_calibration": False,
        "primary_anchor_authorized": False,
    }
    rows = sorted(qualified + [non_grid], key=lambda row: row["review_id"])
    tav02 = {row["review_id"]: row for row in qualified if row["source_id"] == "TAV-02S"}
    left, right = tav02["SG-T02-02"], tav02["SG-T02-01"]
    if (left["column_axis_numbers"] != [31, 32]
            or right["column_axis_numbers"] != [32, 33]
            or left["source_tick_pair_px"][1] != right["source_tick_pair_px"][0]):
        raise ValueError("CROSS_CHAIN_SOURCE_AXIS_MISMATCH")
    span = sum(abs(pair[1][1] - pair[0][1]) for pair in [left["source_tick_pair_px"],right["source_tick_pair_px"]])
    combined = round(left["documented_value_m"]+right["documented_value_m"], 2)
    if span != 2668 or combined != 11.20:
        raise ValueError("SOURCE_CHAIN_CLOSURE_DRIFT")
    networks["TAV-02S"]["chain_31_32_33"] = {
        "column_axis_numbers": [31, 32, 33],
        "total_dimension_m": combined,
        "source_span_px": span,
        "shared_graphic_tick_px": left["source_tick_pair_px"][1],
        "metric_calibration_authorized": False,
    }
    for source in networks:
        networks[source]["edges"].sort(key=lambda row: row["review_id"])
    result = {
        "schema": "CEW_CAL01_INDEPENDENT_SOURCE_AXIS_QUALIFICATION_v1",
        "program": "CEW-CAL-01",
        "qualification": "PARTIAL_PASS_DOCUMENTED_COLUMN_AXIS_PAIRS_ONLY",
        "review_method": "SEPARATE_PRIMARY_RASTER_VISUAL_REINSPECTION_AND_PURE_CONTRACT_REPLAY",
        "reviewed_location_count": 7,
        "linear_dimension_count": 6,
        "qualified_column_interaxis_count": len(qualified),
        "source_external_reference_count": 1,
        "documented_other_linear_dimension_count": 1,
        "section_measure_count": 1,
        "reviewed_relations": rows,
        "excluded_measurements": dict(_EXPECTED_EXCLUSIONS),
        "networks": dict(networks),
        "cross_sheet_relation_count": 0,
        "primary_anchor_count": 0,
        "authority": {
            "canonical_geometry_authorized": False,
            "canonical_write_authorized": False,
            "m0g_authorized": False,
            "metric_calibration_authorized": False,
            "engineering_authority_authorized": False,
        },
        "pending": [
            "SG-T01-02_UNIDENTIFIED_OUTBOARD_REFERENCE_KIND",
            "INDEPENDENT_PROFESSIONAL_SOURCE_AXIS_NUMBER_SIGNOFF",
            "SOURCE_COORDINATE_CALIBRATION_WITHOUT_HISTORICAL_AFFINE",
            "CROSS_SHEET_GEOMETRIC_EQUIVALENCE_NOT_YET_PROVEN",
        ],
        "source_raster_pixel_sha256": dict(rp),
        "source_visual_attestation_path": "governance/cew-cal01/CEW_CAL01_INDEPENDENT_AXIS_SOURCE_ATTESTATION_v1.json",
    }
    result["review_digest"] = _digest(result)
    return result


def main() -> int:
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description="Independent CEW-CAL-01 column interaxis source review")
    parser.add_argument("--endpoint-replay", type=Path, required=True)
    parser.add_argument("--previous-binding", type=Path, required=True)
    parser.add_argument("--independent-source-review", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = qualify_independent_axis_network(
        json.loads(args.endpoint_replay.read_text(encoding="utf-8")),
        json.loads(args.previous_binding.read_text(encoding="utf-8")),
        json.loads(args.independent_source_review.read_text(encoding="utf-8")),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"qualified_column_interaxes": result["qualified_column_interaxis_count"], "held_external_references": result["source_external_reference_count"], "digest": result["review_digest"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())