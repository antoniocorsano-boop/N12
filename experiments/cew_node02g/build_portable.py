"""Portable, evidence-verified viewing projection of the ORIGINAL CEW drawing viewer.

This is not a replacement source record, a canonical Page or a network deployment.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import importlib
import io
import json
from pathlib import Path
import sys

from PIL import Image

from experiments.cew_node02e.source_materialization import historical_workspace_from_checkout
from experiments.cew_node02f.real_host_qualification import attest_imported_originals, refuse_unqualified_imports
from experiments.cew_node02c.host_runtime import (
    SOURCE_ID, PDF_SHA256, RASTER_PNG_SHA256,
    load_graph, prepare_real_viewer, verified_local_pdf, verified_raster,
)


def _embedded_image(raster: bytes, display_dpi: int = 72) -> bytes:
    if display_dpi not in (54,72,90):
        raise ValueError('UNSUPPORTED_PORTABLE_DPI')
    Image.MAX_IMAGE_PIXELS = 120_000_000  # The exact source is 90,604,224 verified pixels.
    with Image.open(io.BytesIO(raster)) as im:
        size=(round(im.width*display_dpi/300),round(im.height*display_dpi/300))
        resized=im.resize(size,Image.Resampling.BILINEAR)
        out=io.BytesIO()
        resized.save(out,format='PNG', optimize=True)
    return out.getvalue()


def convert_original_html(original: str, png: bytes, pdf: bytes) -> str:
    """Keep the original SVG/pan/zoom/rotation/selection code; replace only server links."""
    if original.count('id="drawingSvg"')!=1 or original.count('id="cewNodePicker"')!=1:
        raise ValueError('ORIGINAL_VIEWER_DOM_CONTRACT_MISMATCH')
    marker=f'/api/drawing/render/{SOURCE_ID}?dpi=90'
    if original.count(marker)!=1:
        raise ValueError('ORIGINAL_RASTER_ROUTE_MISMATCH')
    image_uri='data:image/png;base64,'+base64.b64encode(png).decode('ascii')
    pdf_uri='data:application/pdf;base64,'+base64.b64encode(pdf).decode('ascii')
    output=original.replace(marker,image_uri,1)
    pdf_route=f'/api/source/pdf/{SOURCE_ID}'
    if output.count(pdf_route)!=1:
        raise ValueError('ORIGINAL_PDF_ROUTE_MISMATCH')
    output=output.replace(pdf_route,pdf_uri,1)
    # Never leave server-only navigation that silently fails in an offline file.
    output=output.replace('href="/drawings"','href="#cewPortableSources"')
    output=output.replace(f'href="/sources/{SOURCE_ID}"','href="#cewPortableSources"')
    if 'href="/api/' in output or 'href="/sources/' in output or 'href="/drawings' in output:
        raise ValueError('REMOTE_ROUTE_STILL_PRESENT')
    details=(
        '<section id="cewPortableSources" role="note" style="background:white;border:1px solid #d8dde3;'
        'margin:0 auto 24px;padding:14px;max-width:1450px;overflow-wrap:anywhere;word-break:break-word;border-radius:10px;font:13px system-ui">'
        '<strong>Consultazione CEW senza connessione · sola lettura</strong>'
        '<p>Fonte: TAV-02S, documento originale verificato. L’immagine incorporata è un ausilio di lettura'
        ' ridimensionato; il PDF incorporato conserva i byte originali.</p>'
        '<p><strong>Limiti:</strong> interassi documentali non equivalgono a coordinate X/Y/Z; '
        'nessuna scrittura canonica, nessuna validazione strutturale e nessuna sincronizzazione.</p>'
        f'<p>SHA-256 del PDF primario: <code>{html.escape(PDF_SHA256)}</code></p>'
        '<p>Il PDF incorporato è consultabile dal pulsante “PDF verificato” nella barra superiore.'
        ' Alcuni navigatori mobili possono limitarne l’apertura da un file locale.</p>'
        '</section>'
    )
    if output.count('</main>')!=1:
        raise ValueError('ORIGINAL_MAIN_BOUNDARY_MISMATCH')
    return output.replace('</main>','</main>'+details,1)


def generate(root: Path, raster_zip: Path, original_pdf: Path, destination: Path) -> dict:
    root=Path(root);destination=Path(destination)
    pdf=verified_local_pdf(Path(original_pdf))
    raster=verified_raster(Path(raster_zip))
    with historical_workspace_from_checkout(root) as stage:
        refuse_unqualified_imports(stage)
        sys.path.insert(0,str(stage/'scripts'))
        try:
            audit=attest_imported_originals(stage)
            original=prepare_real_viewer(stage/'scripts', Path(raster_zip),load_graph(root),Path(original_pdf))
        finally:
            while str(stage/'scripts') in sys.path:
                sys.path.remove(str(stage/'scripts'))
            for k in ('cew_drawing_viewer','cew_source_evidence_workspace'):
                module=sys.modules.get(k)
                if module and str(stage) in str(getattr(module,'__file__','')):
                    del sys.modules[k]
    png=_embedded_image(raster)
    output=convert_original_html(original,png,pdf)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(output,encoding='utf-8')
    if destination.stat().st_size>12_000_000:
        raise ValueError('PORTABLE_ARTIFACT_TOO_LARGE')
    return {'schema':'CEW_NODE02G_PORTABLE_ORIGINAL_VIEWER_v1',
            'source':'TAV-02S','original_pdf_sha256':PDF_SHA256,
            'original_pdf_bytes':len(pdf),'original_raster_sha256':RASTER_PNG_SHA256,
            'embedded_view_raster_sha256':hashlib.sha256(png).hexdigest(),
            'portable_html_sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),
            'portable_html_bytes':destination.stat().st_size,
            'historical_modules':audit,
            'original_viewer_code_reused':True,'full_http_browser_test':False,
            'canonical_write_authorized':False,'structural_xyz_qualified':False}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--raster-zip',type=Path,required=True)
    parser.add_argument('--pdf',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    opts=parser.parse_args()
    report=generate(opts.root,opts.raster_zip,opts.pdf,opts.out)
    opts.receipt.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='historical_modules'},indent=2))

if __name__=='__main__':main()