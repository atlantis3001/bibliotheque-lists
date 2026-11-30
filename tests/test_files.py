import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import book, series

from check import check, load_base
from lists import dump, scan


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / 'lists').mkdir()

    def write(self, name, text):
        (self.dir / 'lists' / name).write_text(text, encoding='utf-8')

    def test_valid_files_and_gitkeep(self):
        self.write('the-witcher.json', dump(series()))
        self.write('.gitkeep', '')
        lists, errors = scan(self.dir / 'lists')
        self.assertEqual(list(lists), ['the-witcher.json'])
        self.assertEqual(errors, [])

    def test_bad_names_hidden_files_other_files_folders_and_links_are_refused(self):
        for name in ('.hidden.json', 'The Witcher.json', 'astérix.json', 'page.html', 'x.JSON'):
            self.write(name, dump(series()))
        (self.dir / 'lists' / 'folder').mkdir()
        os.symlink(self.dir / 'lists' / 'page.html', self.dir / 'lists' / 'link.json')
        lists, errors = scan(self.dir / 'lists')
        self.assertEqual(lists, {})
        for name in ('.hidden.json', 'The Witcher.json', 'astérix.json', 'page.html', 'x.JSON', 'folder', 'link.json'):
            self.assertTrue(any(name in e for e in errors), (name, errors))

    def test_nan_duplicate_keys_and_bad_utf8_are_refused(self):
        self.write('a.json', '{"name": "A", "extra": NaN}')
        self.write('b.json', '{"name": "B", "name": "C"}')
        (self.dir / 'lists' / 'c.json').write_bytes(b'{"name": "\xff"}')
        lists, errors = scan(self.dir / 'lists')
        self.assertEqual(lists, {})
        self.assertEqual(len(errors), 3, errors)


class BaseTest(unittest.TestCase):
    def test_base_reads_every_published_file(self):
        repo = Path(tempfile.mkdtemp())
        git = lambda *args: subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True)
        git('init', '-q')
        (repo / 'lists').mkdir()
        (repo / 'lists' / 'asterix.json').write_text(dump(series(books=[book('b_aaaaaaa1'), book('b_aaaaaaa2')])), encoding='utf-8')
        git('add', '.')
        git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'base')
        base = load_base('HEAD', cwd=repo)
        self.assertEqual(list(base), ['asterix.json'])
        self.assertTrue(check({'asterix.json': series(books=[book('b_aaaaaaa1')])}, base))


class StricterRulesTest(unittest.TestCase):
    def assertRefused(self, **fields):
        self.assertTrue(check({'saga.json': series(books=[book(**fields)])}), fields)

    def test_schema_rules_are_checked_too(self):
        self.assertRefused(authors='Tolkien')
        self.assertRefused(authors=[1])
        self.assertRefused(titles={'en': 'T', 'fr': 42})
        self.assertRefused(synopsis='not an object')
        self.assertRefused(synopsis={'en': 1})
        self.assertRefused(original_language=3)
        self.assertRefused(notes=['n'])
        self.assertRefused(releases={'en': '１９７０'})
        self.assertRefused(releases={'en': '2020-W01-1'})

    def test_id_with_a_trailing_newline(self):
        self.assertTrue(check({'saga.json': series(list_id='s_aaaaaaa1\n')}))

    def test_books_not_a_list_and_names_differing_by_inner_spaces(self):
        self.assertTrue(check({'saga.json': {'name': 'S', 'list_id': 's_aaaaaaa1', 'books': 5}}))
        lists = {'a.json': series('Le  Seigneur', 's_aaaaaaa1', [book('b_aaaaaaa1')]), 'b.json': series('le seigneur', 's_bbbbbbb1', [book('b_bbbbbbb1')])}
        self.assertTrue(check(lists))


if __name__ == '__main__':
    unittest.main()
