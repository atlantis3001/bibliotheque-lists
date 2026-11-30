import unittest

from tests.helpers import book

from add_ids import add_ids
from lists import ID_PATTERN


class AddIdsTest(unittest.TestCase):
    def test_adds_missing_ids_only_in_order(self):
        data = {'name': 'Saga', 'books': [{'titles': {'en': 'A'}}, book('b_kept0001')]}
        used = {'b_kept0001'}
        result = add_ids(data, used)
        self.assertEqual(list(result), ['name', 'list_id', 'books'])
        self.assertRegex(result['list_id'], ID_PATTERN)
        self.assertTrue(result['list_id'].startswith('s_'))
        first = result['books'][0]
        self.assertEqual(list(first)[0], 'list_id')
        self.assertTrue(first['list_id'].startswith('b_'))
        self.assertEqual(result['books'][1]['list_id'], 'b_kept0001')
        ids = {result['list_id'], first['list_id'], 'b_kept0001'}
        self.assertEqual(len(ids), 3)
        self.assertTrue(ids <= used)

    def test_keeps_existing_series_id(self):
        data = {'name': 'Saga', 'list_id': 's_kept0001', 'books': [book('b_kept0001')]}
        self.assertEqual(add_ids(data, set()), data)


if __name__ == '__main__':
    unittest.main()
