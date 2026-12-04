"""CEW-NODE-01: read-only construction of an evidence-bound pillar-axis graph.

A graph of relations is NOT a metric CAD model or an engineered 3D node.
No external libraries. No new OCR, viewer, geometry or canonical-write engine.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict, deque
from math import isfinite
from pathlib import Path
from typing import Any, Mapping

SOURCE_PIXEL_SHA = {
    "TAV-01S": "4f29df671e2f641315ad23a1e01ce3d5271b8a3aba8674c5aaae0269c02559a0",
    "TAV-02S": "8f8a66a3d158b2d6ee64d9f9d64c7fd63122fef528eab05d22babd8916b7b82c",
}
REVIEW_IDS = {"SG-T01-01", "SG-T01-02", "SG-T02-01", "SG-T02-02", "SG-T02-05"}
CLOSED_AUTHORITY = {
    "primary_anchor_count": 0,
    "metric_calibration_authorized": False,
    "canonical_geometry_authorized": False,
    "canonical_write_authorized": False,
    "m0g_authorized": False,
    "engineering_authority_effect": "NONE",
}


def _digest(value: dict) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                               separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def assemble_documentary_graph(data: Mapping[str, Any]) -> dict[str, Any]:
    if data.get("schema") != "CEW_CAL01_DOCUMENTED_AXIS_RECONCILIATION_v2":
        raise ValueError("SOURCE_RECONCILIATION_SCHEMA_DRIFT")
    if data.get("primary_anchor_count") != 0:
        raise ValueError("SOURCE_PRIMARY_ANCHOR_AUTHORITY_DRIFT")
    if data.get("cross_sheet_equivalence_authorized") is not False:
        raise ValueError("CROSS_SHEET_PROMOTION_FORBIDDEN")
    if data.get("independent_professional_engineering_signoff") is not False:
        raise ValueError("UNEXPECTED_ENGINEERING_SIGNOFF")
    for key in ("metric_calibration_authorized", "canonical_geometry_authorized", "canonical_write_authorized", "m0g_authorized"):
        if data.get("authority", {}).get(key) is not False:
            raise ValueError("SOURCE_AUTHORITY_DRIFT:" + key)
    rows = data.get("interaxes")
    if not isinstance(rows, list) or len(rows) != 5:
        raise ValueError("RELATION_COUNT_DRIFT")
    seen = set()
    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []
    for row in rows:
        rid = row.get("review_id")
        if rid not in REVIEW_IDS or rid in seen:
            raise ValueError("RELATION_ID_DRIFT")
        seen.add(rid)
        sheet = row.get("source_id")
        if sheet not in SOURCE_PIXEL_SHA or row.get("primary_anchor_authorized") is not False or row.get("eligible_for_metric_calibration") is not False:
            raise ValueError("RELATION_AUTHORITY_DRIFT")
        pair = row.get("column_axis_numbers_in_tick_order")
        ticks = row.get("source_tick_pair_px")
        value = row.get("value_m")
        if (not isinstance(pair, list) or len(pair) != 2 or
                not all(type(p) is int and p > 0 for p in pair) or pair[0] == pair[1]):
            raise ValueError("COLUMN_ID_INVALID")
        if (not isinstance(ticks, list) or len(ticks) != 2 or
                any(not isinstance(p, list) or len(p) != 2 or
                    any(type(q) not in (int, float) or not isfinite(q) for q in p) for p in ticks)):
            raise ValueError("TICK_GEOMETRY_INVALID")
        if type(value) not in (int, float) or not isfinite(value) or value <= 0:
            raise ValueError("DISTANCE_INVALID")
        ids = []
        for number in pair:
            identifier = f"{sheet}:P{number}"
            if identifier not in nodes:
                nodes[identifier] = {
                    "axis_id": identifier, "source_id": sheet,
                    "source_pixel_sha256": SOURCE_PIXEL_SHA[sheet],
                    "pillar_number_as_printed": number,
                    "identity_scope": "WITHIN_SOURCE_SHEET_ONLY",
                    "cross_sheet_identity_status": "ND",
                    "level_ref": None,
                    "z_m": None, "z_status": "ND",
                    "x_m": None, "x_status": "ND",
                    "y_m": None, "y_status": "ND",
                    "xyz_qualified": False,
                }
            ids.append(identifier)
        edges.append({
            "edge_id": rid, "source_id": sheet,
            "from_axis_id": ids[0], "to_axis_id": ids[1],
            "documented_interaxis_m": float(value),
            "source_tick_pair_px": ticks,
            "relation_state": "DOCUMENTED_WITHIN_SHEET",
            "metric_anchor_authorized": False,
            "direction_in_global_frame": "ND",
            "source_pixel_sha256": SOURCE_PIXEL_SHA[sheet],
        })
    if seen != REVIEW_IDS:
        raise ValueError("RELATION_INVENTORY_DRIFT")
    networks = data.get("documented_column_networks")
    if set(networks or {}) != set(SOURCE_PIXEL_SHA):
        raise ValueError("SOURCE_NETWORK_INVENTORY_DRIFT")
    for sheet, network in networks.items():
        expected = {(e["review_id"], tuple(e["between_column_axes"]), float(e["value_m"])) for e in network["edges"]}
        actual = {(e["edge_id"], (nodes[e["from_axis_id"]]["pillar_number_as_printed"],
                                  nodes[e["to_axis_id"]]["pillar_number_as_printed"]), e["documented_interaxis_m"])
                  for e in edges if e["source_id"] == sheet}
        if expected != actual:
            raise ValueError("NETWORK_RELATION_CONFLICT:" + sheet)
    # Components are computed independently for every drawing; same printed numbers
    # on different sheets MUST NOT be conflated into global identities.
    adjacency = defaultdict(set)
    for edge in edges:
        u, v = edge["from_axis_id"], edge["to_axis_id"]
        adjacency[u].add(v)
        adjacency[v].add(u)
    components = []
    remaining = set(nodes)
    while remaining:
        start = min(remaining)
        queue = deque([start]); group = []
        while queue:
            item = queue.popleft()
            if item not in remaining:
                continue
            remaining.remove(item); group.append(item)
            queue.extend(sorted(adjacency[item] & remaining))
        components.append(sorted(group))
    nodes_out = [nodes[k] for k in sorted(nodes)]
    edges.sort(key=lambda e: e["edge_id"])
    result = {
        "schema": "CEW_NODE01_DOCUMENTARY_GRAPH_v1",
        "source_schema": data["schema"],
        "nodes": nodes_out, "edges": edges, "connected_components": components,
        "featured_candidate": {
            "pillar_axis_id": "TAV-02S:P32", "level_ref": None,
            "z_m": None, "node_xyz_status": "ND",
            "adjacent_relation_ids": sorted(e["edge_id"] for e in edges
                                           if "TAV-02S:P32" in (e["from_axis_id"], e["to_axis_id"])),
            "graphic_inspection_target": "TAV-02S", "review_action": "SHOW_ON_EXISTING_VIEWER",
            "viewer_implemented_by_this_module": False,
        },
        "gates": {
            "within_sheet_graph_assembled": True,
            "same_pillar_across_sheets_verified": False,
            "independent_x_y_global_axes_verified": False,
            "vertical_z_datum_verified": False,
            "xyz_nodes_qualified": 0,
        },
        "authority": dict(CLOSED_AUTHORITY),
        "source_reconciliation_digest": data.get("reconciliation_digest"),
        "semantic_limit": "DOCUMENTARY_GRAPH_ONLY_NO_3D_COORDINATES_NO_CAD_WRITE",
    }
    result["result_digest"] = _digest(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    data = json.loads(a.input.read_text(encoding="utf-8"))
    result = assemble_documentary_graph(data)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"nodes": len(result["nodes"]), "edges": len(result["edges"]),
                      "components": len(result["connected_components"]),
                      "xyz_qualified": result["gates"]["xyz_nodes_qualified"]}))

if __name__ == "__main__":
    main()