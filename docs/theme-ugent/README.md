# UGent theme for reveal.js

A reusable [reveal.js](https://revealjs.com/) 6.x theme in the Ghent University house style.

It is **plain CSS** — no Bootstrap, no SCSS build step, no gulp. The colours and typography come
from the official UGent 2016 house style (`ugent-huisstijl-2016-bootstrap3-main`), mapped onto the
`--r-*` custom properties that reveal.js 6 exposes.

```
theme-ugent/
  ugent.css                    the theme
  fonts/panno/                 UGent Panno webfonts (woff + ttf)
  images/logo_ugent_en.svg     UGent logo
```

## Use it in a deck

Install reveal.js locally, then link the two reveal stylesheets followed by `ugent.css`:

```html
<link rel="stylesheet" href="node_modules/reveal.js/dist/reset.css">
<link rel="stylesheet" href="node_modules/reveal.js/dist/reveal.css">
<link rel="stylesheet" href="../theme-ugent/ugent.css">
```

Do **not** also link one of reveal's stock themes — this theme replaces it.

Font and logo paths inside `ugent.css` are relative to the stylesheet, so the theme folder can sit
anywhere as long as it keeps its internal structure.

### Why the theme is more than a block of variables

`reveal.css` consumes **none** of the `--r-*` custom properties — grep it for `var(--r-main-font)`
and you get zero hits. The selectors that read those properties (`.reveal`, `.reveal h1…h6`,
`.reveal-viewport`, `::selection`, …) are generated into each *theme* file by reveal's
`css/theme/template/theme.scss`. A theme written from scratch therefore has to ship that consuming
layer itself, or the variables are declared and never applied — headings silently fall back to
Times. `ugent.css` includes it, in section 3b.

## Design tokens

| Token | Value | House-style variable |
| --- | --- | --- |
| `--ugent-blue` | `#1E64C8` | `$brand-primary` |
| `--ugent-yellow` | `#FFD200` | `$brand-secondary` |
| `--ugent-pale` | `#e9f0fa` | `$brand-tertiary` |
| `--ugent-black` | `#202020` | `$black` |
| `--ugent-grey` | `#646464` | `$dark-text-color` |
| `--ugent-accent` | `#2D8CA8` | `$brand-faculty3` |

Typography is UGent Panno: `PannoTextLight` for body text and `PannoTextMedium` for headings,
matching `sass/base/_typography.scss`. Headings are UGent blue; `h4` is uppercase.

The theme is light (white ground, blue headings) because that is what UGent branding prescribes.
There is deliberately no dark variant.

## Classes

| Class | Use on | Effect |
| --- | --- | --- |
| `.ugent-title` | `<section>` | Title-slide layout: large heading with the yellow accent rule, `.deck-subtitle`, `.authors`, `.affiliations`, `.conference` and `.title-logo` children |
| `.deck-subtitle` | `<p>` in `.ugent-title` | Names which deck this is, above the shared paper title — e.g. "NuMAD demo" when several decks accompany one paper |
| `.content-slide` | `<section>` | Left-aligned body slide; pairs with `.lead`, `.two-col` and `.block` |
| `.two-col` | `<div>` inside a slide | Two equal columns. Must go on a wrapper, not the `<section>` — reveal forces `display: block` inline on sections |
| `.block` | `<div>` inside `.two-col` | Titled text block with a yellow rule above; use `<h3>` + `<p>` |
| `.figure-slide` | `<section>` | Image scaled to fit the slide with a `.caption` below |
| `.figure-wide` | `<section>` | On a `.figure-slide`: keeps the caption narrower than the slide, for wide diagrams |
| `.figure-only` | `<section>` | On a `.figure-slide` with no caption: image uses the full remaining height |
| `.no-pad` | `<section>` | Removes slide padding so content bleeds edge to edge (use for full-screen iframe slides) |
| `.ugent-closing` | `<section>` | Closing-slide layout: centred heading with the yellow accent rule, plus `.read-more`, `.paper-title` and `.paper-ref` children. Pair with `.bg-primary` |
| `.bg-primary` | `<section>` | UGent-blue section slide, white text. Paints the whole viewport, not just the inset slide box, so the blue runs edge to edge |
| `.bg-tertiary` | `<section>` | Pale-blue section slide |
| `.lead` | `<p>` | Intro paragraph |
| `.slide-logo` | `<img>` | Persistent corner logo — place it *outside* `.slides` so it is not scaled with slide content. Add `.on-dark` (the decks toggle it from `updateChrome()`) to invert it on a `.bg-primary` slide, where the blue logo would otherwise disappear |

### Sizing a figure

`.figure-slide` sizes its image with `--figure-max-h`, a height budget expressed in px of reveal's
fixed coordinate space (the `height` you pass to `Reveal.initialize`, 900 in these decks) — *not*
in `vh`, which would track the browser window rather than the slide. The default is `720px`.

That budget, not the slide width, is usually what limits the image. If a diagram looks too small
and there is empty space either side of it, raise the budget on that slide:

```html
<section class="figure-slide" style="--figure-max-h: 760px"> … </section>
```

Check the result rather than eyeballing it — the section grows with its content, so a slide can
overflow the 900px slide box while still looking fine in a maximised window:

```js
Reveal.getCurrentSlide().getBoundingClientRect().height / Reveal.getScale()  // must stay < 900
```

Leave ~40px of margin for font-loading variation.

## Full-screen iframe slides

```html
<section class="no-pad"
         data-background-iframe="https://example.ugent.be"
         data-background-interactive
         data-preload></section>
```

Two things to know:

- `data-background-interactive` makes reveal set `pointer-events: none` on the `<section>` so that
  clicks reach the iframe. Anything you put on that slide becomes unclickable, so keep it empty —
  an `<aside class="notes">` is fine, since speaker notes are never rendered on the slide itself.
- The embedded site must not send `X-Frame-Options` or a CSP `frame-ancestors` header, or the frame
  stays blank. Test the URL before relying on it in a talk, and keep a screenshot fallback.

### Showing the embedded URL

An embedded service usually prints its own address far too small to project, and a cross-origin
iframe cannot be restyled from the deck. Add `data-url` (and optionally `data-url-label`) to the
slide to get a full-width banner along the bottom instead:

```html
<section class="no-pad"
         data-background-iframe="https://data.example.be/"
         data-background-interactive
         data-preload
         data-url="data.example.be/sparql"
         data-url-label="Public SPARQL endpoint"></section>
```

This needs the banner element and the handler that fills it. The element must sit **inside
`.reveal` but outside `.slides`** — reveal transforms `.slides` to scale the deck, and a
transformed ancestor becomes the containing block for `position: fixed` descendants, so a banner
placed inside a slide can neither reach the screen edges nor keep its type at true screen px:

```html
  </div><!-- /.slides -->
  <p class="url-banner" hidden></p>
</div><!-- /.reveal -->
```

Both decks in this repo wire it up in `updateChrome()`; copy that function when starting a new one.

## PDF export

Open the deck with `?view=print` (or the legacy `?print-pdf`), then print from Chrome with
*Landscape*, margins *None* and *Background graphics* enabled. Note that cross-origin iframe slides
generally do not render into the PDF — substitute a screenshot for those.
