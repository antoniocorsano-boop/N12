import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main, mock

from experiments.cew_node02e.source_materialization import (
    acquire_primary_pdf, historical_workspace_from_checkout,
    PRIMARY_URL, preflight_full_host,
)
from experiments.cew_node02d.legacy_workspace_integrity import (
    EXPECTED_BLOBS, HistoricalWorkspaceIntegrityError, qualify_historical_workspace,
)

class Response(BytesIO):
    pass

TEST_PDF = b'%PDF-1.5\nTEST-ONLY-UNTRUSTED-DUMMY\n'
TEST_DIGEST = hashlib.sha256(TEST_PDF).hexdigest()

class MaterializationTests(TestCase):
    def test_existing_cache_exact_digest(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source.pdf';p.write_bytes(TEST_PDF)
            r=acquire_primary_pdf(p, expected_hash=TEST_DIGEST, expected_size=len(TEST_PDF),opener=lambda *a,**k:self.fail('NETWORK_NOT_ALLOWED'))
            self.assertEqual(r['origin'],'VERIFIED_EXISTING_CACHE');self.assertFalse(r['canonical_write_authorized'])
    def test_explicit_acquisition_exact_digest(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source.pdf'
            r=acquire_primary_pdf(p,expected_hash=TEST_DIGEST,expected_size=len(TEST_PDF),opener=lambda *a,**k:Response(TEST_PDF))
            self.assertEqual(p.read_bytes(),TEST_PDF);self.assertEqual(r['origin'],'PINNED_IMMUTABLE_ARCHIVE')
    def test_corrupt_network_rejected_without_cache(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source.pdf'
            with self.assertRaisesRegex(ValueError,'SHA256_MISMATCH'):
                acquire_primary_pdf(p,expected_hash=TEST_DIGEST,expected_size=len(TEST_PDF),opener=lambda *a,**k:Response(b'%PDF-2.0\n'+b'x'*(len(TEST_PDF)-9)))
            self.assertFalse(p.exists())
    def test_truncated_pdf_rejected(self):
        with TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,'SIZE_MISMATCH'):
                acquire_primary_pdf(Path(d)/'a.pdf',expected_hash=TEST_DIGEST,expected_size=len(TEST_PDF),opener=lambda *a,**k:Response(b'%PDF-'))
    def test_wrong_magic_rejected(self):
        with TemporaryDirectory() as d:
            fake=b'not pdf'
            with self.assertRaisesRegex(ValueError,'NOT_PDF'):
                acquire_primary_pdf(Path(d)/'a.pdf',expected_hash=hashlib.sha256(fake).hexdigest(),expected_size=len(fake),opener=lambda *a,**k:Response(fake))
    def test_existing_corrupt_cache_fails_closed(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source.pdf';p.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'SIZE_MISMATCH'):
                acquire_primary_pdf(p,expected_hash=TEST_DIGEST,expected_size=len(TEST_PDF))
    def test_existing_symlink_fails_closed(self):
        with TemporaryDirectory() as d:
            original=Path(d)/'original'; original.write_bytes(TEST_PDF)
            p=Path(d)/'cache';p.symlink_to(original)
            with self.assertRaisesRegex(ValueError,'UNSAFE'):
                acquire_primary_pdf(p,expected_hash=TEST_DIGEST,expected_size=len(TEST_PDF))
    def test_missing_workspace_blocks_before_host(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(HistoricalWorkspaceIntegrityError):
                with historical_workspace_from_checkout(Path(d)):pass
    def test_workspace_stage_requires_all_exact_blobs(self):
        with TemporaryDirectory() as d:
            # Use a smaller synthetic set with isolated pinned identities for causal test.
            root=Path(d);(root/'scripts').mkdir();p=root/'scripts/x.py';p.write_text('a=1\n')
            blob=hashlib.sha1(b'blob 4\0a=1\n').hexdigest()
            self.assertTrue(qualify_historical_workspace(root,expected={'scripts/x.py':blob})['code_and_registry_blobs_verified'])
            p.write_text('a=2\n')
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'BLOB_MISMATCH'):
                qualify_historical_workspace(root,expected={'scripts/x.py':blob})
    def test_primary_source_url_is_immutable_commit(self):
        self.assertIn('/78c20a52db4f391ce0d13b9705b9f04737e218c9/',PRIMARY_URL)
        self.assertTrue(PRIMARY_URL.endswith('/archive/documentazione_originaria/tavola2-2.pdf'))
    def test_source_url_cannot_switch_unchecked(self):
        with TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,'UNPINNED'):
                acquire_primary_pdf(Path(d)/'a.pdf',source_url='https://invalid.test/a.pdf',opener=lambda *a,**k:Response(TEST_PDF))
    def test_preflight_missing_historical_workspace_blocks(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(HistoricalWorkspaceIntegrityError):
                preflight_full_host(Path(d),Path(d)/'missing.zip',Path(d)/'missing.pdf')
    def test_authority_always_false(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source.pdf';p.write_bytes(TEST_PDF)
            r=acquire_primary_pdf(p,expected_hash=TEST_DIGEST,expected_size=len(TEST_PDF))
            for k in ('canonical_write_authorized','metric_calibration_authorized','xyz_node_qualified'):
                self.assertIs(r[k],False)

if __name__=='__main__':main(verbosity=2)

# CLI negative gates are tested independently; no contact with remote archive.
class CliGateTests(TestCase):
    def test_cli_requires_full_historical_workspace(self):
        from experiments.cew_node02e.source_materialization import main
        with TemporaryDirectory() as d:
            with self.assertRaises(HistoricalWorkspaceIntegrityError):
                main(['--repo-root', d])
    def test_cli_rejects_missing_pdf_destination_argument(self):
        from experiments.cew_node02e.source_materialization import main
        with TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as exc:
                main(['--repo-root',d,'--acquire-primary-pdf'])
            self.assertEqual(exc.exception.code,2)