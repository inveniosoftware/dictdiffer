# SPDX-FileCopyrightText: 2015 CERN.
# SPDX-FileCopyrightText: 2026 Zhuyuyangyy.
# SPDX-License-Identifier: MIT

import unittest

from dictdiffer import patch
from dictdiffer.merge import Merger, UnresolvedConflictsException


class MergerTest(unittest.TestCase):
    def test_run(self):
        lca = {'changeme': 'Jo'}
        first = {'changeme': 'Joe'}
        second = {'changeme': 'John'}

        m = Merger(lca, first, second, {})

        self.assertRaises(UnresolvedConflictsException, m.run)

    def test_continue_run(self):
        def take_first(conflict, _, __, ___):
            conflict.take = [('f', x) for x
                             in range(len(conflict.first_patch.patches))]
            return True

        lca = {'changeme': 'Jo'}
        first = {'changeme': 'Joe'}
        second = {'changeme': 'John'}

        m = Merger(lca, first, second, {})

        try:
            m.run()
        except UnresolvedConflictsException:
            pass

        m.continue_run(['f'])

        self.assertEqual(m.unified_patches,
                         [('change', 'changeme', ('Jo', 'Joe'))])

    def test_continue_run_multiple_conflicts_per_patch(self):
        lca = {'foo': [{'x': 1}, {'y': 2}]}
        first = {'foo': [{'x': 1}, {'y': 2}, {'z': 4}]}
        second = {'bar': 'baz'}

        expected = {
            'f': {'foo': [{'x': 1}, {'y': 2}, {'z': 4}],
                  'bar': 'baz'},
            's': {'bar': 'baz'}}

        for resolution, expected_value in expected.items():
            m = Merger(lca, first, second, {})
            try:
                m.run()
            except UnresolvedConflictsException as e:
                m.continue_run([resolution for _ in e.content])

            self.assertEqual(patch(m.unified_patches, lca),
                             expected_value)

    def test_run_with_ignore(self):
        lca = {'changeme': 'Jo', 'ignore': 'Something'}
        first = {'changeme': 'Joe', 'ignore': 'Nothing'}
        second = {'changeme': 'Jo', 'ignore': ''}

        m = Merger(lca, first, second, {}, ignore={'ignore'})

        try:
            m.run()
        except UnresolvedConflictsException:
            self.fail('UnresolvedConflictsException should not be raised')

    def test_run_propagates_action_key_error(self):
        calls = []
        error = KeyError('required-policy')

        def specific(conflict, *args):
            calls.append('specific')
            raise error

        def fallback(conflict, *args):
            calls.append('fallback')
            conflict.take = 'f'
            return True

        m = Merger(
            {'a': {'b': 0}}, {'a': {'b': 1}}, {'a': {'b': 2}},
            {('a', 'b'): specific, ('a',): fallback},
        )

        with self.assertRaises(KeyError) as context:
            m.run()

        self.assertIs(error, context.exception)
        self.assertEqual(calls, ['specific'])


if __name__ == '__main__':
    unittest.main()
