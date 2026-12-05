"""Plan the next documentary review through the read-only local SPIRAL command."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from cew_gate_control_plane.contracts import load_strict_json_bytes
from cew_spiral.contracts import CLOSED_AUTHORITY_KEYS, ROUTES, ROUTE_SCHEMA
from cew_spiral.receipt import build_route_receipt
from cew_spiral.router import route_next_residual


def validate_snapshot(snapshot: object) -> dict[str, Any]:
    expected = CLOSED_AUTHORITY_KEYS | {"engineering_authority_effect"}
    if not isinstance(snapshot, dict) or snapshot.keys() != expected:
        raise ValueError("Q07_SNAPSHOT_KEYS")
    if any(snapshot[key] is not False for key in CLOSED_AUTHORITY_KEYS):
        raise ValueError("Q07_AUTHORITY_MUST_BE_CLOSED")
    if snapshot["engineering_authority_effect"] != "NONE":
        raise ValueError("Q07_ENGINEERING_EFFECT")
    return dict(snapshot)


def validate_evidence_flags(residuals: object) -> list[dict[str, Any]]:
    if not isinstance(residuals, list) or not residuals:
        raise ValueError("RESIDUAL_QUEUE_REQUIRED")
    for residual in residuals:
        if not isinstance(residual, dict):
            raise ValueError("RESIDUAL_OBJECT_REQUIRED")
        evidence = residual.get("evidence")
        if not isinstance(evidence, dict) or any(
            type(evidence.get(key, False)) is not bool
            for key in ("qualified_source_native_available", "governed_raster_available", "historical_only")
        ):
            raise ValueError("Q07_EVIDENCE_FLAGS")
        if type(residual.get("primary_identity_required", False)) is not bool:
            raise ValueError("Q07_EVIDENCE_FLAGS")
    return residuals


def consume_decision(decision: object, expected: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(decision, dict) or decision.get("schema") != ROUTE_SCHEMA:
        raise ValueError("Q07_DECISION_SCHEMA")
    for field in ("authority_before", "authority_after"):
        if validate_snapshot(decision.get(field)) != expected:
            raise ValueError("Q07_SNAPSHOT_CHANGED")
    if (
        decision.get("promotion_authorized") is not False
        or decision.get("structural_truth_decided") is not False
        or decision.get("human_review_required_for_promotion") is not True
    ):
        raise ValueError("Q07_DECISION_AUTHORITY")
    route = decision.get("route")
    if not isinstance(route, str) or route not in ROUTES:
        raise ValueError("Q07_ROUTE")
    try:
        receipt = build_route_receipt(decision)
        if json.dumps(decision.get("receipt"), sort_keys=True, allow_nan=False) != json.dumps(
            receipt, sort_keys=True, allow_nan=False
        ):
            raise ValueError("Q07_RECEIPT_MISMATCH")
    except (KeyError, TypeError) as error:
        raise ValueError("Q07_RECEIPT_FIELDS") from error
    return {
        "selected_residual_id": decision["selected_residual_id"],
        "route": route,
        "state": decision["state"],
        "promotion_authorized": False,
        "structural_truth_decided": False,
        "human_review_required_for_promotion": True,
        "receipt": receipt,
    }


def review_request(data: bytes) -> dict[str, Any]:
    request = load_strict_json_bytes(data, label="Q07_REQUEST_JSON_INVALID")
    if request.keys() != {"authority", "residuals"}:
        raise ValueError("Q07_REQUEST_FIELDS")
    snapshot = validate_snapshot(request["authority"])
    residuals = validate_evidence_flags(request["residuals"])
    decision = route_next_residual(residuals, authority=dict(snapshot))
    return consume_decision(decision, snapshot)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Select the next documentary review in read-only mode")
    parser.add_argument("request", type=Path, help="Local JSON file with authority and residuals")
    args = parser.parse_args(argv)
    try:
        result = review_request(args.request.read_bytes())
    except OSError:
        print("Q07_REQUEST_UNREADABLE", file=sys.stderr)
        return 2
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
