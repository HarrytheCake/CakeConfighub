import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import compatibility as readme


class CompatibilityTest(unittest.TestCase):
    def test_previous_release_can_contain_a_paused_target(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'targets.json').write_text(json.dumps({
                'active': {'1.20.4': ['Fabric']},
                'github': {'version': '0.2.0', 'files': {'1.21.11': ['Fabric']}},
            }))
            for mc, java in [('1.20.4', 17), ('1.21.11', 21)]:
                (root / mc).mkdir()
                (root / mc / 'version.properties').write_text(f'minecraft_version={mc}\njava_version={java}\n')
            (root / '1.20.4/fabric').mkdir()
            (root / '1.20.4/fabric/build.gradle').touch()
            content = readme.table(root)
            self.assertIn('| 1.21.11 | 21 | Fabric | **Paused** |', content)
            self.assertIn('| 1.20.4 | 17 | Not released | Fabric |', content)

    def test_only_table_changes_and_second_run_is_identical(self):
        content = readme.table(readme.ROOT)
        self.assertIn('| 26.4 | 25 | Fabric, NeoForge | Fabric, NeoForge |', content)
        self.assertNotIn('| 1.21.11 |', content)
        for newline in ['\n', '\r\n']:
            before = newline.join(['intro', readme.START, 'old', readme.END, 'credits'])
            after = readme.replace(before, content)
            self.assertEqual(before.replace('old', newline + newline.join(content.splitlines()) + newline), after)
            self.assertEqual(after, readme.replace(after, content))

    def test_invalid_markers_or_empty_input_never_replace_prose(self):
        start, end = readme.START, readme.END
        pair = start + '\n' + end
        for text in ['', start, end, end + '\n' + start, pair + '\n' + pair,
                     start + '\n' + pair + '\n' + end, ' ' + pair, pair + ' extra',
                     '```md\n' + pair + '\n```', '~~~\n' + pair + '\n~~~']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                readme.replace(text, 'table')
        for content in [' ', pair]:
            with self.assertRaises(ValueError):
                readme.replace(pair, content)
