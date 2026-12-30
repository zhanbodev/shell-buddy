"""Check one native CI package or the complete set downloaded for a release."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TARGETS = ('linux-x86_64', 'macos-aarch64', 'macos-x86_64', 'windows-x86_64')


def verify(directory, targets, version):
    lines = []
    expected = set()
    for target in targets:
        platform, arch = target.split('-')
        suffix = '.zip' if platform == 'windows' else '.tar.gz'
        name = 'shell-buddy-' + target + suffix
        expected.add(name)
        path = directory / name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        line = f'{digest}  {name}\n'
        if (directory / (name + '.sha256')).read_text() != line:
            raise SystemExit(f'Checksum mismatch for {name}')
        member = 'shell-buddy/release.json'
        if suffix == '.zip':
            with zipfile.ZipFile(path) as archive:
                manifest = json.loads(archive.read(member))
        else:
            with tarfile.open(path, 'r:gz') as archive:
                manifest = json.load(archive.extractfile(member))
        if (manifest['version'], manifest['platform'], manifest['architecture']) != (version, platform, arch):
            raise SystemExit(f'Incorrect version or target in {name}')
        lines.append(line)
        print(f'Verified {name} ({version})')

    actual = {p.name for p in directory.iterdir() if p.name.endswith(('.tar.gz', '.zip'))}
    if actual != expected:
        raise SystemExit(f'Unexpected archive set: {actual}')
    return ''.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', nargs='?', choices=TARGETS)
    target = parser.parse_args().target
    dist = ROOT / 'dist'
    sums = verify(dist, [target] if target else TARGETS, (ROOT / 'src/version.txt').read_text().strip())
    if not target:
        (dist / 'SHA256SUMS').write_text(sums)
