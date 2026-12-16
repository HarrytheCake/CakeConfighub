import unittest

import compatibility as readme


class CompatibilityTest(unittest.TestCase):
    def test_only_table_changes_and_second_run_is_identical(self):
        content = readme.table(readme.ROOT)
        self.assertIn('| 1.21.11 | 21 | Fabric | **Paused** |', content)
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
