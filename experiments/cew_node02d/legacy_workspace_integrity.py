"""CEW-NODE02D — fail-closed identity gate for restored historical CEW SourceWorkspace.

Checks content, not presence alone. The pins are Git blob identities from the
frozen, previously qualified checkpoint; no remote reads or canonical writes.
"""
from __future__ import annotations

from pathlib import Path
import hashlib

HISTORICAL_VIEWER_CHECKPOINT = '94f26d36b4b3fa6f97891950e0f0bb05d9c2158d'
EXPECTED_BLOBS = {
    'scripts/cew_drawing_viewer.py': 'b9ffd46fdf6a9e57c91d5df9ef1b0b461733feaa',
    'scripts/cew_source_evidence_workspace.py': 'dac501dc11bd1986ea67fe8ecc6c5388ee709d6b',
    'data/canonical/tavole_originali_remote_index_v1.csv': '3deb14bd3eaf83041b43ae92586269ed2512c138',
    'data/canonical/CEW_PAGE_REGISTRY_v1.csv': '3b86db5d454053fbcdd874ac919ba6498eea6a07',
    'data/canonical/CEW_PAGE_TRANSFORM_REGISTRY_v1.csv': '2509c972044ada5026873f56fb4fafa14f8b7d1d',
    'data/canonical/CEW_EVIDENCE_REGION_REGISTRY_v1.csv': '35be28e2072246a51a4fb74e8c1636be7e12fcee',
    'data/canonical/CEW_SOURCE_VIEWER_BINDINGS_v1.csv': '2f56997ffafca36f83249fa12b32a280015c1a41',
    'data/canonical/CEW_DERIVED_ASSET_REGISTRY_v1.csv': '1279ec53ade231fb1264e57312984505c5d4277d',
    'data/canonical/CEW_ERW_RESOLUTION_TASKS_v1.csv': '17477ea590a37658bd4902e3c268c23a16c41b92',
}

class HistoricalWorkspaceIntegrityError(ValueError):
    pass


def _git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode('ascii')+b'\x00'+data).hexdigest()


def qualify_historical_workspace(root: Path, *, expected: dict[str, str] | None = None) -> dict:
    """Strictly compare every required file to pinned content identities.

    expected is injectable solely to test the mechanism on synthetic content;
    operational callers MUST omit it to use immutable checkpoint pins.
    """
    pins = EXPECTED_BLOBS if expected is None else expected
    if not pins:
        raise HistoricalWorkspaceIntegrityError('EMPTY_HISTORICAL_WORKSPACE_MANIFEST')
    accepted = []
    root = Path(root)
    for rel, required_blob in sorted(pins.items()):
        if rel.startswith('/') or '..' in Path(rel).parts:
            raise HistoricalWorkspaceIntegrityError('UNSAFE_HISTORICAL_PATH')
        path = root / rel
        if path.is_symlink() or not path.is_file():
            raise HistoricalWorkspaceIntegrityError(f'HISTORICAL_WORKSPACE_FILE_MISSING:{rel}')
        if _git_blob(path) != required_blob:
            raise HistoricalWorkspaceIntegrityError(f'HISTORICAL_WORKSPACE_BLOB_MISMATCH:{rel}')
        accepted.append(rel)
    return {
        'code_and_registry_blobs_verified': True,
        'checkpoint': HISTORICAL_VIEWER_CHECKPOINT,
        'verified_files': accepted,
        'authority': 'READ_ONLY_SOURCE_VIEWER_DEPENDENCY',
        'original_pdf_materialized': False,
        'production_e2e_pass': False,
        'canonical_write_authorized': False,
    }