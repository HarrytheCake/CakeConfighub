import contextlib
from email import policy
from email.parser import BytesParser
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import curseforge_publish as cf


class PublisherTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.jar = self.root / 'cakeconfighub-fabric-1.20.4-1.0.jar'
        self.jar.write_bytes(b'jar bytes\x00\xff')
        env = patch.dict(os.environ, {'CURSEFORGE_TOKEN': 'test-only', 'CURSEFORGE_PROJECT_ID': '123'}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        network = patch.object(cf.http.client, 'HTTPSConnection')
        self.conn = network.start().return_value
        self.addCleanup(network.stop)
        self.plan = {t: cf.metadata(t, '1.0', 'Notes') for t in cf.TARGETS}
        names = ['Fabric', 'Forge', 'NeoForge', 'Client', '1.20.1', '1.20.4', '1.21.1', '1.21.11', '26.1.2']
        self.versions = [{'name': name, 'id': n} for n, name in enumerate(names, 1)]

    def response(self, value, status=200):
        response = self.conn.getresponse.return_value
        response.status = status
        response.read.return_value = json.dumps(value).encode()

    def test_loader_tags_and_optional_dependencies(self):
        self.assertNotIn('fabric-1.21.11', self.plan)
        self.assertNotIn('neoforge-1.21.11', self.plan)
        self.assertIn('forge-1.20.1', self.plan)
        self.assertIn('fabric-1.20.4', self.plan)
        for target, fields in self.plan.items():
            loader, mc = cf.TARGETS[target]
            self.assertEqual([mc, loader, 'Client'], fields['gameVersionNames'])
            self.assertNotIn('gameVersions', fields)
            if target.startswith('fabric-'):
                deps = fields['relations']['projects']
                self.assertEqual({'fabric-api', 'modmenu'}, {d['slug'] for d in deps})
                self.assertEqual({'optionalDependency'}, {d['type'] for d in deps})
            else:
                self.assertNotIn('relations', fields)

    def test_invalid_release_targets_are_rejected(self):
        for invalid in ({}, {'1.20.4': ['Fabric', 'Fabric']}, {'1.20.4': ['Fabric', 'Other']},
                        {'1.20.4': ['Fabric'], '26.2': []}, {'1.20.4': ['Fabric'], '../26': ['Fabric']}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                cf.targets(invalid)

    def test_staging_excludes_stale_jar_and_alias_is_not_an_upload(self):
        for target in [*self.plan, 'fabric-1.21.11']:
            (self.root / f'cakeconfighub-{target}-1.0.jar').write_bytes(self.jar.read_bytes())
        alias = self.root / 'cakeconfighub-1.0.jar'
        alias.write_bytes(self.jar.read_bytes())
        stage = self.root / 'release'
        output = self.root / 'matrix'
        os.environ['GITHUB_OUTPUT'] = str(output)
        with patch.object(cf, 'validate'), contextlib.redirect_stdout(io.StringIO()), \
                patch('sys.argv', ['publisher', '1.0', '--jars', str(self.root), '--stage', str(stage)]):
            cf.main()
        self.assertEqual({p.name for p in stage.iterdir()},
                         {f'cakeconfighub-{t}-1.0.jar' for t in self.plan} | {alias.name})
        self.assertEqual(list(self.plan), json.loads(output.read_text().removeprefix('targets=')))
        self.conn.request.assert_not_called()

    def test_token_check_does_not_require_unique_numeric_ids(self):
        self.response([{'name': '1.20.4', 'id': '123'}, {'name': '1.20.4', 'id': 456}])
        with patch('sys.argv', ['publisher', '--check-api']), contextlib.redirect_stdout(io.StringIO()):
            cf.main()
        self.conn.request.assert_called_once()
        self.assertEqual(('GET', '/api/game/versions'), self.conn.request.call_args.args)

    def test_token_check_rejects_empty_list(self):
        self.response([])
        with patch('sys.argv', ['publisher', '--check-api']), self.assertRaisesRegex(SystemExit, 'Invalid CurseForge version list'):
            cf.main()

    def test_reject_development_hooks_and_network_transport_before_upload(self):
        for marker in (b'UiSelfTest', b'cakeconfighub.selftest', b'/cloud/HttpCloud', b'/CloudGlue', b'java/net/http/HttpClient'):
            with self.subTest(marker=marker):
                with ZipFile(self.jar, 'w') as archive:
                    archive.writestr('LICENSE_cakeconfighub', 'Apache License')
                    archive.writestr('Example.class', marker)
                with self.assertRaisesRegex(ValueError, 'development code'):
                    cf.validate(self.jar, '1.0', 'Fabric', '1.20.4')
        self.conn.request.assert_not_called()

    def test_wrong_licence_rejected(self):
        with ZipFile(self.jar, 'w') as archive:
            archive.writestr('LICENSE_cakeconfighub', 'Apache License')
            archive.writestr('fabric.mod.json', json.dumps({
                'id': 'cakeconfighub', 'version': '1.0', 'depends': {'minecraft': '1.20.4'},
                'environment': 'client', 'license': 'MIT',
            }))
        with self.assertRaisesRegex(ValueError, 'licence'):
            cf.validate(self.jar, '1.0', 'Fabric', '1.20.4')

    def test_jar_without_the_community_maps_rejected(self):
        def jar(*maps):
            with ZipFile(self.jar, 'w') as archive:
                archive.writestr('LICENSE_cakeconfighub', 'Apache License')
                archive.writestr('fabric.mod.json', json.dumps({
                    'id': 'cakeconfighub', 'version': '1.0', 'depends': {'minecraft': '1.20.4'},
                    'environment': 'client', 'license': 'Apache-2.0',
                }))
                for name in maps:
                    archive.writestr(f'assets/cakeconfighub/communitymaps/{name}', '{}')
        maps = cf.community_maps('Fabric', '1.20.4')
        self.assertGreater(len(maps), 50)
        jar(*maps)
        cf.validate(self.jar, '1.0', 'Fabric', '1.20.4')
        for wrong in ((), sorted(maps)[1:], (*maps, 'other.json5')):
            jar(*wrong)
            with self.assertRaisesRegex(ValueError, 'community maps'):
                cf.validate(self.jar, '1.0', 'Fabric', '1.20.4')

    def test_exact_neoforge_minecraft_version(self):
        with ZipFile(self.jar, 'w') as archive:
            archive.writestr('LICENSE_cakeconfighub', 'Apache License')
            archive.writestr('META-INF/neoforge.mods.toml', '''
license = "Apache-2.0"
[[mods]]
modId = "cakeconfighub"
version = "1.0"
[[dependencies.cakeconfighub]]
modId = "neoforge"
side = "CLIENT"
[[dependencies.cakeconfighub]]
modId = "minecraft"
side = "CLIENT"
versionRange = "[26.2]"
''')
        cf.validate(self.jar, '1.0', 'NeoForge', '26.2')
        with self.assertRaisesRegex(ValueError, 'Minecraft'):
            cf.validate(self.jar, '1.0', 'NeoForge', '26.3')

    def test_mismatched_alias_rejected(self):
        (self.root / 'cakeconfighub-1.0.jar').write_bytes(b'different')
        with patch.object(cf, 'validate'), self.assertRaisesRegex(ValueError, 'short jar'):
            cf.check_jars(self.root, '1.0')

    def test_default_offline_and_api_check_get_only(self):
        self.response(self.versions)
        fake = ({t: self.jar for t in cf.TARGETS}, self.jar)
        with patch.object(cf, 'check_jars', return_value=fake), contextlib.redirect_stdout(io.StringIO()):
            with patch('sys.argv', ['publisher', '1.0']):
                cf.main()
            self.conn.request.assert_not_called()
        with patch('sys.argv', ['publisher', '--check-api']), contextlib.redirect_stdout(io.StringIO()):
            cf.main()
        self.conn.request.assert_called_once()
        call = self.conn.request.call_args
        self.assertEqual(('GET', '/api/game/versions'), call.args)
        self.assertEqual('test-only', call.kwargs['headers']['X-Api-Token'])
        self.assertIsNone(call.kwargs['body'])

    def test_missing_credentials_stop_before_network(self):
        for key in ('CURSEFORGE_PROJECT_ID', 'CURSEFORGE_TOKEN'):
            with self.subTest(key=key), patch.dict(os.environ, {key: ''}), patch('sys.argv', ['publisher', '--check-api']):
                with self.assertRaisesRegex(SystemExit, key):
                    cf.main()
        self.conn.request.assert_not_called()

    def test_auth_failure_reports_only_status(self):
        self.response({'error': 'test-only'}, status=401)
        with patch('sys.argv', ['publisher', '--check-api']):
            with self.assertRaisesRegex(SystemExit, '^::error::CurseForge returned HTTP 401$'):
                cf.main()
        self.conn.request.assert_called_once()
        self.assertEqual(('GET', '/api/game/versions'), self.conn.request.call_args.args)

    def test_held_alpha_sends_one_fabric_jar_and_requires_manual_release(self):
        fake = ({'fabric-1.20.4': self.jar}, self.root / 'alias.jar')
        self.response({'id': 456})
        with patch.object(cf, 'check_jars', return_value=fake), patch('sys.argv', ['publisher', '1.0', '--held-alpha']), \
                contextlib.redirect_stdout(io.StringIO()):
            cf.main()
        self.conn.request.assert_called_once()
        post = self.conn.request.call_args
        self.assertEqual(('POST', '/api/projects/123/upload-file'), post.args)
        header = 'Content-Type: ' + post.kwargs['headers']['Content-Type'] + '\r\n\r\n'
        message = BytesParser(policy=policy.default).parsebytes(header.encode() + post.kwargs['body'])
        meta, jar = message.iter_parts()
        fields = json.loads(meta.get_payload(decode=True))
        self.assertEqual('alpha', fields['releaseType'])
        self.assertIs(True, fields['isMarkedForManualRelease'])
        self.assertEqual(['1.20.4', 'Fabric', 'Client'], fields['gameVersionNames'])
        self.assertNotIn('gameVersions', fields)
        self.assertEqual(self.jar.name, jar.get_filename())
        self.assertEqual(self.jar.read_bytes(), jar.get_payload(decode=True))

    def test_upload_encodes_exact_bytes_and_records_id(self):
        self.response({'id': 456})
        summary = self.root / 'summary'
        os.environ['GITHUB_STEP_SUMMARY'] = str(summary)
        fields = self.plan['fabric-1.20.4']
        with contextlib.redirect_stdout(io.StringIO()):
            cf.upload('123', self.jar, fields)
        self.conn.request.assert_called_once()
        call = self.conn.request.call_args
        self.assertEqual(('POST', '/api/projects/123/upload-file'), call.args)
        header = 'Content-Type: ' + call.kwargs['headers']['Content-Type'] + '\r\n\r\n'
        message = BytesParser(policy=policy.default).parsebytes(header.encode() + call.kwargs['body'])
        parts = {p.get_param('name', header='content-disposition'): p for p in message.iter_parts()}
        self.assertEqual(fields, json.loads(parts['metadata'].get_payload(decode=True)))
        self.assertEqual(self.jar.name, parts['file'].get_filename())
        self.assertEqual(self.jar.read_bytes(), parts['file'].get_payload(decode=True))
        self.assertIn('file ID 456', summary.read_text(encoding='utf-8'))
        self.assertNotIn(b'test-only', call.kwargs['body'])

    def test_redirect_does_not_forward_token_or_retry(self):
        self.response({'message': 'test-only'}, status=307)
        with self.assertRaisesRegex(SystemExit, '^CurseForge returned HTTP 307$'):
            cf.request('/api/game/versions')
        self.conn.request.assert_called_once()

    def test_uncertain_post_never_retries(self):
        self.conn.getresponse.side_effect = TimeoutError('test-only')
        with self.assertRaisesRegex(SystemExit, r'^CurseForge request failed \(TimeoutError\)$'):
            cf.request('/api/projects/123/upload-file', b'body', 'boundary')
        self.conn.request.assert_called_once()
