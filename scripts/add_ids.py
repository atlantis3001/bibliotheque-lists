import sys
from pathlib import Path

from lists import all_ids, dump, new_id, parse, scan


def add_ids(series: dict, used: set[str]) -> dict:
    result = {}
    for key, value in series.items():
        result[key] = value
        if key == 'name' and 'list_id' not in series:
            result['list_id'] = new_id('s', used)
    if 'list_id' not in result:
        result = {'list_id': new_id('s', used), **result}
    result['books'] = [
        {'list_id': new_id('b', used), **book} if isinstance(book, dict) and 'list_id' not in book else book
        for book in series.get('books', [])
    ]
    return result


def main(paths: list[str]) -> None:
    used = all_ids(scan(Path('lists'))[0])
    for path in map(Path, paths):
        series = parse(path.read_text(encoding='utf-8'))
        path.write_text(dump(add_ids(series, used)), encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
