#!/usr/bin/env python3
"""CEW shared offline package intake. No network, extraction or execution.
Use list, check ID DEPOT, admit ID SOURCE DEPOT, or selftest.
A PASS certifies package bytes only; run the existing qualification next.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

PACKAGES = {
    'freecad-26.3-linux-x86_64': {
        'filename': 'FreeCAD_26.3-Linux-x86_64.AppImage',
        'sha256': 'e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2',
        'source': 'https://github.com/FreeCAD/FreeCAD/releases/',
        'next': 'CEW-FREECAD-01/F0: version and startup, then F1',
    },
    'blender-5.2.3-recovery': {
        'filename': 'TRAMA-BLENDER-DEPENDENCY-RECOVERY-01.zip',
        'sha256': 'e630126b853d188a376a5dbb44b593796b686a7c9f1fd17c5539811eb10928fe',
        'source': '/TRAMA/TRAMA-BLENDER-DEPENDENCY-RECOVERY-01.zip',
        'next': 'AGENTS.md section 3: verify internal manifest and startup',
    },
    'ifc-recovery-01': {
        'filename': 'CEW_BIM_RECOVERY_01.zip',
        'sha256': '5edbb1bd2cc3b98b823d2229f9af0e04860ce96175c364f3223627d5cc06158c',
        'source': '/Civil Existing Workflow/CEW_BIM_RECOVERY_01.zip',
        'next': 'AGENTS.md CEW-BIM-RECOVERY-01: isolated smoke test',
    },
}


def digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('not a regular package file')
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check(record, depot):
    path = depot / record['filename']
    if not path.exists() and not path.is_symlink():
        return 'MISSING'
    try:
        return 'PASS' if digest(path) == record['sha256'] else 'MISMATCH'
    except (OSError, ValueError):
        return 'INVALID'


def admit(record, source, depot):
    if digest(source) != record['sha256']:
        raise ValueError('source checksum mismatch')
    depot.mkdir(parents=True, exist_ok=True)
    state = check(record, depot)
    if state == 'PASS':
        return 'REUSED'
    if state != 'MISSING':
        raise ValueError('existing destination not verified; preserved')
    fd, name = tempfile.mkstemp(prefix='.cew-intake-', dir=depot)
    temporary = Path(name)
    try:
        with os.fdopen(fd, 'wb') as out, source.open('rb') as inp:
            shutil.copyfileobj(inp, out, length=1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
        if digest(temporary) != record['sha256']:
            raise ValueError('staged checksum mismatch')
        os.link(temporary, depot / record['filename'])
        return 'ADMITTED'
    finally:
        temporary.unlink(missing_ok=True)


def selftest():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        source = root / 'source'
        source.write_bytes(b'CEW synthetic package')
        record = {'filename': 'test.bin', 'sha256': digest(source)}
        depot = root / 'depot'
        target = depot / 'test.bin'
        def require(condition):
            if not condition:
                raise AssertionError('selftest failed')
        require(check(record, depot) == 'MISSING')
        require(admit(record, source, depot) == 'ADMITTED')
        require(check(record, depot) == 'PASS')
        require(admit(record, source, depot) == 'REUSED')
        target.write_bytes(b'corrupted')
        require(check(record, depot) == 'MISMATCH')
        try:
            admit(record, source, depot)
        except ValueError:
            require(target.read_bytes() == b'corrupted')
        else:
            raise AssertionError('overwritten destination')
        target.unlink()
        bad = root / 'bad'
        bad.write_bytes(b'bad')
        try:
            admit(record, bad, depot)
        except ValueError:
            require(not target.exists())
        else:
            raise AssertionError('accepted corrupted source')
        target.symlink_to(source)
        require(check(record, depot) == 'INVALID')
        require(not list(depot.glob('.cew-intake-*')))
    return {'status': 'PASS', 'checks': 9, 'scope': 'synthetic package intake only'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list')
    sub.add_parser('selftest')
    for command in ('check', 'admit'):
        p = sub.add_parser(command)
        p.add_argument('id', choices=PACKAGES)
        if command == 'admit':
            p.add_argument('source', type=Path)
        p.add_argument('depot', type=Path)
    args = parser.parse_args()
    if args.command == 'list':
        result = PACKAGES
    elif args.command == 'selftest':
        result = selftest()
    else:
        record = PACKAGES[args.id]
        try:
            action = admit(record, args.source, args.depot) if args.command == 'admit' else 'CHECK'
            result = {'id': args.id, 'action': action, 'status': check(record, args.depot), 'next': record['next']}
        except (OSError, ValueError) as exc:
            result = {'id': args.id, 'status': 'REJECTED', 'error': str(exc)}
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'PASS' else 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
