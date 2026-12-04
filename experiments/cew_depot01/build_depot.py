#!/usr/bin/env python3
"""CEW-DEPOT-01: immutable, fully verified, reproducible source depot.

This produces only a documentary/review asset, never canonical structural data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ARCHIVE_COMMIT = '78c20a52db4f391ce0d13b9705b9f04737e218c9'
SOURCE_BLOB = 'f29554feb301886888e018c51b163f3ee72f4bac'
SOURCE_SHA256 = 'cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f'
SOURCE_BYTES = 660309
LEGACY = {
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
REUSED = (
    'experiments/cew_node02b/viewer_bridge.py',
    'experiments/cew_node02c/host_runtime.py',
    'experiments/cew_node02c/host_server.py',
    'experiments/cew_node02d/legacy_workspace_integrity.py',
    'experiments/cew_node02e/source_materialization.py',
    'experiments/cew_node02f/real_host_qualification.py',
    'governance/cew-node01/CEW_NODE01_GRAPH_REPLAY_v1.json',
)


def git_blob(data: bytes) -> str:
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()


def verify_pdf(pdf: Path) -> bytes:
    if pdf.is_symlink() or not pdf.is_file():
        raise ValueError('PRIMARY_MISSING_OR_SYMLINK')
    data = pdf.read_bytes()
    if len(data) != SOURCE_BYTES or not data.startswith(b'%PDF-'):
        raise ValueError('PRIMARY_SOURCE_LENGTH_OR_SIGNATURE_MISMATCH')
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA256 or git_blob(data) != SOURCE_BLOB:
        raise ValueError('PRIMARY_SOURCE_DIGEST_MISMATCH')
    return data


def verify_legacy(root: Path) -> dict[str, bytes]:
    verified = {}
    for rel, expected in LEGACY.items():
        path = root / 'experiments/cew_node02c/legacy' / rel
        if path.is_symlink() or not path.is_file():
            raise ValueError('LEGACY_MISSING_OR_SYMLINK:' + rel)
        content = path.read_bytes()
        if git_blob(content) != expected:
            raise ValueError('LEGACY_GIT_BLOB_MISMATCH:' + rel)
        verified['legacy/' + rel] = content
    return verified


def fixed_write(z: ZipFile, name: str, data: bytes) -> None:
    info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    z.writestr(info, data, compresslevel=8)


def build(root: Path, primary: Path, output: Path, *, include_reused: bool = True) -> dict:
    source = verify_pdf(primary)
    files = {'source/TAV-02S/tavola2-2.pdf': source}
    files.update(verify_legacy(root))
    if include_reused:
        for rel in REUSED:
            path = root / rel
            if path.is_symlink() or not path.is_file():
                raise ValueError('REUSED_COMPONENT_MISSING:' + rel)
            files['cew/' + rel] = path.read_bytes()
    entries = {name: {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)} for name, data in sorted(files.items())}
    manifest = {
        'id': 'CEW-DEPOT-01',
        'authority': 'PRIMARY_SOURCE_PDF_UNCHANGED__ALL_VIEWERS_DERIVED_READ_ONLY',
        'archive_commit': ARCHIVE_COMMIT,
        'primary_git_blob_sha1': SOURCE_BLOB,
        'canonical_structural_write_authorized': False,
        'qualified_xyz_nodes': 0,
        'materialized_files': entries,
        'certified_source_viewer_registration': False,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True) + '\n').encode()
    files['MANIFEST.json'] = manifest_bytes
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.is_symlink():
        raise ValueError('OUTPUT_SYMLINK')
    tmp = output.with_name(output.name + '.partial')
    if tmp.exists():
        raise ValueError('PARTIAL_ARCHIVE_ALREADY_EXISTS')
    try:
        with ZipFile(tmp, 'w') as archive:
            for name in sorted(files):
                fixed_write(archive, name, files[name])
        with ZipFile(tmp) as archive:
            if archive.testzip() is not None:
                raise ValueError('ZIP_CRC_MISMATCH')
        tmp.replace(output)
    finally:
        if tmp.exists():
            tmp.unlink()
    return {'file': str(output), 'sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'source_sha256': SOURCE_SHA256, 'files': len(files), 'status': 'PASS'}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--primary', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(build(a.root, a.primary, a.output), sort_keys=True))


if __name__ == '__main__':
    main()