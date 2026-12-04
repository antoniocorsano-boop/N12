"""CEW-NODE02D — local integration test of real recovered build_viewer HTML and actual HTTP responses.

Uses the original viewer bytes already independently proven and a constrained source-map
fixture, so it is NOT a complete historical SourceWorkspace acceptance test.
"""
from __future__ import annotations

from http.server import ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
import hashlib
import json
import struct
import unittest
import zipfile

import os
ROOT = Path(os.environ.get('CEW_NODE02C_REPO_ROOT', Path(__file__).resolve().parents[2]))
ZIP = Path(os.environ.get('CEW_TAV02S_RASTER_ZIP', '/mnt/data/cew-cal01-structural-grid-primary-sources-02c637e4.zip'))

from experiments.cew_node02c.host_runtime import (
    prepare_real_viewer, verified_raster, load_graph, ORIGINAL_VIEWER_BLOB_SHA,
    _git_blob_sha, PDF_SHA256
)
from experiments.cew_node02c.host_server import make_handler

class RealDrawingHttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not ZIP.is_file():
            raise unittest.SkipTest('EXACT_SOURCE_RASTER_NOT_AVAILABLE: no fictitious PASS')
        legacy = ROOT / 'experiments/cew_node02c/legacy/scripts'
        cls.graph = load_graph(ROOT)
        cls.raster = verified_raster(ZIP)
        cls.html = prepare_real_viewer(legacy, ZIP, cls.graph)
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(cls.html, cls.raster, None))
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_address[1]}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.thread.join(timeout=3); cls.server.server_close()

    def test_exact_original_viewer_code_loaded(self):
        p = ROOT/'experiments/cew_node02c/legacy/scripts/cew_drawing_viewer.py'
        self.assertEqual(_git_blob_sha(p.read_bytes()), ORIGINAL_VIEWER_BLOB_SHA)

    def test_real_viewer_http_html_and_content_type(self):
        with urlopen(self.url+'/drawings/TAV-02S') as r:
            html=r.read().decode(); self.assertEqual(r.status,200)
            self.assertIn('text/html', r.headers['Content-Type'])
            self.assertEqual(r.headers['Cache-Control'],'no-store')
        self.assertEqual(html,self.html)
        for marker in ('id="drawingSvg"','id="pageGroup"','id="cewNodeOverlay"','id="cewNodePicker"','id="cewNodeSourceGate"'):
            self.assertIn(marker,html)
        self.assertIn('SG-T02-02', html); self.assertIn('SG-T02-01',html)
        self.assertNotIn('z_m":', html)

    def test_original_viewer_redirect(self):
        import urllib.request
        with urllib.request.urlopen(self.url+'/') as r:
            self.assertTrue(r.url.endswith('/drawings/TAV-02S'))

    def test_png_route_corresponds_to_registered_300dpi_frame(self):
        with urlopen(self.url+'/api/drawing/render/TAV-02S?dpi=90') as r:
            data=r.read()
            self.assertEqual(r.status,200)
            self.assertEqual(r.headers['Content-Type'],'image/png')
        self.assertEqual(data[:8],b'\x89PNG\r\n\x1a\n')
        self.assertEqual(struct.unpack('>II',data[16:24]), (2105,3874))

    def test_original_pdf_unavailable_is_explicit_503_not_fake(self):
        with self.assertRaises(HTTPError) as err:
            urlopen(self.url+'/api/source/pdf/TAV-02S')
        self.assertEqual(err.exception.code,503)
        self.assertIn('ORIGINAL_PDF_NOT_MATERIALIZED',err.exception.read().decode())

    def test_primary_provenance_endpoint_no_authority(self):
        with urlopen(self.url+'/sources/TAV-02S') as r:
            p=json.loads(r.read())
        self.assertEqual(p['sha256'],PDF_SHA256)
        self.assertFalse(p['original_pdf_available_locally'])
        self.assertFalse(p['canonical_write_authorized'])
        self.assertFalse(p['model_xyz_qualified'])

    def test_unsupported_dpi_and_unknown_page_closed(self):
        for suffix,expected in [('/api/drawing/render/TAV-02S?dpi=300',400),('/api/drawing/render/TAV-02S?dpi=invalid',400),('/drawings/TAV-05S',404),('/api/source/pdf/TAV-05S',404)]:
            with self.subTest(suffix=suffix):
                with self.assertRaises(HTTPError) as e:urlopen(self.url+suffix)
                self.assertEqual(e.exception.code,expected)

    def test_raster_sha_matches_immutable_manifest(self):
        self.assertEqual(hashlib.sha256(self.raster).hexdigest(),'3859ec89efdf40d6b3d1279d3509784849bb47f7c949a6a8113835e6586d642f')

if __name__=='__main__':unittest.main(verbosity=2)