import unittest

from tests.helpers import book, series

from build_index import build_index


class BuildIndexTest(unittest.TestCase):
    def test_entries_sorted_by_name_with_main_authors(self):
        books = [
            book('b_aaaaaaa1', authors=['Z', 'Y']),
            book('b_aaaaaaa2', authors=['Y']),
            book('b_aaaaaaa3', authors=['X', 'W']),
            book('b_aaaaaaa4', authors=['W']),
        ]
        lists = {'zeta.json': series('zeta', 's_aaaaaaa1', books), 'alpha.json': series('Alpha', 's_bbbbbbb1', [book('b_bbbbbbb1')])}
        self.assertEqual(
            build_index(lists),
            {
                'version': 1,
                'lists': [
                    {'list_id': 's_bbbbbbb1', 'name': 'Alpha', 'path': 'lists/alpha.json', 'authors': [], 'books': 1},
                    {'list_id': 's_aaaaaaa1', 'name': 'zeta', 'path': 'lists/zeta.json', 'authors': ['Y', 'W', 'Z'], 'books': 4},
                ],
            },
        )


if __name__ == '__main__':
    unittest.main()
