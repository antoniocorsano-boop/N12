from pathlib import Path
import hashlib
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import importlib.util

P = Path(__file__).resolve().parents[2] / 'experiments/cew_depot01/build_depot.py'
if not P.is_file():
    P = Path(__file__).resolve().parents[1] / 'build_depot.py'  # standalone package
spec = importlib.util.spec_from_file_location('depot', P)
depot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(depot)

class DepotTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.primary = self.root / 'primary.pdf'
        self.pdfdata = b'%PDF-1.4\nexample validated fixture\n%%EOF'
        self.primary.write_bytes(self.pdfdata)
        self.old = (depot.SOURCE_BYTES, depot.SOURCE_SHA256, depot.SOURCE_BLOB)
        depot.SOURCE_BYTES = len(self.pdfdata)
        depot.SOURCE_SHA256 = hashlib.sha256(self.pdfdata).hexdigest()
        depot.SOURCE_BLOB = depot.git_blob(self.pdfdata)
        self.addCleanup(self.restore)
        (self.root / 'experiments/cew_node02c/legacy/scripts').mkdir(parents=True)
        self.legacy = self.root / 'experiments/cew_node02c/legacy/scripts/viewer.py'
        self.legacy.write_bytes(b'validated historical test fixture')
        self.original = depot.LEGACY
        depot.LEGACY = {'scripts/viewer.py': depot.git_blob(self.legacy.read_bytes())}
    def restore(self):
        depot.SOURCE_BYTES,depot.SOURCE_SHA256,depot.SOURCE_BLOB=self.old
        depot.LEGACY=self.original
    def test_build_reproducible_archive(self):
        a=self.root/'a.zip';b=self.root/'b.zip'
        x=depot.build(self.root,self.primary,a,include_reused=False)
        y=depot.build(self.root,self.primary,b,include_reused=False)
        self.assertEqual(x['sha256'],y['sha256'])
        with ZipFile(a) as z:
            self.assertEqual(z.read('source/TAV-02S/tavola2-2.pdf'),self.pdfdata)
            self.assertEqual(z.read('legacy/scripts/viewer.py'),self.legacy.read_bytes())
            self.assertFalse(__import__('json').loads(z.read('MANIFEST.json'))['canonical_structural_write_authorized'])
    def test_tampered_primary_blocked(self):
        self.primary.write_bytes(self.pdfdata+b'x')
        with self.assertRaisesRegex(ValueError,'PRIMARY_SOURCE_LENGTH'):depot.build(self.root,self.primary,self.root/'out.zip',include_reused=False)
    def test_replaced_blob_blocked(self):
        self.legacy.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'LEGACY_GIT_BLOB_MISMATCH'):depot.build(self.root,self.primary,self.root/'out.zip',include_reused=False)
    def test_missing_legacy_blocked(self):
        self.legacy.unlink()
        with self.assertRaisesRegex(ValueError,'LEGACY_MISSING'):depot.build(self.root,self.primary,self.root/'out.zip',include_reused=False)
    def test_primary_symlink_blocked(self):
        self.primary.unlink();self.primary.symlink_to(self.legacy)
        with self.assertRaisesRegex(ValueError,'PRIMARY_MISSING_OR_SYMLINK'):depot.build(self.root,self.primary,self.root/'out.zip',include_reused=False)
    def test_output_partial_protection(self):
        (self.root/'out.zip.partial').touch()
        with self.assertRaisesRegex(ValueError,'PARTIAL_ARCHIVE_ALREADY_EXISTS'):depot.build(self.root,self.primary,self.root/'out.zip',include_reused=False)
    def test_missing_reused_component_blocked(self):
        with self.assertRaisesRegex(ValueError,'REUSED_COMPONENT_MISSING'):depot.build(self.root,self.primary,self.root/'out.zip',include_reused=True)
    def test_original_pdf_contract_kept(self):
        self.assertEqual(len(depot.LEGACY),1)
        self.assertEqual(len(depot.REUSED),7)
        self.assertNotEqual(depot.ARCHIVE_COMMIT,'')

if __name__=='__main__':unittest.main()