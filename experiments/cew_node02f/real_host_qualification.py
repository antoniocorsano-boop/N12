"""Evidence-preserving real-host CEW integration acceptance.

This runner cannot fabricate any original project source. It explicitly requires
all nine byte-verified historical files, the immutable TAV-02S PDF, and the
original qualified 300dpi raster. The original source workspace and original
viewer are imported from the staged historical checkpoint. A browser screenshot
is not an endorsement of engineering geometry or Android distribution.
"""
from __future__ import annotations

from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
import hashlib
import importlib
import json
import os
import sys
import tempfile
import time

from experiments.cew_node02e.source_materialization import (
    historical_workspace_from_checkout, preflight_full_host,
)
from experiments.cew_node02c.host_runtime import (
    SOURCE_ID, PDF_SHA256, PDF_ARCHIVE_COMMIT,
    load_graph, prepare_real_viewer, verified_local_pdf, verified_raster,
)
from experiments.cew_node02c.host_server import make_handler
from experiments.cew_node02d.legacy_workspace_integrity import (
    _git_blob, EXPECTED_BLOBS, HistoricalWorkspaceIntegrityError,
)

ORIGINAL_SOURCE_WORKSPACE = "scripts/cew_source_evidence_workspace.py"
ORIGINAL_VIEWER = "scripts/cew_drawing_viewer.py"


def refuse_unqualified_imports(stage: Path) -> None:
    """Prevent a fixture in sys.modules from masquerading as historical code."""
    expected = {
        "cew_source_evidence_workspace": stage / ORIGINAL_SOURCE_WORKSPACE,
        "cew_drawing_viewer": stage / ORIGINAL_VIEWER,
    }
    for module, path in expected.items():
        existing = sys.modules.get(module)
        if existing is None:
            continue
        actual = Path(getattr(existing, "__file__", "")).resolve()
        if actual != path.resolve():
            raise HistoricalWorkspaceIntegrityError(
                f"UNTRUSTED_MODULE_ALREADY_LOADED:{module}:{actual}"
            )


def attest_imported_originals(stage: Path) -> dict:
    """Check physical source file behind the *imported* modules, not just pins."""
    required = {
        "cew_source_evidence_workspace": ORIGINAL_SOURCE_WORKSPACE,
        "cew_drawing_viewer": ORIGINAL_VIEWER,
    }
    result = {}
    for module_name, relative in required.items():
        module = importlib.import_module(module_name)
        actual = Path(module.__file__).resolve()
        expected = (stage / relative).resolve()
        if actual != expected or _git_blob(actual) != EXPECTED_BLOBS[relative]:
            raise HistoricalWorkspaceIntegrityError(
                f"IMPORTED_MODULE_IDENTITY_MISMATCH:{module_name}"
            )
        result[module_name] = {
            "path": relative,
            "git_blob_sha": _git_blob(actual),
            "trusted": True,
        }
    workspace = importlib.import_module("cew_source_evidence_workspace")
    maps = workspace.maps()  # reads all original registries, no fixture substitution
    expected_sources = maps["sources"]
    if SOURCE_ID not in expected_sources:
        raise HistoricalWorkspaceIntegrityError("PRIMARY_SOURCE_NOT_IN_ORIGINAL_INDEX")
    if expected_sources[SOURCE_ID].get("sha256") != PDF_SHA256:
        raise HistoricalWorkspaceIntegrityError("PRIMARY_INDEX_HASH_MISMATCH")
    original_pages = [
        p for p in maps["pages"].values()
        if p.get("logical_source_code") == SOURCE_ID
    ]
    if original_pages:
        raise HistoricalWorkspaceIntegrityError("SOURCE_PAGE_REQUIRES_INDEPENDENT_RECONCILIATION")
    result["original_registry_counts"] = {
        key: len(maps[key])
        for key in ("sources", "tasks", "bindings", "regions", "pages", "transforms", "derived")
    }
    result["page_tav02s_registered_canonically"] = False
    return result


def _get(base_url: str, suffix: str) -> tuple[int, bytes, dict]:
    try:
        with urlopen(base_url + suffix, timeout=30) as resp:
            return resp.status, resp.read(), dict(resp.headers)
    except HTTPError as exc:
        return exc.code, exc.read(), dict(exc.headers)


