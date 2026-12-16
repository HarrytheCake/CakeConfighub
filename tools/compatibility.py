"""Preview the README compatibility table; --check in CI, --write after review."""
import argparse
import difflib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
START = '<!-- AUTO:compatibility:start -->'
END = '<!-- AUTO:compatibility:end -->'


def table(root):
    data = json.loads((root / 'targets.json').read_text(encoding='utf-8'))
    active = data['active']
    release = data['github']
    files = release['files']
    if not active or not files:
        raise ValueError('Missing build targets or release snapshot')
    version = release['version']
    url = f'https://github.com/HarrytheCake/CakeConfighub/releases/tag/v{version}'
    rows = [f'| Minecraft | Java | [GitHub {version}]({url}) | Development targets |',
            '| --- | ---: | --- | --- |']
    for mc in sorted(active.keys() | files.keys(), key=lambda s: tuple(map(int, s.split('.'))), reverse=True):
        props = (root / mc / 'version.properties').read_text(encoding='utf-8').splitlines()
        java, = [line.split('=')[1] for line in props if line.startswith('java_version=')]
        if not java.isdecimal() or f'minecraft_version={mc}' not in props:
            raise ValueError(f'Check {mc}/version.properties')
        for loader in active.get(mc, []):
            if not (root / mc / loader.lower() / 'build.gradle').is_file():
                raise ValueError(f'Missing {mc} {loader} build')
        public = ', '.join(files[mc]) if mc in files else 'Not released'
        dev = ', '.join(active[mc]) if mc in active else '**Paused**'
        rows.append(f'| {mc} | {java} | {public} | {dev} |')
    return '\n'.join(rows)


def replace(text, content):
    markers = []
    fence = None
    for line in text.splitlines():
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
        elif match := re.match(r'`{3,}|~{3,}', line.strip()):
            fence = match.group()
        elif '<!-- AUTO:' in line:
            markers.append(line)
    if (fence or markers != [START, END] or text.count(START) != 1 or text.count(END) != 1
            or not content.strip() or '<!-- AUTO:' in content):
        raise ValueError('Expected one compatibility marker pair outside code and a nonempty table')
    before, _, rest = text.partition(START)
    newline = '\r\n' if rest.startswith('\r\n') else '\n'
    return (before + START + newline * 2 + newline.join(content.splitlines())
            + newline * 2 + END + rest.partition(END)[2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    path = ROOT / 'README.md'
    before = path.read_bytes().decode('utf-8')
    after = replace(before, table(ROOT))
    if before == after:
        return
    if args.check:
        sys.exit('README compatibility table is stale. Preview with python tools/compatibility.py')
    if args.write:
        if path.is_symlink() or path.read_bytes() != before.encode('utf-8'):
            sys.exit('README moved or changed during update')
        path.write_bytes(after.encode('utf-8'))
    else:
        print(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), 'README.md', 'preview')))


if __name__ == '__main__':
    main()
