"""Copies the community config maps of the active targets from CakeConfighub-Maps, at one fixed commit.

    python3 tools/community_maps.py --check            the copy is exactly that commit's maps (CI runs this)
    python3 tools/community_maps.py --update <commit>  take another commit (40 characters), then review the diff

The build never downloads anything: it puts community-maps/maps/<mc>/{common,<loader>}/ into the jar of that target.
Git itself proves the content, because a commit's ID is the hash of everything in it.
"""
import argparse
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
COPY = ROOT / 'community-maps'
URL = 'https://github.com/HarrytheCake/CakeConfighub-Maps.git'
FILE = re.compile(r'maps/([0-9.]+)/(common|fabric|forge|neoforge)/[a-z0-9_.-]+\.json5')


def wanted(files, active):
    """The licence and the maps that go into an active target's jar."""
    result = {}
    for name, data in files.items():
        if name == 'LICENSE':
            result[name] = data
        elif (match := FILE.fullmatch(name)) and match[1] in active:
            if match[2] in ('common', *(loader.lower() for loader in active[match[1]])):
                result[name] = data
    return result


def fetch(commit):
    if not re.fullmatch('[0-9a-f]{40}', commit):
        raise SystemExit('Give the full commit ID (40 characters).')
    with tempfile.TemporaryDirectory() as folder:
        def git(*args):
            return subprocess.run(['git', '-C', folder, *args], check=True, stdout=subprocess.PIPE).stdout
        git('init', '-q')
        git('fetch', '-q', '--depth', '1', URL, commit)
        with tarfile.open(fileobj=io.BytesIO(git('-c', 'core.autocrlf=false', 'archive', commit, 'LICENSE', 'maps'))) as tar:
            return {member.name: tar.extractfile(member).read() for member in tar if member.isfile()}


def copied():
    """Line ends don't count: Git may change them in a checkout."""
    return {path.relative_to(COPY).as_posix(): path.read_bytes().replace(b'\r\n', b'\n')
            for path in COPY.rglob('*') if path.is_file() and path.name not in ('COMMIT', 'README.md')}


def differences(want, have):
    return ([f'missing: {name}' for name in sorted(want.keys() - have.keys())]
            + [f'not from there: {name}' for name in sorted(have.keys() - want.keys())]
            + [f'changed: {name}' for name in sorted(want.keys() & have.keys()) if want[name] != have[name]])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--update', metavar='COMMIT')
    args = parser.parse_args()
    commit = args.update or (COPY / 'COMMIT').read_text(encoding='ascii').strip()
    active = json.loads((ROOT / 'targets.json').read_text(encoding='utf-8'))['active']
    want = wanted(fetch(commit), active)
    if args.update:
        shutil.rmtree(COPY / 'maps', ignore_errors=True)
        for name, data in want.items():
            path = COPY / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        (COPY / 'COMMIT').write_bytes(commit.encode() + b'\n')
    if wrong := differences(want, copied()):
        raise SystemExit('\n'.join(['community-maps/ is not a copy of ' + commit, *wrong[:20], f'{len(wrong)} difference(s)']))
    print(f'{len(want) - 1} community maps from {commit}')


if __name__ == '__main__':
    main()
