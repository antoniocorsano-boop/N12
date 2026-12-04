"""Read-only local HTTP host for the recovered original CEW drawing viewer.

Usage (from repo root):
CEW_TAV02S_RASTER_ZIP=/path/to/cew-cal01-structural-grid-primary-sources-02c637e4.zip \
 python -m experiments.cew_node02c.host_server
Optionally CEW_TAV02S_PDF points to the exact original 660309-byte PDF, SHA-checked.
"""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from PIL import Image

from .host_runtime import SOURCE_ID, PDF_SHA256, PDF_ARCHIVE_COMMIT, verified_raster, verified_local_pdf, prepare_real_viewer, load_graph
from experiments.cew_node02d.legacy_workspace_integrity import qualify_historical_workspace

ROOT = Path(__file__).resolve().parents[2]
LEGACY = Path(__file__).resolve().parent / "legacy" / "scripts"
ALLOWED_DPI = {54, 72, 90, 120}


def make_handler(html: str, raster: bytes, pdf: bytes | None):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            address = urlparse(self.path)
            if address.path in ("/", "/drawings"):
                self.send_response(303)
                self.send_header("Location", f"/drawings/{SOURCE_ID}")
                self.end_headers()
                return
            if address.path == f"/drawings/{SOURCE_ID}":
                return self._send(html.encode("utf-8"), "text/html; charset=utf-8")
            if address.path == f"/api/drawing/render/{SOURCE_ID}":
                args = parse_qs(address.query)
                try:
                    dpi = int(args.get("dpi", ["90"])[0])
                except ValueError:
                    return self._reject(400, "UNSUPPORTED_DRAWING_DPI")
                if dpi not in ALLOWED_DPI:
                    return self._reject(400, "UNSUPPORTED_DRAWING_DPI")
                # Display-scale derivative of independently verified 300-dpi raster.
                with Image.open(BytesIO(raster)) as source:
                    size = (round(source.width * dpi / 300), round(source.height * dpi / 300))
                    reduced = source.resize(size, Image.Resampling.BILINEAR)
                    buf = BytesIO()
                    reduced.save(buf, format="PNG")
                return self._send(buf.getvalue(), "image/png")
            if address.path == f"/api/source/pdf/{SOURCE_ID}":
                if pdf is None:
                    return self._reject(503, "ORIGINAL_PDF_NOT_MATERIALIZED_LOCALLY; SEE_GITHUB_IMMUTABLE_ARCHIVE")
                return self._send(pdf, "application/pdf")
            if address.path == f"/sources/{SOURCE_ID}":
                result = {
                    "source": SOURCE_ID,
                    "archive_commit": PDF_ARCHIVE_COMMIT,
                    "sha256": PDF_SHA256,
                    "original_pdf_available_locally": pdf is not None,
                    "authority": "PRIMARY_PDF_IS_AUTHORITY; VIEWER_IS_READ_ONLY_DERIVATIVE",
                    "canonical_write_authorized": False,
                    "model_xyz_qualified": False,
                }
                return self._send((json.dumps(result, indent=2) + "\n").encode(), "application/json")
            return self._reject(404, "NOT_FOUND")

        def _send(self, content: bytes, content_type: str):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def _reject(self, status: int, code: str):
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(code.encode())
    return Handler


def main():
    raster_path = os.environ.get("CEW_TAV02S_RASTER_ZIP", "")
    if not raster_path:
        raise SystemExit("EVIDENCE_REQUIRED: CEW_TAV02S_RASTER_ZIP")
    pdf_path = Path(os.environ["CEW_TAV02S_PDF"]) if os.environ.get("CEW_TAV02S_PDF") else None
    # Production gate: refuse a fixture, altered legacy viewer or missing registries.
    qualify_historical_workspace(LEGACY.parent)
    graph = load_graph(ROOT)
    raster = verified_raster(Path(raster_path))
    html = prepare_real_viewer(LEGACY, Path(raster_path), graph, pdf_path)
    pdf = verified_local_pdf(pdf_path) if pdf_path else None
    server = ThreadingHTTPServer(("127.0.0.1", 8765), make_handler(html, raster, pdf))
    print("CEW original viewer, source-bound review: http://127.0.0.1:8765/drawings/TAV-02S", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()

if __name__ == "__main__":
    main()