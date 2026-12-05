"""CEW-XYZ-01: read-only audit of a frozen original PDF source, no identity/Z inference."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

EXPECTED_TAV5_SHA256 = '2143dbcfb101c7a83d0c5c7a59a11ceabdaf7d8b2568a7aeeae61fa60e66f580'
ARCHIVE_COMMIT = '78c20a52db4f391ce0d13b9705b9f04737e218c9'
SOURCE_PATH = 'archive/documentazione_originaria/tavola 5.pdf'


def audit_pdf(pdf_path: str | Path, expected_sha256: str = EXPECTED_TAV5_SHA256) -> dict:
    import fitz
    path = Path(pdf_path)
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected_sha256:
        raise ValueError('SOURCE_SHA256_MISMATCH')
    with fitz.open(str(path)) as doc:
        if doc.page_count < 1:
            raise ValueError('EMPTY_SOURCE_PDF')
        pages = [dict(page_index=i, width_pt=round(p.rect.width, 3), height_pt=round(p.rect.height, 3), native_text_characters=len(p.get_text('text')), page_role='HUMAN_VISUAL_CLASSIFICATION_REQUIRED', vertical_datum_state='NOT_VALIDATED') for i, p in enumerate(doc)]
    return {
        'schema': 'CEW_XYZ01_PRIMARY_PDF_AUDIT_v1',
        'archive_commit': ARCHIVE_COMMIT,
        'source_path': SOURCE_PATH,
        'source_content_sha256': actual,
        'source_bytes': path.stat().st_size,
        'pages': pages,
        'page_count': len(pages),
        'native_text_present': any(p['native_text_characters'] for p in pages),
        'z_datum_documented': False,
        'cross_view_pillar_identity_verified': False,
        'qualified_xyz_nodes': 0,
        'primary_anchor_count': 0,
        'metric_calibration_authorized': False,
        'canonical_geometry_authorized': False,
        'canonical_write_authorized': False,
        'review_scope': 'PDF_BYTES_PAGES_AND_NATIVE_TEXT_ONLY;_VISUAL_ROLE_IN_SEPARATE_HUMAN_REVIEW',
    }


def classify_visual_review(audit: dict, role: str, review_source: str) -> dict:
    """Record visible drawing role without generating heights from a raster."""
    if audit['source_content_sha256'] != EXPECTED_TAV5_SHA256:
        raise ValueError('SOURCE_SHA256_MISMATCH')
    if role not in ('STRUCTURAL_PLAN', 'SECTION', 'ELEVATION', 'DETAIL', 'UNRESOLVED'):
        raise ValueError('UNKNOWN_DRAWING_ROLE')
    result = json.loads(json.dumps(audit))
    result['pages'][0]['page_role'] = role
    result['pages'][0]['role_review_evidence'] = review_source
    result['pages'][0]['vertical_datum_state'] = 'NOT_VALIDATED'
    result['z_datum_documented'] = False
    return result


def build_inventory_increment(archived_sources: list[dict], reviewed_audit: dict) -> dict:
    matches = [r for r in archived_sources if r['path'] == reviewed_audit['source_path']]
    if len(matches) != 1:
        raise ValueError('SOURCE_NOT_IN_FROZEN_INVENTORY')
    if reviewed_audit['source_content_sha256'] != EXPECTED_TAV5_SHA256 or reviewed_audit['archive_commit'] != ARCHIVE_COMMIT:
        raise ValueError('UNQUALIFIED_SOURCE')
    return {
        'schema': 'CEW_XYZ01_DOCUMENTARY_VERTICAL_SOURCE_GATE_v1',
        'primary_pdf_count': len(archived_sources),
        'pdfs_content_inspected': 1,
        'pdfs_pending_content_inspection': len(archived_sources)-1,
        'reviewed_source': reviewed_audit,
        'source_roles_other_pdfs': 'UNREVIEWED',
        'vertical_datum_documented': False,
        'same_column_cross_view_identity_qualified': False,
        'all_plan_dimensions_still_local_not_global': True,
        'qualified_xyz_nodes': 0,
        'primary_anchor_count': 0,
        'metric_calibration_authorized': False,
        'canonical_write_authorized': False,
        'remaining_sources_do_not_equal_absent_evidence': True,
        'next_required_action': 'RECONSTRUCT_AND_READ_REMAINING_FROZEN_PRIMARY_PDF_PAGES_FOR_Z_AND_COLUMN_LEVEL_LINKAGES',
    }