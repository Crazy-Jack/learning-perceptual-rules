# Learning a Visual Grammar from Natural Images

Tianqin Li's CSD blog review draft.

**Read the article:** https://crazy-jack.github.io/learning-perceptual-rules/

The site preserves the CSD blog layout and publishes only this article. The
article remains a draft; its date and committee metadata are provisional.
This is a personal review copy, not the official CSD blog publication.

## Update the article

Edit `site/content/2026/learning-perceptual-rules.md` and place figures in
`site/static/2026/learning-perceptual-rules/`. Push to `main`; GitHub Actions
builds, checks local links and images, and publishes the site automatically.

The initial Markdown is an exact copy of the current CSD blog working draft.
Later edits in the original `csd-blog` checkout must be copied into this
repository before publishing.

## Local build

Install Zola 0.19.2 and Python 3.11 or later, then run:

```sh
python build.py --zola /path/to/zola
```

The output is in `public/`. Build URLs use the configured GitHub Pages address.
For live editing, run `zola --root site serve --drafts` and open the article
at `/2026/learning-perceptual-rules/` on the printed preview address.

## Credits

The layout comes from [CMU CSD PhD Blog](https://github.com/cmu-csd-phd/csd-blog)
and its Even theme. The theme's license is retained at `site/themes/even/LICENSE`.
Image credits and licenses are preserved in the article. Two introductory
Wikimedia images and Slideout 1.0.1 are bundled so reading does not depend on
external asset hosts. Their source URLs are recorded in
`site/static/review-assets/sources.json`.

Search-engine indexing is discouraged for this review draft. The website and
repository are public; the indexing setting is not an access restriction.
