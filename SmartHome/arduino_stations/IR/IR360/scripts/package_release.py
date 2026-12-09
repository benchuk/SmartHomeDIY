#!/usr/bin/env python3
"""Package the IR360 source and media without local dependencies or credentials."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {'.git', '.venv', 'venv', 'node_modules', '.pio', '.playwright-cli',
                 '__pycache__', 'release'}
EXCLUDED_SUFFIXES = {'.zip', '.bin', '.elf', '.pyc', '.lck', '.FCStd1', '.FCBak', '.kicad_prl'}


def included(path):
    relative = path.relative_to(ROOT)
    return (not path.is_symlink() and path.is_file()
            and not EXCLUDED_DIRS.intersection(relative.parts)
            and path.suffix not in EXCLUDED_SUFFIXES
            and path.name not in {'.DS_Store', 'launcher.log'}
            and relative.parts[:3] != ('enclosure', 'animation', 'frames'))


def main():
    files = sorted(p for p in ROOT.rglob('*') if included(p))
    manifest = {
        'project': 'IR360',
        'disclosure': 'Entire idea and project-specific design 100% AI-generated; not tested on real hardware.',
        'files': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in files},
    }
    output = ROOT / 'release'
    output.mkdir(exist_ok=True)
    manifest_data = (json.dumps(manifest, indent=2) + '\n').encode()
    (output / 'PUBLIC-RELEASE-MANIFEST.json').write_bytes(manifest_data)
    archive = output / 'IR360-Open-Source-Project.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for p in files:
            item = zipfile.ZipInfo('IR360/' + p.relative_to(ROOT).as_posix(), (2026, 12, 9, 0, 0, 0))
            item.compress_type = zipfile.ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            bundle.writestr(item, p.read_bytes())
        item = zipfile.ZipInfo('IR360/PUBLIC-RELEASE-MANIFEST.json', (2026, 12, 9, 0, 0, 0))
        item.compress_type = zipfile.ZIP_DEFLATED
        bundle.writestr(item, manifest_data)
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        for name, digest in manifest['files'].items():
            assert hashlib.sha256(bundle.read('IR360/' + name)).hexdigest() == digest, name
    print(f'Packaged and verified {len(files)} files: {archive.name}')


if __name__ == '__main__':
    main()
