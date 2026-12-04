import json
from io import BytesIO
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError
import unittest
from PIL import Image
from experiments.cew_node02c.host_server import make_handler

class LocalServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        buf=BytesIO(); Image.new('RGB',(16,24),'white').save(buf,format='PNG')
        cls.http=ThreadingHTTPServer(('127.0.0.1',0),make_handler('<!doctype html><svg id="drawingSvg"></svg>',buf.getvalue(),None))
        cls.thread=Thread(target=cls.http.serve_forever,daemon=True);cls.thread.start()
        cls.root=f'http://127.0.0.1:{cls.http.server_address[1]}'
    @classmethod
    def tearDownClass(cls):cls.http.shutdown();cls.thread.join(timeout=3);cls.http.server_close()
    def test_viewer_route(self):
        with urlopen(self.root+'/drawings/TAV-02S') as r:
            self.assertEqual(r.status,200)
            self.assertIn(b'drawingSvg',r.read())
    def test_pdf_unavailable_is_fail_closed(self):
        with self.assertRaises(HTTPError) as e: urlopen(self.root+'/api/source/pdf/TAV-02S')
        self.assertEqual(e.exception.code,503)
    def test_source_discloses_no_engineering_authority(self):
        with urlopen(self.root+'/sources/TAV-02S') as r:
            j=json.loads(r.read())
        self.assertFalse(j['canonical_write_authorized'])
        self.assertFalse(j['model_xyz_qualified'])
    def test_invalid_raster_dpi_rejected(self):
        with self.assertRaises(HTTPError) as e:urlopen(self.root+'/api/drawing/render/TAV-02S?dpi=300')
        self.assertEqual(e.exception.code,400)
    def test_raster_is_display_derivative(self):
        with urlopen(self.root+'/api/drawing/render/TAV-02S?dpi=90') as r:
            data=r.read()
        self.assertTrue(data.startswith(b'\x89PNG'))

if __name__=='__main__':unittest.main()