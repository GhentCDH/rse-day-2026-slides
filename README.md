# Projects End. Infrastructure Lives On?

Joren Six’s talk for the 4th Belgian Research Software Engineering Day, 15 December 2026, VIB-UGent, Ghent. [Read the abstract](abstract.txt).

## Run the slides locally

From the repository root, run:

```sh
python3 -m http.server 8000 --directory docs
```

Open <http://localhost:8000/>. Use the arrow keys to navigate, Escape for the slide overview, and S for speaker notes. The live IPEM archive slide requires an internet connection. The rest of the deck uses bundled assets.

To export a PDF, open <http://localhost:8000/?view=print> in Chrome and print in landscape with no margins and background graphics enabled.

## GitHub Pages

In **Settings → Pages**, choose **Deploy from a branch**, select `main` and `/docs`, and save. GitHub Pages serves the deck from `docs/index.html`.

## Edit the deck

- [Slides and speaker notes](docs/index.html)
- [Deck styles](docs/deck.css) and [reveal.js configuration](docs/deck.js)
- [UGent theme documentation](docs/theme-ugent/README.md)
- [Diagram generator](docs/tools/make_svgs.py). Run `python3 docs/tools/make_svgs.py` from the repository root to regenerate its SVGs.

To update the bundled reveal.js, set the version in [`docs/package.json`](docs/package.json), then run `npm install` and `npm run vendor` from `docs/`. Commit the updated lockfile and files in `docs/vendor/reveal.js/`.

## Credits

Ghent University provides the primary funding through GhentCDH, with additional support from **CLARIAH-VL+** (Paving the Way for an SSH Open Science Cloud for Flanders), a Research Foundation – Flanders (FWO) International Research Infrastructure project (I001525N, 2025–2028).
