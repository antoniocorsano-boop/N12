"""Read-only CEW-NODE-02B adapter for the historical CEW drawing viewer.

Consumes the actual legacy build_viewer HTML API (id=drawingSvg, id=pageGroup),
without replacing its zoom/pan/rotation, EvidenceRegion overlays or source route.
All coordinates are derivative 300-dpi source pixels -> existing PDF page frame;
never world coordinates or engineering decisions.
"""
from __future__ import annotations

import json
import math
from collections.abc import Callable

GRAPH_DIGEST = "sha256:47440f5bba683d166db725e993409b6be50469892e796ebd7d67237bf4a57ef4"
SOURCE = "TAV-02S"
PDF_SHA256 = "cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f"
RASTER_SHA256 = "8f8a66a3d158b2d6ee64d9f9d64c7fd63122fef528eab05d22babd8916b7b82c"
RELATIONS = {"SG-T02-02": (31, 32, 6.25), "SG-T02-01": (32, 33, 4.95)}


def _gate(graph: dict, page: dict) -> tuple[float, float, float, float]:
    if graph.get("schema") != "CEW_NODE01_DOCUMENTARY_GRAPH_v1" or graph.get("result_digest") != GRAPH_DIGEST:
        raise ValueError("GRAPH_IDENTITY_MISMATCH")
    if graph.get("authority", {}).get("canonical_geometry_authorized") is not False or graph.get("authority", {}).get("primary_anchor_count") != 0:
        raise ValueError("CANONICAL_AUTHORITY_PROMOTION_FORBIDDEN")
    if graph.get("gates", {}).get("xyz_nodes_qualified") != 0:
        raise ValueError("UNAUTHORIZED_XYZ_NODE")
    if page.get("source_id") != SOURCE or page.get("pdf_sha256") != PDF_SHA256 or page.get("raster_pixel_sha256") != RASTER_SHA256:
        raise ValueError("SOURCE_PROVENANCE_MISMATCH")
    if page.get("page_readiness_state") != "READY" or page.get("derived_raster_verified") is not True or page.get("source_to_page_transform_validated") is not True:
        raise ValueError("PAGE_NOT_VERIFIED_READY")
    dims = tuple(page.get(k) for k in ("page_width_pt", "page_height_pt", "raster_width_px", "raster_height_px"))
    if any(type(n) not in (int, float) or not math.isfinite(n) or n <= 0 for n in dims):
        raise ValueError("PAGE_FRAME_INVALID")
    pw, ph, rw, rh = dims
    if max(rw / pw, rh / ph) > 5 or min(rw / pw, rh / ph) < 3.5:
        raise ValueError("RASTER_PDF_FRAME_SCALE_MISMATCH")
    if abs(rw / pw - rh / ph) / max(rw / pw, rh / ph) > .01:
        raise ValueError("RASTER_PDF_ANISOTROPY_UNVERIFIED")
    if any(max(pt[0] for pt in e["source_tick_pair_px"]) >= rw or max(pt[1] for pt in e["source_tick_pair_px"]) >= rh for e in graph["edges"] if e["edge_id"] in RELATIONS):
        raise ValueError("SOURCE_TICK_OUT_OF_FRAME")
    nodes = {n["axis_id"]: n for n in graph["nodes"]}
    edges = {e["edge_id"]: e for e in graph["edges"]}
    for number in (31, 32, 33):
        n = nodes[f"TAV-02S:P{number}"]
        if any(n.get(k) is not None for k in ("x_m", "y_m", "z_m")) or n.get("xyz_qualified") is not False:
            raise ValueError("NODE_METRIC_DRIFT")
    for rid, (a, b, distance) in RELATIONS.items():
        e = edges[rid]
        if e["source_id"] != SOURCE or e["from_axis_id"] != f"{SOURCE}:P{a}" or e["to_axis_id"] != f"{SOURCE}:P{b}" or e["documented_interaxis_m"] != distance or e["source_pixel_sha256"] != RASTER_SHA256 or e["metric_anchor_authorized"] is not False:
            raise ValueError("SOURCE_RELATION_MISMATCH")
    if (edges["SG-T02-02"]["source_tick_pair_px"][1] != edges["SG-T02-01"]["source_tick_pair_px"][0]):
        raise ValueError("SHARED_PILLAR_TICK_MISMATCH")
    return dims


