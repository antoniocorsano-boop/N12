import tempfile
from pathlib import Path
import unittest
from experiments.cew_node02d.legacy_workspace_integrity import (
    EXPECTED_BLOBS, _git_blob, qualify_historical_workspace,
    HistoricalWorkspaceIntegrityError,
)

class HistoricalWorkspaceTests(unittest.TestCase):
    def test_exact_historical_workspace_if_present(self):
        import os
        repo=Path(os.environ.get('CEW_NODE02C_REPO_ROOT', Path(__file__).resolve().parents[2]))
        root=repo/'experiments/cew_node02c/legacy'
        if not (root/'data/canonical/CEW_PAGE_REGISTRY_v1.csv').is_file():
            self.skipTest('Original SourceWorkspace registries not mounted in local fixture')
        result=qualify_historical_workspace(root)
        self.assertEqual(len(result['verified_files']),9)
        self.assertFalse(result['production_e2e_pass'])

    def test_missing_original_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'HISTORICAL_WORKSPACE_FILE_MISSING'):
                qualify_historical_workspace(Path(d))

    def test_synthetic_exact_blobs_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'scripts').mkdir()
            p=root/'scripts/viewer.py';p.write_bytes(b'verified literal fixture')
            result=qualify_historical_workspace(root,expected={'scripts/viewer.py':_git_blob(p)})
            self.assertTrue(result['code_and_registry_blobs_verified'])
            self.assertFalse(result['canonical_write_authorized'])
            self.assertFalse(result['production_e2e_pass'])

    def test_modified_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'viewer.py';p.write_bytes(b'a');expected={'viewer.py':_git_blob(p)}
            p.write_bytes(b'b')
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'HISTORICAL_WORKSPACE_BLOB_MISMATCH'):
                qualify_historical_workspace(root,expected=expected)

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);target=root/'target';target.write_bytes(b'ok');(root/'alias').symlink_to(target)
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'HISTORICAL_WORKSPACE_FILE_MISSING'):
                qualify_historical_workspace(root,expected={'alias':_git_blob(target)})

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'UNSAFE_HISTORICAL_PATH'):
                qualify_historical_workspace(Path(d),expected={'../bypass':'a'*40})

    def test_empty_pins_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'EMPTY_HISTORICAL_WORKSPACE_MANIFEST'):
                qualify_historical_workspace(Path(d),expected={})

if __name__=='__main__':unittest.main(verbosity=2)