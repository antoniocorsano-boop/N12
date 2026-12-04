import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import build_portable as subject

BASE='''<!doctype html><html><body><main><svg id="drawingSvg"><g id="pageGroup"><image href="/api/drawing/render/TAV-02S?dpi=90" /></g></svg><nav id="cewNodePicker"></nav><a href="/api/source/pdf/TAV-02S">PDF verificato</a><a href="/drawings">Tavole</a><a href="/sources/TAV-02S">Provenienza</a></main></body></html>'''
class PortableContract(unittest.TestCase):
    def test_exact_verified_source_routing(self):
        page=subject.convert_original_html(BASE,b'\x89PNG\r\n\x1a\n',b'%PDF-X')
        self.assertIn('data:image/png;base64,',page)
        self.assertIn('data:application/pdf;base64,',page)
        self.assertNotIn('href="/api/',page)
        self.assertNotIn('href="/sources/',page)
        self.assertIn('id="drawingSvg"',page)
        self.assertIn('cewPortableSources',page)
        self.assertIn('overflow-wrap:anywhere',page)
        self.assertIn('nessuna scrittura canonica',page)

    def test_rejects_missing_original_svg(self):
        with self.assertRaisesRegex(ValueError,'ORIGINAL_VIEWER_DOM_CONTRACT_MISMATCH'):
            subject.convert_original_html(BASE.replace('drawingSvg','wrongSvg'),b'p',b'f')

    def test_rejects_missing_node_picker(self):
        with self.assertRaisesRegex(ValueError,'ORIGINAL_VIEWER_DOM_CONTRACT_MISMATCH'):
            subject.convert_original_html(BASE.replace('cewNodePicker','missing'),b'p',b'f')

    def test_rejects_duplicated_pdf_route(self):
        with self.assertRaisesRegex(ValueError,'ORIGINAL_PDF_ROUTE_MISMATCH'):
            subject.convert_original_html(BASE.replace('PDF verificato','PDF verificato</a><a href="/api/source/pdf/TAV-02S">PDF'),b'p',b'f')

    def test_rejects_missing_raster(self):
        with self.assertRaisesRegex(ValueError,'ORIGINAL_RASTER_ROUTE_MISMATCH'):
            subject.convert_original_html(BASE.replace('?dpi=90','?dpi=72'),b'p',b'f')

    def test_rejects_residual_remote_links(self):
        with self.assertRaisesRegex(ValueError,'REMOTE_ROUTE_STILL_PRESENT'):
            subject.convert_original_html(BASE.replace('</main>','<a href="/api/missing">A</a></main>'),b'p',b'f')

    def test_rejects_bad_main_boundary(self):
        with self.assertRaisesRegex(ValueError,'ORIGINAL_MAIN_BOUNDARY_MISMATCH'):
            subject.convert_original_html(BASE.replace('</main>','</div>'),b'p',b'f')

    def test_dpi_gate(self):
        with self.assertRaisesRegex(ValueError,'UNSUPPORTED_PORTABLE_DPI'):
            subject._embedded_image(b'not an image',300)

if __name__=='__main__': unittest.main()