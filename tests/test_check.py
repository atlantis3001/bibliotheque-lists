import re
import unittest

from tests.helpers import book, series

from check import check
from lists import ID_PATTERN


class CheckTest(unittest.TestCase):
    def assertError(self, lists, *parts, base=None):
        errors = check(lists, base)
        self.assertTrue(any(all(p in e for p in parts) for e in errors), errors)

    def test_valid_list(self):
        lists = {'saga.json': series(books=[book(releases={'en': '1970', 'fr': '1971-02-28'}, chrono=1, notes='n')])}
        self.assertEqual(check(lists), [])

    def test_empty_name(self):
        self.assertError({'saga.json': series(name=' ')}, 'saga.json', 'name')

    def test_no_book(self):
        self.assertError({'saga.json': series(books=[])}, 'saga.json', 'no book')

    def test_book_without_title(self):
        self.assertError({'saga.json': series(books=[book(titles={'en': ' '})])}, 'saga.json', 'title')

    def test_missing_ids_come_with_a_suggestion(self):
        data = series(books=[{'titles': {'en': 'A'}}])
        del data['list_id']
        errors = check({'saga.json': data})
        self.assertEqual(len(errors), 2, errors)
        for error in errors:
            self.assertIn('saga.json', error)
            suggested = re.search(r'[sb]_[0-9a-z]{8}', error).group(0)
            self.assertRegex(suggested, ID_PATTERN)

    def test_bad_id_format(self):
        self.assertError({'saga.json': series(list_id='s_ABC')}, 'saga.json', 's_ABC')

    def test_duplicate_id_across_files(self):
        lists = {'a.json': series('A', 's_aaaaaaa1'), 'b.json': series('B', 's_bbbbbbb1')}
        self.assertError(lists, 'b_aaaaaaa1', 'a.json', 'b.json')

    def test_same_name_in_two_files(self):
        lists = {'a.json': series('SAS', 's_aaaaaaa1', [book('b_aaaaaaa1')]), 'b.json': series(' sas ', 's_bbbbbbb1', [book('b_bbbbbbb1')])}
        self.assertError(lists, 'a.json', 'b.json', 'name')

    def test_app_keys_are_refused(self):
        for key in ('id', 'owned', 'read'):
            self.assertError({'saga.json': series(books=[book(**{key: True})])}, 'saga.json', key)

    def test_bad_release_and_chrono(self):
        self.assertError({'saga.json': series(books=[book(releases={'en': '1970-13'})])}, 'saga.json', '1970-13')
        self.assertError({'saga.json': series(books=[book(releases={'en': '1970-02-30'})])}, 'saga.json', '1970-02-30')
        self.assertError({'saga.json': series(books=[book(chrono=1.5)])}, 'saga.json', 'chrono')
        self.assertError({'saga.json': series(books=[book(chrono=True)])}, 'saga.json', 'chrono')

    def test_base_book_id_removed(self):
        base = {'saga.json': series(books=[book('b_aaaaaaa1'), book('b_aaaaaaa2')])}
        self.assertError({'saga.json': series(books=[book('b_aaaaaaa1')])}, 'b_aaaaaaa2', base=base)

    def test_base_book_id_moved_to_another_series(self):
        base = {'a.json': series('A', 's_aaaaaaa1', [book('b_aaaaaaa1'), book('b_aaaaaaa2')])}
        lists = {'a.json': series('A', 's_aaaaaaa1', [book('b_aaaaaaa1')]), 'b.json': series('B', 's_bbbbbbb1', [book('b_aaaaaaa2')])}
        self.assertError(lists, 'b_aaaaaaa2', base=base)

    def test_base_series_removed(self):
        base = {'a.json': series('A', 's_aaaaaaa1', [book('b_aaaaaaa1')])}
        self.assertError({}, 's_aaaaaaa1', base=base)

    def test_new_books_and_files_are_fine(self):
        base = {'a.json': series('A', 's_aaaaaaa1', [book('b_aaaaaaa1')])}
        lists = {
            'a.json': series('A renamed', 's_aaaaaaa1', [book('b_aaaaaaa1'), book('b_aaaaaaa2')]),
            'b.json': series('B', 's_bbbbbbb1', [book('b_bbbbbbb1')]),
        }
        self.assertEqual(check(lists, base), [])


if __name__ == '__main__':
    unittest.main()
