import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))


def book(list_id='b_aaaaaaa1', **fields):
    value = {'list_id': list_id, 'titles': {'en': 'Title'}}
    value.update(fields)
    return value


def series(name='Saga', list_id='s_aaaaaaa1', books=None):
    return {'name': name, 'list_id': list_id, 'books': [book()] if books is None else books}
