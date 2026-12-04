from __future__ import annotations

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
from unittest import TestCase, main, mock
import hashlib
import json
import sys

from experiments.cew_node02f.real_host_qualification import (
    refuse_unqualified_imports, attest_imported_originals, run, qualify_http,
)
from experiments.cew_node02d.legacy_workspace_integrity import HistoricalWorkspaceIntegrityError


class RealHostQualificationContractTests(TestCase):
    def test_refuse_imported_fixture(self):
        fake = ModuleType("cew_source_evidence_workspace")
        fake.__file__ = "/tmp/untrusted-fixture.py"
        with TemporaryDirectory() as d:
            with mock.patch.dict(sys.modules, {"cew_source_evidence_workspace": fake}):
                with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError, "UNTRUSTED_MODULE_ALREADY_LOADED"):
                    refuse_unqualified_imports(Path(d))

    def test_refuse_wrong_viewer_import(self):
        fake = ModuleType("cew_drawing_viewer")
        fake.__file__ = "/tmp/untrusted-viewer.py"
        with TemporaryDirectory() as d:
            with mock.patch.dict(sys.modules, {"cew_drawing_viewer": fake}):
                with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError, "UNTRUSTED_MODULE_ALREADY_LOADED"):
                    refuse_unqualified_imports(Path(d))

    def test_missing_original_workspace_fails_before_network(self):
        with TemporaryDirectory() as d:
            with self.assertRaisesRegex(HistoricalWorkspaceIntegrityError, "HISTORICAL_WORKSPACE_FILE_MISSING"):
                run(Path(d), Path(d)/"raster.zip", Path(d)/"primary.pdf")

    def test_import_identity_is_staged_and_pinned(self):
        with TemporaryDirectory() as d:
            with self.assertRaises((ModuleNotFoundError, HistoricalWorkspaceIntegrityError)):
                attest_imported_originals(Path(d))

    def test_no_report_written_on_incomplete_preflight(self):
        with TemporaryDirectory() as d:
            report = Path(d)/"results.json"
            with self.assertRaises(HistoricalWorkspaceIntegrityError):
                run(Path(d), Path(d)/"image.zip", Path(d)/"source.pdf", report_path=report)
            self.assertFalse(report.exists())

    def test_no_unverified_primary_substitute(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root/"source.pdf").write_bytes(b"%PDF-1.5\nnot an original source\n")
            with self.assertRaises(HistoricalWorkspaceIntegrityError):
                run(root, root/"missing.zip", root/"source.pdf")

    def test_original_http_contract_requires_pdf_exact_digest(self):
        from experiments.cew_node02f import real_host_qualification as mod
        with mock.patch.object(mod, "_get", return_value=(200, b"untrusted", {"Content-Type":"text/html"})):
            with self.assertRaisesRegex(AssertionError, "REAL_HOST_HTTP_FAILED"):
                qualify_http("http://localhost:12345", b"%PDF-dummy")

    def test_source_pins_and_no_auto_network(self):
        from experiments.cew_node02f import real_host_qualification as mod
        self.assertEqual(mod.ORIGINAL_SOURCE_WORKSPACE, "scripts/cew_source_evidence_workspace.py")
        self.assertTrue(mod.ORIGINAL_VIEWER.endswith("cew_drawing_viewer.py"))
        import inspect
        src = inspect.getsource(mod.run)
        self.assertNotIn("acquire_primary_pdf(", src)
        self.assertIn("preflight_full_host(", src)
        self.assertIn("attest_imported_originals(stage)", src)


if __name__ == "__main__":
    main(verbosity=2)