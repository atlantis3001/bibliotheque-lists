# Contributing

Thank you for helping! A contribution is a pull request that adds or changes files in `lists/`. Every pull request is checked automatically, then reviewed and merged by the maintainer. Changes to the scripts, the schema or the workflows are made by the maintainer: please open an issue instead.

## One file per series

`lists/<series-name>.json`: lowercase letters and digits separated by dashes, no accents (`lists/the-witcher.json`). Example with one book:

```json
{
  "name": "The Witcher",
  "list_id": "s_x7k2m9qa",
  "books": [
    {
      "list_id": "b_9f3ad2kq",
      "original_language": "pl",
      "titles": { "pl": "Ostatnie życzenie", "fr": "Le Dernier Vœu", "en": "The Last Wish" },
      "synopsis": { "en": "Short, spoiler-free summary.", "fr": "Résumé court, sans divulgâchage." },
      "authors": ["Andrzej Sapkowski"],
      "releases": { "pl": "1993", "fr": "2003-05-15" },
      "chrono": 2,
      "notes": "Short stories"
    }
  ]
}
```

- `name`: the series name, unique across the lists.
- `original_language`: 2-letter code (`en`, `fr`, `pl`…). `titles`, `synopsis` and `releases` are keyed by language; at least one title.
- `releases`: `YYYY` or `YYYY-MM-DD`.
- `chrono`: position in the story order (whole number), or `null` / absent.
- `authors`, `notes`, `synopsis`: optional.
- Never add `id`, `owned` or `read`: they belong to the app.

The full format is in [schema/series.schema.json](schema/series.schema.json).

## `list_id`

Every series and every book has a `list_id`. The app relies on it to update a series without losing what the user checked, so:

- **never change or remove a published `list_id`**, even to fix a typo in a title;
- a new series or a new book gets a new one.

To add the missing ones: `python3 scripts/add_ids.py lists/the-witcher.json`. Editing in GitHub's web editor? Leave them out: the failing check prints ready-to-paste ids.

## Synopses

Short (two or three sentences), **without spoilers**: the starting point, not the ending. **Write them in your own words**: never copy a publisher's blurb or another site's summary.

## Check before opening the pull request

```bash
python3 -m unittest
python3 scripts/check.py --base origin/master
```

Python 3.10 or later, no dependency. The pull request runs the same checks plus the schema.

## Licence

By contributing, you agree that your contribution is published under [CC BY-SA 4.0](LICENSE), like the rest of the lists.
