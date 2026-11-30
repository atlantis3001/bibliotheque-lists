import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from lists import ID_PATTERN, all_ids, books_of, new_id, normalize, parse, scan

APP_KEYS = ('id', 'owned', 'read')
RELEASE = re.compile(r'[0-9]{4}(-[0-9]{2}-[0-9]{2})?')


def valid_release(value) -> bool:
    if not isinstance(value, str) or not RELEASE.fullmatch(value):
        return False
    try:
        return len(value) == 4 or date.fromisoformat(value) is not None
    except ValueError:
        return False


def is_texts(value) -> bool:
    return isinstance(value, dict) and all(isinstance(t, str) for t in value.values())


def book_label(index: int, book: dict) -> str:
    titles = book.get('titles') if isinstance(book.get('titles'), dict) else {}
    title = next((t for t in titles.values() if isinstance(t, str) and t.strip()), '?')
    return f'book {index + 1} ({title!r})'


def check_id(errors, where, record, prefix, used):
    value = record.get('list_id')
    if value is None:
        errors.append(f'{where}: no list_id (suggested: "list_id": "{new_id(prefix, used)}")')
    elif not isinstance(value, str) or not ID_PATTERN.fullmatch(value) or not value.startswith(prefix + '_'):
        errors.append(f'{where}: invalid list_id {value!r} ({prefix}_ followed by 8 characters 0-9 a-z)')


def check_app_keys(errors, where, record):
    for key in APP_KEYS:
        if key in record:
            errors.append(f'{where}: key "{key}" belongs to the app, remove it')


def check_book(errors, where, book, used):
    titles = book.get('titles')
    if not is_texts(titles) or not any(t.strip() for t in titles.values()):
        errors.append(f'{where}: titles must be texts by language, at least one not empty')
    check_id(errors, where, book, 'b', used)
    check_app_keys(errors, where, book)
    if 'synopsis' in book and not is_texts(book['synopsis']):
        errors.append(f'{where}: synopsis must be texts by language')
    if 'original_language' in book and not isinstance(book['original_language'], (str, type(None))):
        errors.append(f'{where}: original_language must be a language code or null')
    authors = book.get('authors', [])
    if not isinstance(authors, list) or not all(isinstance(a, str) for a in authors):
        errors.append(f'{where}: authors must be a list of names')
    if not isinstance(book.get('notes', ''), str):
        errors.append(f'{where}: notes must be a text')
    releases = book.get('releases', {})
    if not isinstance(releases, dict):
        errors.append(f'{where}: releases must be dates by language')
    else:
        for language, value in releases.items():
            if not valid_release(value):
                errors.append(f'{where}: release {language!r} {value!r} is not YYYY or YYYY-MM-DD')
    chrono = book.get('chrono')
    if chrono is not None and (isinstance(chrono, bool) or not isinstance(chrono, int)):
        errors.append(f'{where}: chrono {chrono!r} must be a whole number or null')


def check_series(file, series, used) -> list[str]:
    if not isinstance(series, dict):
        return [f'{file}: not a series object']
    errors = []
    name = series.get('name')
    if not isinstance(name, str) or not name.strip():
        errors.append(f'{file}: the series has no name')
    check_id(errors, f'{file}: series', series, 's', used)
    check_app_keys(errors, f'{file}: series', series)
    books = series.get('books')
    if not isinstance(books, list) or not books:
        errors.append(f'{file}: no book')
        return errors
    for index, book in enumerate(books):
        if isinstance(book, dict):
            check_book(errors, f'{file}: {book_label(index, book)}', book, used)
        else:
            errors.append(f'{file}: book {index + 1} is not an object')
    return errors


def owners(lists: dict[str, dict]) -> dict[str, tuple[str, str | None]]:
    found = {}
    for file, series in lists.items():
        series_id = series.get('list_id') if isinstance(series, dict) else None
        if isinstance(series_id, str):
            found[series_id] = (file, None)
        for book in books_of(series):
            if isinstance(book.get('list_id'), str):
                found[book['list_id']] = (file, series_id)
    return found


def check(lists: dict[str, dict], base: dict[str, dict] | None = None) -> list[str]:
    used = all_ids(lists) | all_ids(base or {})
    errors = []
    for file, series in lists.items():
        errors += check_series(file, series, used)

    seen_ids: dict[str, str] = {}
    seen_names: dict[str, str] = {}
    for file, series in lists.items():
        if not isinstance(series, dict):
            continue
        for record in [series, *books_of(series)]:
            value = record.get('list_id')
            if not isinstance(value, str):
                continue
            if value in seen_ids:
                errors.append(f'{file}: list_id {value!r} already used in {seen_ids[value]}')
            else:
                seen_ids[value] = file
        name = series.get('name')
        if isinstance(name, str) and name.strip():
            key = normalize(name)
            if key in seen_names:
                errors.append(f'{file}: series name {name.strip()!r} already used in {seen_names[key]}')
            else:
                seen_names[key] = file

    if base:
        current = owners(lists)
        for value, (file, series_id) in owners(base).items():
            if value not in current:
                errors.append(f'{file}: list_id {value!r} was removed; a published list_id must stay')
            elif current[value][1] != series_id:
                errors.append(f'{current[value][0]}: list_id {value!r} moved to another series')
    return errors


def load_base(ref: str, cwd: Path | None = None) -> dict[str, dict]:
    def git(*args):
        return subprocess.run(['git', *args], cwd=cwd, capture_output=True, check=True).stdout

    # -z: names are neither quoted nor split on spaces.
    names = [n for n in git('ls-tree', '-z', '--name-only', ref, 'lists/').decode('utf-8').split('\0') if n.endswith('.json')]
    return {Path(n).name: parse(git('show', f'{ref}:{n}').decode('utf-8')) for n in names}


def main() -> int:
    parser = argparse.ArgumentParser(description='Check the lists of lists/.')
    parser.add_argument('--base', help='git ref of the published lists: their list_id must stay')
    args = parser.parse_args()
    lists, errors = scan(Path('lists'))
    errors += check(lists, load_base(args.base) if args.base else None)
    for error in errors:
        print(error)
    print(f'{len(lists)} lists, {len(errors)} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
