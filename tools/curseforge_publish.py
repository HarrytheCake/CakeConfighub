"""Check built jars offline by default. --check-api only reads the CurseForge version list.

Run from the project root with Python 3.11+. --upload TARGET submits one new release
file; never retry an uncertain response without checking the CurseForge dashboard.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import zipfile

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib  # Python 3.10


def targets(active):
    result = {}
    for mc, loaders in active.items():
        if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){1,2}', mc) or not isinstance(loaders, list) or not loaders:
            raise ValueError(f'Invalid target: {mc}')
        for loader in loaders:
            key = f'{loader.lower()}-{mc}'
            if loader not in ('Fabric', 'Forge', 'NeoForge') or key in result:
                raise ValueError(f'Unknown or duplicate target: {key}')
            result[key] = loader, mc
    if 'fabric-1.20.4' not in result:
        raise ValueError('Missing Fabric 1.20.4 for the pack alias')
    return result


MANIFEST = json.loads((Path(__file__).resolve().parents[1] / 'targets.json').read_text(encoding='utf-8'))
TARGETS = targets(MANIFEST['active'])


def community_maps(loader, mc):
    folder = Path(__file__).resolve().parents[1] / 'community-maps/maps' / mc
    return {path.name for part in ('common', loader.lower()) for path in (folder / part).glob('*.json5')}


def validate(jar, version, loader, mc):
    with zipfile.ZipFile(jar) as z:
        if z.testzip() or not z.read('LICENSE_cakeconfighub').lstrip().startswith(b'Apache License'):
            raise ValueError(f'{jar.name}: damaged jar or missing Apache licence')
        # A dangling reference after excluding a development class also makes the jar unsafe to ship.
        for name in z.namelist():
            if name.endswith('.class'):
                code = z.read(name)
                if any(marker in code for marker in (b'SelfTest', b'cakeconfighub.selftest', b'/cloud/HttpCloud',
                                                     b'/CloudGlue', b'java/net/http/')):
                    raise ValueError(f'{jar.name}: development code in {name}')
        if loader == 'Fabric':
            data = json.loads(z.read('fabric.mod.json'))
            mod = (data['id'], data['version'], data['depends']['minecraft'], data['environment'])
            valid = mod == ('cakeconfighub', version, mc, 'client')
        else:
            name = 'mods.toml' if loader == 'Forge' or mc == '1.20.4' else 'neoforge.mods.toml'
            data = tomllib.loads(z.read('META-INF/' + name).decode())
            deps = {d['modId']: d for d in data['dependencies']['cakeconfighub']}
            info = data['mods'][0]
            valid = (info['modId'] == 'cakeconfighub' and info['version'] == version
                     and deps[loader.lower()]['side'] == 'CLIENT'
                     and deps['minecraft']['side'] == 'CLIENT'
                     and (deps['minecraft']['versionRange'] == f'[{mc}]'
                          or deps['minecraft']['versionRange'].startswith(f'[{mc},')))
        if not valid or data['license'] != 'Apache-2.0':
            raise ValueError(f'{jar.name}: wrong mod, version, loader, Minecraft target or licence')
        inside = {name.rpartition('/')[2] for name in z.namelist()
                  if name.startswith('assets/cakeconfighub/communitymaps/') and name.endswith('.json5')}
        if inside != community_maps(loader, mc):
            raise ValueError(f'{jar.name}: not the community maps of {loader} {mc}')


def check_jars(folder, version):
    jars = {t: folder / f'cakeconfighub-{t}-{version}.jar' for t in TARGETS}
    for target, jar in jars.items():
        validate(jar, version, *TARGETS[target])
    alias = folder / f'cakeconfighub-{version}.jar'
    if alias.read_bytes() != jars['fabric-1.20.4'].read_bytes():
        raise ValueError('The short jar must match Fabric 1.20.4')
    return jars, alias


def metadata(target, version, notes):
    loader, mc = TARGETS[target]
    fields = {
        'displayName': f'CakeConfighub {version} - {loader} {mc}',
        'changelog': notes, 'changelogType': 'markdown', 'releaseType': 'release',
        'gameVersionNames': [mc, loader, 'Client'],
    }
    if loader == 'Fabric':
        fields['relations'] = {'projects': [
            {'slug': slug, 'type': 'optionalDependency'} for slug in ('fabric-api', 'modmenu')
        ]}
    return fields


def request(path, body=None, boundary=None):
    token = os.environ.get('CURSEFORGE_TOKEN', '').strip()
    if not token:
        raise ValueError('Missing CURSEFORGE_TOKEN')
    headers = {'X-Api-Token': token, 'Accept': 'application/json'}
    if body is not None:
        headers['Content-Type'] = 'multipart/form-data; boundary=' + boundary
    # Never follow redirects with the author token, echo response bodies or retry POSTs.
    conn = http.client.HTTPSConnection('minecraft.curseforge.com', timeout=90)
    try:
        conn.request('GET' if body is None else 'POST', path, body=body, headers=headers)
        response = conn.getresponse()
        if not 200 <= response.status < 300:
            raise SystemExit(f'CurseForge returned HTTP {response.status}')
        return json.load(response)
    except (OSError, http.client.HTTPException, ValueError) as e:
        raise SystemExit(f'CurseForge request failed ({type(e).__name__})') from None
    finally:
        conn.close()


def upload(project, jar, fields):
    boundary = secrets.token_hex(24)
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\n'
            'Content-Type: application/json\r\n\r\n'
            f'{json.dumps(fields)}\r\n--{boundary}\r\n'
            f'Content-Disposition: form-data; name="file"; filename="{jar.name}"\r\n'
            'Content-Type: application/java-archive\r\n\r\n').encode()
    body += jar.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    print(f'Submitting {jar.name}. If interrupted, check Files before retrying.', flush=True)
    result = request(f'/api/projects/{project}/upload-file', body, boundary)
    if not isinstance(result, dict) or type(result.get('id')) is not int or result['id'] <= 0:
        raise SystemExit('No valid file ID returned. Check Files before retrying.')
    receipt = f"{jar.name}: CurseForge file ID {result['id']} (submitted, subject to approval)"
    print(receipt)
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as summary:
            print(receipt, file=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version', nargs='?')
    parser.add_argument('--jars', type=Path, default=Path('build/libs'))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--stage', type=Path)
    mode.add_argument('--check-api', action='store_true')
    mode.add_argument('--upload', choices=TARGETS)
    mode.add_argument('--held-alpha', action='store_true',
                      help='Submit only Fabric 1.20.4 as an alpha held for manual release')
    args = parser.parse_args()
    if args.check_api or args.upload or args.held_alpha:
        project = os.environ.get('CURSEFORGE_PROJECT_ID', '').strip()
        if not re.fullmatch('[1-9][0-9]*', project):
            raise SystemExit('::error::Missing or invalid CURSEFORGE_PROJECT_ID')
        if not os.environ.get('CURSEFORGE_TOKEN', '').strip():
            raise SystemExit('::error::Missing CURSEFORGE_TOKEN')
    if args.check_api:
        try:
            versions = request('/api/game/versions')
            if not isinstance(versions, list) or not any(
                    isinstance(row, dict) and isinstance(row.get('name'), str) for row in versions):
                raise ValueError('Invalid CurseForge version list')
        except (SystemExit, ValueError) as error:
            raise SystemExit(f'::error::{error}') from None
        print('CurseForge accepted the version lookup. Project write access not tested.')
        return
    if not re.fullmatch(r'[0-9][0-9A-Za-z.+_-]*', args.version or ''):
        parser.error('Invalid mod version')
    notes_path = Path('changelog') / f'{args.version}.md'
    notes = notes_path.read_text(encoding='utf-8').strip() if notes_path.exists() else ''
    if args.upload and not notes:
        parser.error(f'Missing release notes: {notes_path}')
    jars, alias = check_jars(args.jars, args.version)
    plan = {t: metadata(t, args.version, notes or 'Dry run only') for t in TARGETS}
    for target, jar in jars.items():
        print(hashlib.sha256(jar.read_bytes()).hexdigest(), plan[target]['displayName'])
    if args.stage:
        args.stage.mkdir(parents=True)
        for jar in [*jars.values(), alias]:
            shutil.copyfile(jar, args.stage / jar.name)
        if 'GITHUB_OUTPUT' in os.environ:
            with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as out:
                print('targets=' + json.dumps(list(TARGETS)), file=out)
    if args.held_alpha:
        target = 'fabric-1.20.4'
        fields = plan[target]
        fields.update(releaseType='alpha', isMarkedForManualRelease=True,
                      displayName=fields['displayName'] + ' (CI upload test)',
                      changelog='CI upload test only. Not for distribution.')
        upload(project, jars[target], fields)
    elif args.upload:
        upload(project, jars[args.upload], plan[args.upload])
    else:
        print(f'{len(plan)} targets checked offline; no uploads.')


if __name__ == '__main__':
    main()
