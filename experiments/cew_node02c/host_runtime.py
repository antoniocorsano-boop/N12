"""CEW-NODE-02C: original drawing-viewer host, read-only verified-source replay.

This orchestrates the exact historical viewer and CEW-NODE-02B graph adapter.
A transient, noncanonical Page record is made available only after evidence checks.
No canonical Page registry, M0-G geometry, or engineering authority is modified.
"""
from __future__ import annotations

import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import zipfile

SOURCE_ID = "TAV-02S"
PDF_SHA256 = "cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f"
PDF_ARCHIVE_COMMIT = "78c20a52db4f391ce0d13b9705b9f04737e218c9"
ORIGINAL_VIEWER_BLOB_SHA = "b9ffd46fdf6a9e57c91d5df9ef1b0b461733feaa"
RASTER_PNG_SHA256 = "3859ec89efdf40d6b3d1279d3509784849bb47f7c949a6a8113835e6586d642f"
RASTER_PIXEL_SHA256 = "8f8a66a3d158b2d6ee64d9f9d64c7fd63122fef528eab05d22babd8916b7b82c"
PAGE_SIZE_PT = (1683.72, 3099.24)  # /MediaBox measured in the exact SHA-verified primary PDF
RASTER_SIZE_PX = (7016, 12914)
ZIP_ENTRY = "TAV-02S-primary-300dpi.png"


