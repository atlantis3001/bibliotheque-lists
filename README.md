# bibliotheque-lists

Ready-made book series lists for [Bibliothèque](https://github.com/atlantis3001/bibliotheque), an Android app that tracks which books of a series you own and have read.

The app's **Catalogue** screen reads these lists: pick a series and it is imported, or updated if it is already in your library (your Owned / Read boxes and the books you added yourself are kept).

- `lists/` — one JSON file per series.
- `schema/series.schema.json` — the format of a list.
- `scripts/` — checks, `list_id` generation and the index build.

## How it is published

On every merge on `master`, a workflow checks every list again, builds the index and publishes it with GitHub Pages:

- Index: <https://atlantis3001.github.io/bibliotheque-lists/index.json>
- Each list: `https://atlantis3001.github.io/bibliotheque-lists/lists/<file>.json`

If the checks fail, nothing is published and the app keeps the previous catalogue.

## Contributing

New series and corrections are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

The lists are under [CC BY-SA 4.0](LICENSE): you may reuse and adapt them, crediting this repository, and share your changes under the same licence.
