"""CEW-NODE02E — reproducible, source-bound materialization for the recovered viewer.

The GitHub checkout already contains the immutable 9-file historical workspace.
This module validates the checkout, stages only those exact files into a temporary
isolated worktree, and optionally acquires one primary PDF from a pinned Git blob.
No automatic authority elevation, canonical write or model-coordinate generation.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
from pathlib import Path
import shutil
import tempfile
from urllib.request import Request, urlopen

from experiments.cew_node02d.legacy_workspace_integrity import (
    EXPECTED_BLOBS, HistoricalWorkspaceIntegrityError, qualify_historical_workspace,
)
from experiments.cew_node02c.host_runtime import (
    PDF_ARCHIVE_COMMIT, PDF_SHA256, PAGE_SIZE_PT, verified_local_pdf,
)

REPO = "antoniocorsano-boop/N12"
PRIMARY_PATH = "archive/documentazione_originaria/tavola2-2.pdf"
PRIMARY_URL = f"https://raw.githubusercontent.com/{REPO}/{PDF_ARCHIVE_COMMIT}/{PRIMARY_PATH}"
PRIMARY_MAX_BYTES = 8 * 1024 * 1024
EXPECTED_PDF_SIZE = 660309


@contextmanager
def historical_workspace_from_checkout(repo_root: Path):
    """Produce a separately staged runnable workspace, preserving original bytes.

    This is not a replacement for the canonical registries. It holds a view-only
    checkpoint and is deleted when the context exits.
    """
    source = Path(repo_root) / "experiments/cew_node02c/legacy"
    evidence = qualify_historical_workspace(source)
    with tempfile.TemporaryDirectory(prefix="cew-node02e-") as temp:
        stage = Path(temp)
        for relative in EXPECTED_BLOBS:
            src = source / relative
            dst = stage / relative
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists() or dst.is_symlink():
                raise HistoricalWorkspaceIntegrityError("UNEXPECTED_STAGED_CONTENT")
            shutil.copyfile(src, dst, follow_symlinks=False)
        staged = qualify_historical_workspace(stage)
        if evidence["verified_files"] != staged["verified_files"]:
            raise HistoricalWorkspaceIntegrityError("STAGED_IDENTITY_DRIFT")
        yield stage


def acquire_primary_pdf(cache: Path, *, opener=urlopen, expected_hash=PDF_SHA256,
                        expected_size=EXPECTED_PDF_SIZE, source_url=PRIMARY_URL) -> dict:
    """Acquire only exact immutable PDF bytes; cache corruption fails closed.

    A caller must explicitly invoke acquisition. Never fetches during normal viewer
    startup and never replaces an existing primary PDF automatically.
    """
    cache = Path(cache)
    if cache.exists():
        if cache.is_symlink() or not cache.is_file():
            raise ValueError("PRIMARY_CACHE_UNSAFE")
        payload = cache.read_bytes()
        origin = "VERIFIED_EXISTING_CACHE"
    else:
        if source_url != PRIMARY_URL and expected_hash == PDF_SHA256:
            raise ValueError("UNPINNED_PRIMARY_SOURCE")
        if not source_url.startswith("https://"):
            raise ValueError("INSECURE_PRIMARY_SOURCE")
        response = opener(Request(source_url, headers={"Accept": "application/pdf", "User-Agent": "CEW-NODE02E-SourceVerifier"}), timeout=20)
        try:
            payload = response.read(PRIMARY_MAX_BYTES + 1)
        finally:
            response.close()
        origin = "PINNED_IMMUTABLE_ARCHIVE"
    if len(payload) != expected_size or len(payload) > PRIMARY_MAX_BYTES:
        raise ValueError("PRIMARY_SOURCE_SIZE_MISMATCH")
    if not payload.startswith(b"%PDF-"):
        raise ValueError("PRIMARY_SOURCE_NOT_PDF")
    if hashlib.sha256(payload).hexdigest() != expected_hash:
        raise ValueError("PRIMARY_SOURCE_SHA256_MISMATCH")
    if expected_hash == PDF_SHA256:
        # Enforce physical page dimensions and page count from actual bytes.
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError("REQUIRED_PDF_INSPECTOR_NOT_AVAILABLE") from exc
        with fitz.open(stream=payload, filetype="pdf") as pdf:
            if pdf.page_count != 1:
                raise ValueError("PRIMARY_SOURCE_PAGE_COUNT_MISMATCH")
            page = pdf[0]
            if max(abs(page.rect.width-PAGE_SIZE_PT[0]), abs(page.rect.height-PAGE_SIZE_PT[1])) > .75:
                raise ValueError("PRIMARY_SOURCE_MEDIA_BOX_MISMATCH")
    if origin == "PINNED_IMMUTABLE_ARCHIVE":
        cache.parent.mkdir(parents=True, exist_ok=True)
        if cache.is_symlink() or cache.exists():
            raise ValueError("PRIMARY_CACHE_CHANGED_DURING_DOWNLOAD")
        with tempfile.NamedTemporaryFile(prefix=".cew-verified-", suffix=".pdf", dir=cache.parent, delete=False) as out:
            tmp = Path(out.name)
            try:
                out.write(payload)
                out.flush()
                import os
                os.fsync(out.fileno())
            except BaseException:
                tmp.unlink(missing_ok=True)
                raise
        try:
            # Refuse replacement even if another downloader raced this one.
            if cache.exists() or cache.is_symlink():
                raise ValueError("PRIMARY_CACHE_CHANGED_DURING_DOWNLOAD")
            # Hard link is atomic, exclusive and fails if target already exists.
            import os
            os.link(tmp, cache)
        finally:
            tmp.unlink(missing_ok=True)
    return {
        "source_id": "TAV-02S",
        "source_url": PRIMARY_URL if expected_hash == PDF_SHA256 else "TEST_ONLY_SOURCE",
        "archive_commit": PDF_ARCHIVE_COMMIT,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bytes": len(payload),
        "cache_path": str(cache),
        "origin": origin,
        "source_verification": "VERIFIED_READ_ONLY",
        "canonical_write_authorized": False,
        "metric_calibration_authorized": False,
        "xyz_node_qualified": False,
    }


def preflight_full_host(repo_root: Path, raster_zip: Path, pdf_path: Path) -> dict:
    """Actual full-host preflight, without a network call or starting the server."""
    from experiments.cew_node02c.host_runtime import verified_raster
    source = Path(repo_root) / "experiments/cew_node02c/legacy"
    verified = qualify_historical_workspace(source)
    pdf = verified_local_pdf(Path(pdf_path))
    raster = verified_raster(Path(raster_zip))
    return {"workspace_files": len(verified["verified_files"]),
            "primary_pdf_sha256": hashlib.sha256(pdf).hexdigest(),
            "raster_sha256": hashlib.sha256(raster).hexdigest(),
            "ready_for_real_host_attempt": True,
            "full_browser_e2e_pass": False,
            "canonical_write_authorized": False}


def main(argv: list[str] | None = None) -> int:
    """Operator-facing local preflight; never promotes 3D geometry or launches CI."""
    import argparse
    import json
    parser = argparse.ArgumentParser(description="CEW — verifica del visualizzatore documentale")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--pdf-cache", type=Path)
    parser.add_argument("--raster-zip", type=Path)
    parser.add_argument("--acquire-primary-pdf", action="store_true", help="Download esplicito da commit immutabile")
    args = parser.parse_args(argv)
    repository = args.repo_root.resolve()
    if args.acquire_primary_pdf and args.pdf_cache is None:
        parser.error("--acquire-primary-pdf richiede --pdf-cache")
    with historical_workspace_from_checkout(repository) as stage:
        result = {"historical_workspace": "PASS", "verified_files": len(EXPECTED_BLOBS),
                  "checkpoint": "94f26d36b4b3fa6f97891950e0f0bb05d9c2158d",
                  "source_workspace_staged_temporarily": True, "canonical_write_authorized": False,
                  "qualified_xyz": 0}
        if args.acquire_primary_pdf:
            result["primary_pdf"] = acquire_primary_pdf(args.pdf_cache)
        elif args.pdf_cache is not None:
            result["primary_pdf"] = acquire_primary_pdf(args.pdf_cache, opener=lambda *a, **k: (_ for _ in ()).throw(RuntimeError("NETWORK_DISABLED_IN_PREFLIGHT")))
        if args.raster_zip is not None:
            if args.pdf_cache is None:
                parser.error("--raster-zip richiede --pdf-cache per collaudo integrato")
            from experiments.cew_node02c.host_runtime import verified_raster
            original = verified_raster(args.raster_zip)
            result["raster_sha256"] = hashlib.sha256(original).hexdigest()
            result["ready_for_local_browser_e2e"] = True
        else:
            result["ready_for_local_browser_e2e"] = False
        print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())