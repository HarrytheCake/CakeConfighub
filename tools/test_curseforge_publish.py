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
        self.assertEqual(9, len(self.plan))
        cf.resolve_versions(self.plan, self.versions)
        self.assertEqual([6, 1, 4], self.plan['fabric-1.20.4']['gameVersions'])
        self.assertEqual([5, 2, 4], self.plan['forge-1.20.1']['gameVersions'])
        self.assertEqual([9, 3, 4], self.plan['neoforge-26.1.2']['gameVersions'])
        for target, fields in self.plan.items():
            if target.startswith('fabric-'):
                deps = fields['relations']['projects']
                self.assertEqual({'fabric-api', 'modmenu'}, {d['slug'] for d in deps})
                self.assertEqual({'optionalDependency'}, {d['type'] for d in deps})
            else:
                self.assertNotIn('relations', fields)

    def test_unknown_or_ambiguous_version_fails_closed(self):
        forge = self.versions[1]
        for versions in [self.versions[:1] + self.versions[2:], self.versions + [forge]]:
            with self.assertRaisesRegex(ValueError, 'Forge'):
                cf.resolve_versions({'target': cf.metadata('forge-1.20.1', '1.0', 'Notes')}, versions)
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
        response = self.conn.getresponse.return_value
        response.status = 200
        response.read.side_effect = [json.dumps(self.versions).encode(), b'{"id":456}']
        with patch.object(cf, 'check_jars', return_value=fake), patch('sys.argv', ['publisher', '1.0', '--held-alpha']), \
                contextlib.redirect_stdout(io.StringIO()):
            cf.main()
        lookup, post = self.conn.request.call_args_list
        self.assertEqual(('GET', '/api/game/versions'), lookup.args)
        self.assertEqual(('POST', '/api/projects/123/upload-file'), post.args)
        header = 'Content-Type: ' + post.kwargs['headers']['Content-Type'] + '\r\n\r\n'
        message = BytesParser(policy=policy.default).parsebytes(header.encode() + post.kwargs['body'])
        meta, jar = message.iter_parts()
        fields = json.loads(meta.get_payload(decode=True))
        self.assertEqual('alpha', fields['releaseType'])
        self.assertIs(True, fields['isMarkedForManualRelease'])
        self.assertEqual([6, 1, 4], fields['gameVersions'])
        self.assertEqual(self.jar.name, jar.get_filename())
        self.assertEqual(self.jar.read_bytes(), jar.get_payload(decode=True))

    def test_upload_encodes_exact_bytes_and_records_id(self):
        self.response({'id': 456})
        cf.resolve_versions(self.plan, self.versions)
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