def qualify_http(base_url: str, pdf: bytes) -> dict:
    """Inspect real local HTTP responses from original viewer host."""
    assertions = []
    def record(test_name: str, condition: bool):
        if not condition:
            raise AssertionError(f"REAL_HOST_HTTP_FAILED:{test_name}")
        assertions.append(test_name)

    code, html_bytes, header = _get(base_url, f"/drawings/{SOURCE_ID}")
    html = html_bytes.decode("utf-8", "strict")
    record("original_drawing_200", code == 200 and "text/html" in header.get("Content-Type", ""))
    for name in ('id="drawingSvg"', 'id="pageGroup"', 'id="cewNodeOverlay"', 'id="cewNodePicker"'):
        record(f"original_dom_{name}", name in html)
    record("documented_relations", "SG-T02-01" in html and "SG-T02-02" in html)
    record("no_authority_promotion", "non approva coordinate strutturali" in html)
    record("original_pdf_link", '/api/source/pdf/TAV-02S' in html and "PDF originale da acquisire" not in html)

    code, source, header = _get(base_url, f"/api/source/pdf/{SOURCE_ID}")
    record("original_pdf_http_200", code == 200 and header.get("Content-Type") == "application/pdf")
    record("original_pdf_byte_identity", source == pdf)
    record("original_pdf_digest", hashlib.sha256(source).hexdigest() == PDF_SHA256)

    code, png, header = _get(base_url, f"/api/drawing/render/{SOURCE_ID}?dpi=54")
    record("verified_raster_http_200", code == 200 and header.get("Content-Type") == "image/png")
    record("derived_png_magic", png.startswith(b"\x89PNG\r\n\x1a\n"))

    code, prov, header = _get(base_url, f"/sources/{SOURCE_ID}")
    provenance = json.loads(prov)
    record("provenance_http_200", code == 200 and provenance.get("sha256") == PDF_SHA256)
    record("source_available", provenance.get("original_pdf_available_locally") is True)
    record("authority_closed", provenance.get("canonical_write_authorized") is False and provenance.get("model_xyz_qualified") is False)
    for suffix, expected in (
        ("/api/drawing/render/TAV-02S?dpi=300", 400),
        ("/api/drawing/render/TAV-02S?dpi=abc", 400),
        ("/drawings/TAV-05S", 404),
        ("/api/source/pdf/TAV-05S", 404),
    ):
        code, _, _ = _get(base_url, suffix)
        record("rejected_" + suffix, code == expected)
    return {
        "checks": assertions,
        "count": len(assertions),
        "html_sha256": hashlib.sha256(html_bytes).hexdigest(),
        "http_pdf_sha256": hashlib.sha256(source).hexdigest(),
        "http_png_sha256": hashlib.sha256(png).hexdigest(),
        "html": html,
    }


@contextmanager
def running_server(html: str, raster: bytes, pdf: bytes):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(html, raster, pdf))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        thread.join(timeout=10)
        server.server_close()


def run(repo_root: Path, raster_zip: Path, pdf_path: Path, *, browser: bool = False,
        report_path: Path | None = None) -> dict:
    """Run exact source + original workspace integration; fail closed if absent."""
    repo_root, raster_zip, pdf_path = map(Path, (repo_root, raster_zip, pdf_path))
    pre = preflight_full_host(repo_root, raster_zip, pdf_path)
    pdf = verified_local_pdf(pdf_path)
    raster = verified_raster(raster_zip)
    result = {
        "schema": "CEW_NODE02F_ACTUAL_ORIGINAL_WORKSPACE_E2E_v1",
        "historical_workspace_files": pre["workspace_files"],
        "pdf_sha256": pre["primary_pdf_sha256"],
        "raster_sha256": pre["raster_sha256"],
        "original_document_frame": SOURCE_ID,
        "original_pdf_archived_at": PDF_ARCHIVE_COMMIT,
        "canonical_write_authorized": False,
        "metric_geometry_authorized": False,
        "xyz_nodes_qualified": 0,
    }
    # All imports and instance-building occur with exact immutable source files.
    with historical_workspace_from_checkout(repo_root) as stage:
        refuse_unqualified_imports(stage)
        sys.path.insert(0, str(stage / "scripts"))
        try:
            before = attest_imported_originals(stage)
            result["actual_historical_imports"] = before
            graph = load_graph(repo_root)
            html = prepare_real_viewer(stage / "scripts", raster_zip, graph, pdf_path)
            with running_server(html, raster, pdf) as base:
                http = qualify_http(base, pdf)
                result["http_checks"] = http["checks"]
                result["http_checks_pass"] = http["count"]
                result["html_sha256"] = http["html_sha256"]
                result["http_pdf_sha256"] = http["http_pdf_sha256"]
                result["http_png_sha256"] = http["http_png_sha256"]
                result["original_full_workspace_http"] = "PASS"
                if browser:
                    from playwright.sync_api import sync_playwright
                    with sync_playwright() as pw:
                        browser_inst = pw.chromium.launch(headless=True)
                        try:
                            page = browser_inst.new_page(viewport={"width": 390, "height": 844})
                            page.goto(base + "/drawings/TAV-02S", wait_until="domcontentloaded", timeout=30000)
                            page.locator("#cewNodePicker button[data-node='31']").click()
                            page.locator("#cewNodePicker button[data-node='32']").click()
                            selection = page.locator("#cewNodeSelection").inner_text()
                            if not selection.startswith("Pilastro 32 "):
                                raise AssertionError("FULL_BROWSER_SELECTION_FAILED")
                            if page.locator("#drawingSvg").count() != 1:
                                raise AssertionError("FULL_BROWSER_REAL_VIEWER_MISSING")
                            result["real_http_browser"] = "PASS"
                        finally:
                            browser_inst.close()
                else:
                    result["real_http_browser"] = "NOT_RUN"
        finally:
            while str(stage / "scripts") in sys.path:
                sys.path.remove(str(stage / "scripts"))
            for k in ("cew_drawing_viewer", "cew_source_evidence_workspace"):
                module = sys.modules.get(k)
                if module and str(stage) in str(getattr(module, "__file__", "")):
                    sys.modules.pop(k, None)
    if report_path:
        report_path = Path(report_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description="CEW — collaudo del vero visualizzatore documentale originale")
    p.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument("--raster-zip", type=Path, required=True)
    p.add_argument("--pdf", type=Path, required=True)
    p.add_argument("--browser", action="store_true", help="richiede Chromium e accesso HTTP locale")
    p.add_argument("--report", type=Path)
    args = p.parse_args(argv)
    print(json.dumps(run(args.repo_root, args.raster_zip, args.pdf, browser=args.browser,
                         report_path=args.report), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())