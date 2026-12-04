"""Production main must not start when only the local test fixture is available."""
from unittest import mock
import unittest
from experiments.cew_node02d.legacy_workspace_integrity import (
    HistoricalWorkspaceIntegrityError, qualify_historical_workspace
)
from pathlib import Path

class DeploymentIntegrityTests(unittest.TestCase):
    def test_incomplete_historical_workspace_cannot_pass_release_gate(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(HistoricalWorkspaceIntegrityError):
                qualify_historical_workspace(Path(d))

    def test_pins_are_nine_immutable_blobs(self):
        from experiments.cew_node02d.legacy_workspace_integrity import EXPECTED_BLOBS
        self.assertEqual(len(EXPECTED_BLOBS),9)
        self.assertEqual(len(set(EXPECTED_BLOBS.values())),9)
        self.assertTrue(all(len(x)==40 for x in EXPECTED_BLOBS.values()))

if __name__=='__main__': unittest.main()