"""Tests for doxtr-pdf-layout-grid light & dark LaTeX/PDF generation and WCAG contrast."""

from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from sphinx.application import Sphinx

from doxtr_theme_core import get_contrast_ratio


def _extract_tex_rgb_colors(tex: str) -> dict[str, str]:
    """Extract all \\definecolor{name}{rgb}{r, g, b} and Sphinx link colors as #RRGGBB."""
    colors: dict[str, str] = {}
    for name, r, g, b in re.findall(
        r"\\definecolor\{([^}]+)\}\{rgb\}\{\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\}",
        tex,
    ):
        colors[name] = "#{:02X}{:02X}{:02X}".format(
            int(round(float(r) * 255)),
            int(round(float(g) * 255)),
            int(round(float(b) * 255)),
        )
    for link_key in ("InnerLinkColor", "OuterLinkColor"):
        m = re.search(
            rf"{link_key}=\{{rgb\}}\{{\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\}}",
            tex,
        )
        if m:
            colors[link_key] = "#{:02X}{:02X}{:02X}".format(
                *(int(round(float(x) * 255)) for x in m.groups())
            )
    return colors


def _assert_grid_tex_wcag(tex: str, mode: str, min_ratio: float = 4.5) -> dict[str, str]:
    """Assert all emitted Grid PDF text/icon pairs meet WCAG contrast."""
    c = _extract_tex_rgb_colors(tex)
    page_bg = c["ddpagebackground"]
    title_bg = c["titlepagecolor"]
    body_fg = c["ddbodytextcolor"]

    pairs: list[tuple[str, str]] = [
        ("ddbodytextcolor", page_bg),
        ("InnerLinkColor", page_bg),
        ("OuterLinkColor", page_bg),
        ("ddtitlecolor", title_bg),
        ("ddsubtitlecolor", title_bg),
        ("ddauthorcolor", title_bg),
        ("dddatecolor", title_bg),
        ("ddreleaseversioncolor", title_bg),
        ("ddpartcolor", page_bg),
        ("ddpartnumbercolor", page_bg),
        ("ddpartnumberpartcolor", page_bg),
        ("ddpartnumbernumbercolor", page_bg),
        ("ddchaptercolor", page_bg),
        ("ddchapternumbercolor", page_bg),
        ("ddsectioncolor", page_bg),
        ("ddsectionnumbercolor", page_bg),
        ("ddsubsectioncolor", page_bg),
        ("ddsubsectionnumbercolor", page_bg),
        ("ddsubsubsectioncolor", page_bg),
        ("ddsubsubsectionnumbercolor", page_bg),
        ("ddepigraphcolor", page_bg),
        ("ddepigraphauthorcolor", page_bg),
        ("ddtableheaderfg", "ddtableheaderbg"),
        ("ddconttitletextfgtable", "ddconttitlefgtable"),
        (body_fg, "sphinxTableRowColorOdd"),
        (body_fg, "sphinxTableRowColorEven"),
        ("ddfigcaptionfg", "ddfigcaptionbg"),
        ("ddconttitletextfgdefault", "ddconttitlefgdefault"),
        ("ddconticonfgdefault", "ddconttitlefgdefault"),
        ("ddcontcontentfgdefault", "ddcontcontentbgdefault"),
        ("ddparttitletextfgalice", "ddparttitlefgalice"),
        ("ddparticonfgalice", "ddparttitlefgalice"),
        ("ddpartcontentfgalice", "ddpartcontentbgalice"),
        ("ddparttitletextfgbob", "ddparttitlefgbob"),
        ("ddparticonfgbob", "ddparttitlefgbob"),
        ("ddpartcontentfgbob", "ddpartcontentbgbob"),
        ("ddfoldertfgfolder", "ddfoldertbgfolder"),
        ("ddfoldercfgfolder", "ddfoldercbgfolder"),
        ("ddsidebartitlefg", "ddsidebartitlebg"),
        ("ddsidebariconfg", "ddsidebartitlebg"),
        ("ddsidebarsubtitlefg", "ddsidebarcontentbg"),
        ("ddsidebarcontentfg", "ddsidebarcontentbg"),
        ("ddhighlightstitlefg", "ddhighlightscontentbg"),
        ("ddhighlightscontentfg", "ddhighlightscontentbg"),
        ("ddtodotitlefg", "ddtodotitlebg"),
        ("ddtodocontentfg", "ddtodocontentbg"),
        ("ddtopictitlefg", "ddtopictitlebg"),
        ("ddtopiccontentfg", "ddtopiccontentbg"),
        ("ddcontentstitlefg", "ddcontentstitlebg"),
        ("ddcontentscontentfg", "ddcontentscontentbg"),
    ]

    for adm in (
        "generic", "note", "tip", "hint", "important",
        "warning", "caution", "danger", "error", "attention", "seealso",
    ):
        if f"ddadmon@{adm}@titlebg" in c:
            pairs.extend([
                (f"ddadmon@{adm}@titlefg", f"ddadmon@{adm}@titlebg"),
                (f"ddadmon@{adm}@iconfg", f"ddadmon@{adm}@iconboxbg"),
                (f"ddadmon@{adm}@contentfg", f"ddadmon@{adm}@contentbg"),
                (f"ddadmon@{adm}@contentfg", f"ddadmon@{adm}@contentbgnested"),
            ])

    for need in ("generic", "req", "spec", "decision", "risk"):
        if f"ddneed@{need}@titlebg" in c:
            pairs.extend([
                (f"ddneed@{need}@titlefg", f"ddneed@{need}@titlebg"),
                (f"ddneed@{need}@iconfg", f"ddneed@{need}@titlebg"),
                (f"ddneed@{need}@metafg", f"ddneed@{need}@metabg"),
                (f"ddneed@{need}@metakeyfg", f"ddneed@{need}@metabg"),
                (f"ddneed@{need}@contentfg", f"ddneed@{need}@contentbg"),
            ])

    for code_lang in ("generic", "bash", "sh", "python"):
        if f"ddcodetitlebg_{code_lang}" in c:
            pairs.extend([
                (f"ddcodetitlefg_{code_lang}", f"ddcodetitlebg_{code_lang}"),
                (f"ddcodeicon_{code_lang}", f"ddcodetitlebg_{code_lang}"),
                (f"ddcodefg_{code_lang}", f"ddcodebg_{code_lang}"),
            ])

    for fg_ref, bg_ref in pairs:
        fg_hex = fg_ref if fg_ref.startswith("#") else c[fg_ref]
        bg_hex = bg_ref if bg_ref.startswith("#") else c[bg_ref]
        ratio = get_contrast_ratio(fg_hex, bg_hex)
        assert ratio >= min_ratio, f"[{mode}] {fg_ref} ({fg_hex}) on {bg_ref} ({bg_hex}) = {ratio:.2f}:1 < {min_ratio}"

    assert get_contrast_ratio(c["ddtitlecolor"], title_bg) >= 7.0
    assert get_contrast_ratio(c["ddauthorcolor"], title_bg) >= 7.0
    return c


