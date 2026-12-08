# doxtr-pdf-layout-grid

GridCN-inspired futuristic tactical HUD Sphinx PDF layout engine built atop `doxtr-pdf-layout-core` and LuaLaTeX.

## Features

- Registers the `"grid"` PDF layout with `doxtr-theme-core` so any Doxtr brand theme (such as `doxtr-theme-grid`, `doxtr-theme-solarized`, or `doxtr-theme-aubergine`) renders with sharp `0pt` frames, TikZ HUD corner brackets, laser accent rules, and alternating technical geometry.
- Full semantic `--dd:` token resolution across light and dark PDF modes with strict WCAG AA contrast verification and automatic `shipout/after` `\pagecolor{ddpagebackground}` restoration across custom title pages.

## Usage

Recommended via `doxtr-theme-grid`:

```python
extensions = ["doxtr_theme_grid"]
```

Or standalone with any brand theme:

```python
extensions = ["doxtr_pdf_layout_grid"]
doxtr_pdf_layout = "grid"
```