def _git_blob_sha(content: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()


def verified_raster(zip_path: Path) -> bytes:
    """Use only the original CEW-CAL-01 derivative with matching bytes & frame."""
    with zipfile.ZipFile(zip_path) as bundle:
        names = bundle.namelist()
        if names.count(ZIP_ENTRY) != 1:
            raise ValueError("SOURCE_RASTER_ENTRY_MISSING_OR_DUPLICATED")
        data = bundle.read(ZIP_ENTRY)
    if hashlib.sha256(data).hexdigest() != RASTER_PNG_SHA256:
        raise ValueError("SOURCE_RASTER_SHA256_MISMATCH")
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("SOURCE_RASTER_PNG_INVALID")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != RASTER_SIZE_PX:
        raise ValueError("SOURCE_RASTER_FRAME_MISMATCH")
    return data


def verified_local_pdf(pdf_path: Path) -> bytes:
    data = pdf_path.read_bytes()
    if hashlib.sha256(data).hexdigest() != PDF_SHA256:
        raise ValueError("PRIMARY_PDF_SHA256_MISMATCH")
    if not data.startswith(b"%PDF-"):
        raise ValueError("PRIMARY_PDF_INVALID")
    return data


def transient_page_record() -> dict:
    """Display registration, NOT canonical geometry or professional sign-off."""
    pw, ph = PAGE_SIZE_PT
    rw, rh = RASTER_SIZE_PX
    scale_x, scale_y = rw / pw, rh / ph
    if max(abs(scale_x - 300 / 72), abs(scale_y - 300 / 72)) > 0.003:
        raise ValueError("PDF_RASTER_300DPI_MISMATCH")
    if abs(scale_x - scale_y) / max(scale_x, scale_y) > 0.001:
        raise ValueError("SOURCE_FRAME_ANISOTROPY")
    return {
        "page_id": "CEW-N12-PAGE-TAV02S-P001-NODE02C-TRANSIENT",
        "source_version_id": "CEW-N12-SRC-TAV02S-VCD038395",
        "logical_source_code": SOURCE_ID,
        "page_index": "0",
        "source_width": str(pw),
        "source_height": str(ph),
        "readiness_state": "READY",
        "authority": "TRANSIENT_READ_ONLY_PAGE_FOR_DRAWING_REVIEW",
        "canonical_write_authorized": False,
        "metric_calibration_authorized": False,
    }


def bridge_page_record() -> dict:
    transient_page_record()
    return {
        "source_id": SOURCE_ID,
        "pdf_sha256": PDF_SHA256,
        "raster_pixel_sha256": RASTER_PIXEL_SHA256,
        "page_readiness_state": "READY",
        "derived_raster_verified": True,
        "source_to_page_transform_validated": True,
        "page_width_pt": PAGE_SIZE_PT[0],
        "page_height_pt": PAGE_SIZE_PT[1],
        "raster_width_px": RASTER_SIZE_PX[0],
        "raster_height_px": RASTER_SIZE_PX[1],
    }


def prepare_real_viewer(legacy_scripts: Path, raster_zip: Path, graph: dict, pdf_path: Path | None = None):
    """Load *recovered original* build_viewer and decorate it. Nothing simulated.

    Original viewer code and historical read-only registries live under
    experiments/cew_node02c/legacy/, recovered verbatim from the frozen branch.
    """
    verified_raster(raster_zip)
    if pdf_path is not None:
        verified_local_pdf(pdf_path)
    viewer_path = legacy_scripts / "cew_drawing_viewer.py"
    if not viewer_path.is_file() or _git_blob_sha(viewer_path.read_bytes()) != ORIGINAL_VIEWER_BLOB_SHA:
        raise ValueError("ORIGINAL_VIEWER_GIT_BLOB_MISMATCH")
    # The historical source_workspace is imported by the original viewer.
    # The read-only maps function is decorated in RAM, not rewritten on disk.
    sys.path.insert(0, str(legacy_scripts))
    source_workspace = importlib.import_module("cew_source_evidence_workspace")
    original_viewer = importlib.import_module("cew_drawing_viewer")
    original_maps = source_workspace.maps
    page = transient_page_record()

    def registered_maps():
        mapping = original_maps()
        sources = mapping["sources"]
        src = sources.get(SOURCE_ID)
        if src is None or src.get("sha256") != PDF_SHA256 or src.get("git_blob_sha") != "f29554feb301886888e018c51b163f3ee72f4bac":
            raise ValueError("ORIGINAL_SOURCE_INDEX_MISMATCH")
        if any(p.get("logical_source_code") == SOURCE_ID for p in mapping["pages"].values()):
            raise ValueError("EXISTING_PAGE_REQUIRES_INDEPENDENT_RECONCILIATION")
        mapping["pages"] = {**mapping["pages"], page["page_id"]: page}
        return mapping

    from experiments.cew_node02b.viewer_bridge import bind_legacy_builder
    decorated = bind_legacy_builder(original_viewer.build_viewer, graph, bridge_page_record())
    source_workspace.maps = registered_maps
    try:
        rendered = decorated(SOURCE_ID)
    finally:
        source_workspace.maps = original_maps
    if 'id="cewNodeOverlay"' not in rendered or 'id="drawingSvg"' not in rendered:
        raise ValueError("LEGACY_VIEWER_INTEGRATION_FAILED")
    # The source page is a reversible review-only projection, not a canonical
    # Page registry change. Show that distinction in the existing viewer.
    rendered = rendered.replace(' · Page READY</div>', ' · pagina pronta per la sola lettura</div>', 1)
    notice = (
        '<div id="cewNodeSourceGate" role="status" '
        'style="background:#fff7e6;border-left:4px solid #95620d;padding:9px 12px;'
        'font-size:12px;line-height:1.45;margin:6px 0">'
        'TAV-02S: pagina registrata temporaneamente per la verifica grafica. '
        'Il PDF originale e il raster sono collegati a impronte verificate; '
        'questa vista non approva coordinate strutturali né scrive dati canonici.</div>'
    )
    rendered = rendered.replace('<aside>', '<aside>' + notice, 1)
    selector = (
        '<nav id="cewNodePicker" aria-label="Seleziona il pilastro" '
        'style="display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 12px">'
        + ''.join(
            f'<button type="button" data-node="{n}" aria-label="Mostra il pilastro {n}" '
            f'style="min-width:58px;min-height:44px">{n}</button>'
            for n in (31, 32, 33)
        )
        + '</nav>'
    )
    rendered = rendered.replace('<p id="cewNodeSelection">', selector + '<p id="cewNodeSelection">', 1)
    interaction = (
        '<script>(()=>{\'use strict\';'
        'const buttons=[...document.querySelectorAll("#cewNodePicker button")];'
        'const sync=()=>{const text=document.getElementById("cewNodeSelection").textContent;'
        'for(const b of buttons)b.setAttribute("aria-pressed",'
        'String(text.startsWith("Pilastro "+b.dataset.node+" ")));};'
        'for(const button of buttons){button.addEventListener("click",()=>{'
        'const node=document.querySelector(".cew-node-tick[data-pillar=\\\""+button.dataset.node+"\\\"]");'
        'if(node){node.dispatchEvent(new MouseEvent("click",{bubbles:true}));sync();}'
        '});}sync();})();</script>'
    )
    rendered = rendered.replace('</body>', interaction + '</body>', 1)
    if pdf_path is None:
        rendered = rendered.replace(
            '<a class="button primary" href="/api/source/pdf/TAV-02S" target="_blank" rel="noopener">PDF verificato</a>',
            '<span class="button primary" title="PDF verificato in archivio ma non materializzato in questo dispositivo">PDF originale da acquisire</span>',
            1,
        )
    return rendered


def load_graph(repo_root: Path) -> dict:
    path = repo_root / "governance/cew-node01/CEW_NODE01_GRAPH_REPLAY_v1.json"
    return json.loads(path.read_text(encoding="utf-8"))