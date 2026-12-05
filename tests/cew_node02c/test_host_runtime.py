import hashlib
import io
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile
from experiments.cew_node02c.host_runtime import (
    PAGE_SIZE_PT, RASTER_SIZE_PX, ZIP_ENTRY, ORIGINAL_VIEWER_BLOB_SHA,
    _git_blob_sha, bridge_page_record, transient_page_record, verified_raster,
    verified_local_pdf, prepare_real_viewer,
)

class HostRuntimeTests(unittest.TestCase):
    def test_exact_frame(self):
        a=transient_page_record()
        self.assertEqual(a['logical_source_code'],'TAV-02S')
        self.assertEqual(a['readiness_state'],'READY')
        self.assertFalse(a['canonical_write_authorized'])
        self.assertEqual((float(a['source_width']),float(a['source_height'])),PAGE_SIZE_PT)
    def test_bridge_frame(self):
        p=bridge_page_record()
        self.assertEqual((p['raster_width_px'],p['raster_height_px']),RASTER_SIZE_PX)
        self.assertFalse('z_m' in p)
    def test_git_blob_correct(self):
        self.assertEqual(_git_blob_sha(b'hello'),hashlib.sha1(b'blob 5\0hello').hexdigest())
    def test_bad_zip_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'data.zip'
            with zipfile.ZipFile(path,'w') as z:z.writestr(ZIP_ENTRY,b'not a raster')
            with self.assertRaisesRegex(ValueError,'SOURCE_RASTER_SHA256_MISMATCH'):
                verified_raster(path)
    def test_duplicate_zip_member_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'data.zip'
            with zipfile.ZipFile(path,'w') as z:
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore');z.writestr(ZIP_ENTRY,b'x');z.writestr(ZIP_ENTRY,b'y')
            with self.assertRaisesRegex(ValueError,'SOURCE_RASTER_ENTRY_MISSING_OR_DUPLICATED'):
                verified_raster(path)
    def test_tampered_primary_pdf_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'tav02.pdf';path.write_bytes(b'%PDF-tampered')
            with self.assertRaisesRegex(ValueError,'PRIMARY_PDF_SHA256_MISMATCH'):
                verified_local_pdf(path)
    def test_original_viewer_required_before_any_render(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            with zipfile.ZipFile(p/'source.zip','w') as z:z.writestr(ZIP_ENTRY,b'wrong')
            with self.assertRaisesRegex(ValueError,'SOURCE_RASTER_SHA256_MISMATCH'):
                prepare_real_viewer(p,p/'source.zip',{})
    def test_original_viewer_blob_constant(self):
        self.assertEqual(ORIGINAL_VIEWER_BLOB_SHA,'b9ffd46fdf6a9e57c91d5df9ef1b0b461733feaa')
    @unittest.skipUnless(Path('/mnt/data/cew-cal01-structural-grid-primary-sources-02c637e4.zip').exists(), 'local source archive unavailable')
    def test_exact_300dpi_original_raster(self):
        b=verified_raster(Path('/mnt/data/cew-cal01-structural-grid-primary-sources-02c637e4.zip'))
        self.assertEqual(len(b),18089695)

if __name__=='__main__': unittest.main()