def test_pdf_layout_grid_standalone_light_dark_and_lualatex(tmp_path: Path) -> None:
    _exts = ["doxtr_pdf_layout_grid"]
    if importlib.util.find_spec("sphinx_needs") is not None:
        _exts.append("sphinx_needs")

    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        f"""
project = "Grid PDF Standalone"
author = "Doxtr"
extensions = {_exts!r}
doxtr_pdf_layout = "grid"
latex_documents = [("index", "gridstandalone.tex", "Grid PDF Standalone", "Doxtr", "manual")]
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text(
        """
Grid Document
=============

.. note::

   Light and dark readable HUD note.

.. code-block:: python

   def cycle_grid() -> str:
       return "grid"

.. stylebox:: highlight-section
   :title: Release Summary

   Titled HUD stylebox compiled cleanly with sharp 0pt corners.

.. topic:: Telemetry Topic

   Sharp topic panel.

.. sidebar:: System Sidebar

   Sharp sidebar panel.
""",
        encoding="utf-8",
    )

    for mode, expected_dark in (("light", False), ("dark", True)):
        out = tmp_path / f"out_{mode}"
        app = Sphinx(
            str(src),
            str(src),
            str(out),
            str(tmp_path / f"dt_{mode}"),
            buildername="latex",
            confoverrides={"doxtr_color_scheme": mode},
            status=None,
            warning=None,
        )
        app.build(force_all=True)

        assert "doxtr_pdf_layout_grid" in app.extensions
        assert app.config.doxtr_dark_mode is expected_dark
        assert app.config.doxtr_active_brand == "core"

        tex = (out / "gridstandalone.tex").read_text(encoding="utf-8")
        assert r"\AddToHookNext{shipout/after}{\pagecolor{ddpagebackground}}" in tex
        assert "arc=0pt" in tex
        assert r"\pagecolor{ddpagebackground}" in tex
        _assert_grid_tex_wcag(tex, mode)

        if shutil.which("lualatex") and shutil.which("latexmk"):
            subprocess.run(["make", "-C", str(out), "all-pdf"], check=True, capture_output=True, text=True)
            assert (out / "gridstandalone.pdf").stat().st_size > 1000


def test_pdf_layout_grid_with_brand_theme_grid_and_fonts(tmp_path: Path) -> None:
    pytest.importorskip("doxtr_theme_grid")

    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        """
