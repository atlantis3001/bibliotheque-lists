import json
import re
import secrets
import unicodedata
from pathlib import Path

ID_PATTERN = re.compile(r'[sb]_[0-9a-z]{8}')
FILE_PATTERN = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*\.json')
ALPHABET = '0123456789abcdefghijklmnopqrstuvwxyz'


def refuse_constant(value):
    raise ValueError(f'{value} is not valid JSON')


def refuse_duplicates(pairs):
    keys = [key for key, _ in pairs]
    duplicates = sorted({key for key in keys if keys.count(key) > 1})
    if duplicates:
        raise ValueError(f'duplicate key {duplicates[0]!r}')
    return dict(pairs)


# Stricter than json.loads: the app's JSON.parse refuses NaN / Infinity.
def parse(text: str):
    return json.loads(text, parse_constant=refuse_constant, object_pairs_hook=refuse_duplicates)


# Only regular <slug>.json files are lists; anything else in lists/ is reported, never published.
def scan(directory: Path) -> tuple[dict[str, dict], list[str]]:
    lists, errors = {}, []
    for path in sorted(directory.iterdir()) if directory.is_dir() else []:
        if path.name == '.gitkeep':
            continue
        if path.is_symlink() or not path.is_file():
            errors.append(f'{path.name!r}: only regular files are allowed in lists/')
        elif not FILE_PATTERN.fullmatch(path.name):
            errors.append(f'{path.name!r}: file names are lowercase words separated by dashes, ending in .json')
        else:
            try:
                lists[path.name] = parse(path.read_bytes().decode('utf-8'))
            except (UnicodeDecodeError, ValueError) as error:
                errors.append(f'{path.name}: invalid JSON ({error})')
    return lists, errors


def new_id(prefix: str, used: set[str]) -> str:
    while True:
        value = prefix + '_' + ''.join(secrets.choice(ALPHABET) for _ in range(8))
        if value not in used:
            used.add(value)
            return value


def normalize(name: str) -> str:
    return ' '.join(unicodedata.normalize('NFC', name).casefold().split())


def dump(series: dict) -> str:
    return json.dumps(series, ensure_ascii=False, indent=2) + '\n'


def books_of(series) -> list[dict]:
    books = series.get('books') if isinstance(series, dict) else None
    return [b for b in books if isinstance(b, dict)] if isinstance(books, list) else []


def all_ids(lists: dict[str, dict]) -> set[str]:
    ids = set()
    for series in lists.values():
        if isinstance(series, dict):
            ids.add(series.get('list_id'))
        ids.update(b.get('list_id') for b in books_of(series))
    return {i for i in ids if isinstance(i, str)}
