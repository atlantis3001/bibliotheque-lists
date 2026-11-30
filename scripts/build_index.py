import json
import sys
from collections import Counter
from pathlib import Path

from lists import normalize, scan


def build_index(lists: dict[str, dict]) -> dict:
    entries = []
    for file, series in lists.items():
        authors = Counter(a for book in series['books'] for a in book.get('authors', []))
        entries.append(
            {
                'list_id': series['list_id'],
                'name': series['name'].strip(),
                'path': f'lists/{file}',
                'authors': [name for name, _ in authors.most_common(3)],
                'books': len(series['books']),
            }
        )
    return {'version': 1, 'lists': sorted(entries, key=lambda e: normalize(e['name']))}


# Publishes exactly the files that were checked, nothing else from lists/.
def main(out: Path) -> int:
    lists, errors = scan(Path('lists'))
    if errors:
        print('\n'.join(errors))
        return 1
    (out / 'lists').mkdir(parents=True, exist_ok=True)
    for file in lists:
        (out / 'lists' / file).write_bytes((Path('lists') / file).read_bytes())
    (out / 'index.json').write_text(json.dumps(build_index(lists), ensure_ascii=False) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main(Path(sys.argv[1])))