project = "Doxtr Grid Suite"
author = "Jens Frey"
release = "0.1.0"
extensions = ["doxtr_theme_grid"]
latex_documents = [("index", "gridbrand.tex", "Doxtr Grid Suite", "Jens Frey", "manual")]
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text(
        """
Enter the Grid
==============

Neon orange primary and cool cyan-blue accents across light and dark PDF modes.

.. warning::

   Sector perimeter active.

.. code-block:: python

   def enter_grid(speed: int = 10) -> int:
       return speed * 2

.. list-table:: Sector Telemetry
   :header-rows: 1

   * - Node
     - Status
   * - CLU
     - ACTIVE
""",
        encoding="utf-8",
    )

    for mode, expected_primary, expected_secondary in (
        ("light", "#B83D00", "#00648A"),
        ("dark", "#FF8300", "#00D8FF"),
    ):
        out = tmp_path / f"out_{mode}"
        app = Sphinx(
            str(src),
            str(src),
            str(out),
            str(tmp_path / f"dt_{mode}"),
            buildername="latex",
            confoverrides={"doxtr_color_scheme": mode},
            status=None,
            warning=None,
        )
        app.build(force_all=True)

        assert app.config.doxtr_active_brand == "grid"
        tex = (out / "gridbrand.tex").read_text(encoding="utf-8")
        assert "Orbitron" in tex
        assert "Rajdhani" in tex
        assert "Geist Mono" in tex

        colors = _assert_grid_tex_wcag(tex, f"grid-{mode}")
        assert colors["ddchaptercolor"] == expected_primary
        assert colors["ddsectioncolor"] == expected_secondary

        if shutil.which("lualatex") and shutil.which("latexmk"):
            subprocess.run(["make", "-C", str(out), "all-pdf"], check=True, capture_output=True, text=True)
            pdf = out / "gridbrand.pdf"
            assert pdf.stat().st_size > 1000
            if shutil.which("pdffonts"):
                pf = subprocess.run(["pdffonts", str(pdf)], check=True, capture_output=True, text=True)
                assert "Orbitron" in pf.stdout
                assert "Rajdhani" in pf.stdout


def test_pdf_layout_grid_mix_and_match_no_html_leakage(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        """
project = "Mixed HTML PDF Grid"
extensions = ["doxtr_pdf_layout_grid"]
html_theme = "basic"
latex_documents = [("index", "mixgrid.tex", "Mixed HTML PDF Grid", "Doxtr", "manual")]
""",
        encoding="utf-8",
    )
    (src / "index.rst").write_text("Mix\n===\n\nBody.\n", encoding="utf-8")

    out_html = tmp_path / "out_html"
    app_h = Sphinx(str(src), str(src), str(out_html), str(tmp_path / "dt_h"), buildername="html")
    assert "doxtr_html_layout_grid" not in app_h.extensions
    app_h.build(force_all=True)
    assert "doxtr-grid.css" not in (out_html / "index.html").read_text(encoding="utf-8")

    out_tex = tmp_path / "out_tex"
    app_t = Sphinx(str(src), str(src), str(out_tex), str(tmp_path / "dt_t"), buildername="latex")
    app_t.build(force_all=True)
    assert r"\definecolor{ddpagebackground}" in (out_tex / "mixgrid.tex").read_text(encoding="utf-8")
