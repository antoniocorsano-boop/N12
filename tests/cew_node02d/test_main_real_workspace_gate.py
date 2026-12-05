"""Causal gate: original host main must refuse untrusted workspace before serving."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock
import unittest
from experiments.cew_node02c import host_server
from experiments.cew_node02d.legacy_workspace_integrity import HistoricalWorkspaceIntegrityError

class MainGateTests(unittest.TestCase):
    def test_main_rejects_missing_exact_historical_registries(self):
        with TemporaryDirectory() as d:
            with mock.patch.object(host_server, 'LEGACY', Path(d)/'scripts'):
                with mock.patch.dict('os.environ',{'CEW_TAV02S_RASTER_ZIP':'/missing/verified.zip'}):
                    with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError,'HISTORICAL_WORKSPACE_FILE_MISSING'):
                        host_server.main()

if __name__=='__main__':unittest.main()