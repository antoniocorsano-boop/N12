from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from cew_spiral.contracts import CLOSED_AUTHORITY_KEYS


def authority():
    return dict.fromkeys(CLOSED_AUTHORITY_KEYS, False) | {"engineering_authority_effect": "NONE"}


def residual():
    return {
        "residual_id": "R-Q07",
        "blocker_class": "PROPERTY",
        "model_impact": 1,
        "acquisition_cost_class": "LOW",
        "evidence": {
            "qualified_source_native_available": True,
            "governed_raster_available": False,
            "historical_only": False,
        },
    }


class RouteReviewCliTests(unittest.TestCase):
    def invoke(self, contents):
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / "request.json"
            request.write_text(contents, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", "-m", "cew_spiral.route_review", str(request)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(request.read_text(encoding="utf-8"), contents)
            self.assertEqual(list(Path(directory).iterdir()), [request])
            return result

    def request(self, snapshot, item=None):
        return json.dumps({"authority": snapshot, "residuals": [item if item is not None else residual()]})

    def assert_rejected(self, contents, code):
        result = self.invoke(contents)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr.strip(), code)

    def test_consumes_three_documentary_routes(self):
        for native, raster, expected in (
            (True, False, "QUALIFIED_SOURCE_NATIVE"),
            (False, True, "GOVERNED_RASTER_OCR"),
            (False, False, "MANUAL_OR_NEW_PRIMARY_EVIDENCE"),
        ):
            with self.subTest(route=expected):
                row = residual()
                row["evidence"]["qualified_source_native_available"] = native
                row["evidence"]["governed_raster_available"] = raster
                result = self.invoke(self.request(authority(), row))
                self.assertEqual(result.returncode, 0, result.stderr)
                output = json.loads(result.stdout)
                self.assertEqual(output["route"], expected)
                self.assertEqual(output["selected_residual_id"], "R-Q07")
                for field in ("authority_before", "authority_after"):
                    self.assertEqual(output["receipt"][field], authority())
                    for key in CLOSED_AUTHORITY_KEYS:
                        self.assertIs(output["receipt"][field][key], False)
                self.assertIs(output["promotion_authorized"], False)
                self.assertIs(output["structural_truth_decided"], False)

    def test_rejects_all_missing_authority_fields(self):
        for key in sorted(CLOSED_AUTHORITY_KEYS):
            with self.subTest(key=key):
                snapshot = authority()
                del snapshot[key]
                self.assert_rejected(self.request(snapshot), "Q07_SNAPSHOT_KEYS")

    def test_rejects_open_and_non_boolean_authority(self):
        for key in sorted(CLOSED_AUTHORITY_KEYS):
            for value in (True, 1, 0, "false", None):
                with self.subTest(key=key, value=value):
                    self.assert_rejected(
                        self.request(authority() | {key: value}), "Q07_AUTHORITY_MUST_BE_CLOSED"
                    )

    def test_rejects_duplicate_authority_key(self):
        key = "canonical_write_authorized"
        contents = self.request(authority()).replace(f'"{key}": false', f'"{key}": null, "{key}": false')
        self.assert_rejected(contents, "Q07_REQUEST_JSON_INVALID")

    def test_rejects_unknown_authority_key_and_engineering_effect(self):
        self.assert_rejected(self.request(authority() | {"unexpected": False}), "Q07_SNAPSHOT_KEYS")
        self.assert_rejected(self.request(authority() | {"engineering_authority_effect": None}), "Q07_ENGINEERING_EFFECT")

    def test_rejects_ambiguous_evidence_flag(self):
        row = residual()
        row["evidence"]["qualified_source_native_available"] = "false"
        self.assert_rejected(self.request(authority(), row), "Q07_EVIDENCE_FLAGS")

    def test_consumer_rejects_unqualified_output(self):
        from cew_spiral.route_review import main
        from cew_spiral.router import route_next_residual

        snapshot = authority()
        decision = route_next_residual([residual()], authority=snapshot)
        corrupt_receipt = dict(decision["receipt"])
        corrupt_receipt["promotion_authorized"] = 0
        for changes in (
            {"authority_before": {}},
            {"authority_after": snapshot | {"canonical_write_authorized": True}},
            {"promotion_authorized": True},
            {"structural_truth_decided": 0},
            {"human_review_required_for_promotion": False},
            {"receipt": corrupt_receipt},
        ):
            with self.subTest(fields=tuple(changes)), tempfile.TemporaryDirectory() as directory:
                request = Path(directory) / "request.json"
                request.write_text(self.request(snapshot), encoding="utf-8")
                stdout, stderr = StringIO(), StringIO()
                with (
                    patch("cew_spiral.route_review.route_next_residual", return_value=decision | changes),
                    redirect_stdout(stdout),
                    redirect_stderr(stderr),
                ):
                    self.assertEqual(main([str(request)]), 2)
                self.assertEqual(stdout.getvalue(), "")
                self.assertTrue(stderr.getvalue().startswith("Q07_"))