def attach_to_existing_viewer(viewer_html: str, graph: dict, page: dict) -> str:
    """Decorate original build_viewer output. Abort rather than fabricate Page READY.

    This is an extension of original SVG's pageGroup, not a second viewer.
    Tick circles are located at documented dimension-chain ticks (NOT at pillar centres).
    """
    pw, ph, rw, rh = _gate(graph, page)
    if not isinstance(viewer_html, str) or "id=\"drawingSvg\"" not in viewer_html or '<g id="pageGroup">' not in viewer_html or '</svg></section><aside>' not in viewer_html:
        raise ValueError("EXISTING_VIEWER_CONTRACT_MISSING")
    if 'id="cewNodeOverlay"' in viewer_html:
        raise ValueError("DUPLICATE_NODE_OVERLAY")
    # Exact graph evidence: only tick references, no generated column centres.
    edges = {e["edge_id"]: e for e in graph["edges"]}
    pairs = {
        31: edges["SG-T02-02"]["source_tick_pair_px"][0],
        32: edges["SG-T02-02"]["source_tick_pair_px"][1],
        33: edges["SG-T02-01"]["source_tick_pair_px"][1],
    }
    coords = [(number, x * pw / rw, y * ph / rh) for number, (x, y) in pairs.items()]
    circles = "".join(
        f'<g class="cew-node-tick" data-pillar="{n}" tabindex="0" role="button" aria-label="Seleziona tacca di quota collegata al pilastro {n}">'
        f'<circle cx="{x:.6f}" cy="{y:.6f}" r="10"/><text x="{x+14:.6f}" y="{y-10:.6f}">{n}</text></g>'
        for n, x, y in coords
    )
    svg = '<g id="cewNodeOverlay" aria-label="Tacche dei pilastri 31, 32 e 33" data-source="TAV-02S">' + circles + '</g>'
    viewer_html = viewer_html.replace('</g></svg></section><aside>', svg + '</g></svg></section><aside>', 1)
    panel = ('<section id="cewNodePanel" aria-live="polite"><h2>Relazioni documentali</h2>'
             '<p id="cewNodeSelection">Pilastro 32</p><p id="cewNodeRelations"></p>'
             '<p class="cew-node-notice">Gli indicatori segnano le tacche della catena di quota, non il centro del pilastro. '
             'X, Y, Z non determinate. Nessuna autorizzazione metrica.</p></section>')
    viewer_html = viewer_html.replace('<aside>', '<aside>' + panel, 1)
    script = r'''<style>
.cew-node-tick{cursor:pointer;outline:none}.cew-node-tick circle{fill:#fff4d6;stroke:#ad6500;stroke-width:3;vector-effect:non-scaling-stroke}
.cew-node-tick text{font:bold 23px system-ui;fill:#9d5100;paint-order:stroke;stroke:white;stroke-width:5}
.cew-node-tick.active circle,.cew-node-tick:focus-visible circle{fill:#1760b5;stroke:#fff}
#cewNodePanel{border-bottom:1px solid #d8dde3;padding-bottom:12px;margin-bottom:12px}#cewNodePanel h2{margin-bottom:6px}.cew-node-notice{font-size:12px;color:#6b4a1d;line-height:1.5}
</style><script>
(()=>{'use strict';
const edges=[{id:'SG-T02-02',from:31,to:32,m:6.25},{id:'SG-T02-01',from:32,to:33,m:4.95}];
const select=n=>{
 document.querySelectorAll('.cew-node-tick').forEach(el=>el.classList.toggle('active',Number(el.dataset.pillar)===n));
 document.getElementById('cewNodeSelection').textContent='Pilastro '+n+' · TAV-02S';
 const related=edges.filter(e=>e.from===n||e.to===n);
 document.getElementById('cewNodeRelations').textContent=related.map(e=>e.from+'–'+e.to+' = '+e.m.toFixed(2).replace('.',',')+' m ('+e.id+')').join(' · ');
};
for(const el of document.querySelectorAll('.cew-node-tick')){
 el.addEventListener('click',()=>select(Number(el.dataset.pillar)));
 el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select(Number(el.dataset.pillar));}});
}
select(32);
})();
</script>'''
    if viewer_html.count('</body>') != 1:
        raise ValueError("VIEWER_BODY_CONTRACT_MISSING")
    return viewer_html.replace('</body>', script + '</body>', 1)


def bind_legacy_builder(build_viewer: Callable[[str], str], graph: dict, page_record: dict):
    """Wrap the actual legacy viewer build_viewer(source_id), preserving other sheets."""
    def decorated(source_id: str) -> str:
        result = build_viewer(source_id)
        if source_id != SOURCE:
            return result
        return attach_to_existing_viewer(result, graph, page_record)
    return decorated