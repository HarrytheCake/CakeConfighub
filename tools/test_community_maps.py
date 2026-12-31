import unittest

import community_maps as cm


class CommunityMapsTest(unittest.TestCase):
    ACTIVE = {'1.20.1': ['Fabric', 'Forge'], '26.2': ['Fabric']}

    def test_only_the_licence_and_maps_of_active_targets(self):
        files = dict.fromkeys(['LICENSE', 'maps/1.20.1/common/a.json5', 'maps/1.20.1/forge/b.json5', 'maps/1.20.1/neoforge/c.json5',
                               'maps/1.21.11/fabric/d.json5', 'maps/1.20.1/common/readme.txt', 'maps/1.20.1/common/../e.json5'], b'x')
        self.assertEqual({'LICENSE', 'maps/1.20.1/common/a.json5', 'maps/1.20.1/forge/b.json5'}, set(cm.wanted(files, self.ACTIVE)))

    def test_every_kind_of_difference_is_named(self):
        self.assertEqual(['missing: a', 'not from there: c', 'changed: b'], cm.differences({'a': b'1', 'b': b'1'}, {'b': b'2', 'c': b'1'}))
        self.assertEqual([], cm.differences({'a': b'1'}, {'a': b'1'}))

    def test_only_a_full_commit(self):
        for commit in ('main', '953d25fb', '--upload-pack=x'):
            with self.assertRaises(SystemExit):
                cm.fetch(commit)


if __name__ == '__main__':
    unittest.main()
