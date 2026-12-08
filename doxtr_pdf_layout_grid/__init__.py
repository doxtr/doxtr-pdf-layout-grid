"""GridCN-inspired futuristic tactical HUD Sphinx PDF layout engine."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from doxtr_theme_core import (
    DEFAULT_CORE_THEME_SPEC,
    compute_dark_palette,
    deep_update,
    get_active_theme,
    register_layout,
)

__version__ = "0.1.0"

PACKAGE_DIR = Path(__file__).resolve().parent
LATEX_STYLES_DIR = PACKAGE_DIR / "latex_styles"

# Register immediately so Doxtr orchestrator resolves "grid" for PDF builds.
register_layout(
    "pdf",
    "grid",
    "doxtr_pdf_layout_grid",
    priority=100,
)


def _grid_need_variant(token: str) -> dict[str, str]:
    """Build light/dark-safe need type overrides backed by a semantic token."""
    return {
        "title_background_color": f"dd:{token}",
        "title_font_color": f"dd:{token}:contrast:fg:page",
        "title_color": f"dd:{token}:contrast:fg:page",
        "title_icon_color": f"dd:{token}:contrast:fg:page",
        "segmentation_color": f"dd:{token}",
        "metadata_background_color": "dd:surface",
        "metadata_key_color": f"dd:{token}",
        "metadata_font_color": "dd:text_muted",
    }


def _grid_admon_variant(token: str, icon_bg: str | None = None) -> dict[str, str]:
    """Build semantic admonition color defaults with sharp GridCN contrast."""
    return {
        "title_background_color": f"dd:{token}",
        "title_icon_box_background_color": icon_bg or f"dd:{token}:darken:22",
        "title_font_color": f"dd:{token}:contrast:fg:page",
        "title_icon_color": "dd:this:title_icon_box_background_color:contrast:fg:page",
        "content_background_color": "dd:surface",
        "content_background_color_nested": "dd:surface_alt",
        "content_font_color": "dd:text",
    }


def _build_grid_pdf_defaults(spec: Any = None) -> dict[str, Any]:
    """Return structural GridCN PDF defaults using active theme tokens & fonts."""
    effective_spec = spec if spec is not None else DEFAULT_CORE_THEME_SPEC
    fonts = getattr(effective_spec, "fonts", None) or DEFAULT_CORE_THEME_SPEC.fonts
    sans = getattr(fonts, "sans_font", None) or DEFAULT_CORE_THEME_SPEC.fonts.sans_font
    mono = getattr(fonts, "mono_font", None) or DEFAULT_CORE_THEME_SPEC.fonts.mono_font

    core_light = DEFAULT_CORE_THEME_SPEC.light.to_semantic_dict()
    core_dark = (
        DEFAULT_CORE_THEME_SPEC.dark.to_semantic_dict()
        if DEFAULT_CORE_THEME_SPEC.dark is not None
        else {}
    )
    spec_light = effective_spec.light.to_semantic_dict() if getattr(effective_spec, "light", None) else {}
    merged_light = {**core_light, **spec_light}
    semantic_defaults: dict[str, Any] = dict(merged_light)
    if effective_spec.name == "core":
        if core_dark:
            semantic_defaults["dark"] = core_dark
    elif getattr(effective_spec, "dark", None) is not None:
        spec_dark = effective_spec.dark.to_semantic_dict()
        semantic_defaults["dark"] = compute_dark_palette(
            merged_light,
            spec_dark,
            strategy=str(getattr(effective_spec, "dark_strategy", "auto") or "auto"),
        )

    defaults: dict[str, Any] = {
        "semantic_palette": semantic_defaults,
        "globals": {
            "light": {
                "show_release": True,
                "wcag_level": 4.5,
            },
            "dark": {
                "wcag_level": 4.5,
            },
        },
        "title_page": {
            "template": "default",
            "page_color": "dd:primary:darken:70",
            "top_line": True,
            "title_font": sans,
            "title_size": r"\fontsize{36pt}{42pt}\selectfont",
            "title_color": "dd:this:page_color:contrast:fg:page:aaa",
            "subtitle_font": sans,
            "subtitle_size": r"\fontsize{16pt}{20pt}\selectfont",
            "subtitle_color": "dd:this:page_color:contrast:fg:secondary",
            "author_font": sans,
            "author_size": r"\fontsize{13pt}{16pt}\selectfont",
            "author_color": "dd:this:page_color:contrast:fg:page:aaa",
            "date_font": mono,
            "date_size": r"\fontsize{11pt}{14pt}\selectfont",
            "date_color": "dd:this:page_color:contrast:fg:text_muted",
            "release_version_font": mono,
            "release_version_size": r"\fontsize{10pt}{13pt}\selectfont",
            "release_version_color": "dd:this:page_color:contrast:fg:secondary",
        },
        "headings": {
            "align": "left",
            "numbers_in_margin": False,
            "chapter": {
                "font": sans,
                "color": "dd:primary",
                "line_color": "dd:secondary",
                "number_font": sans,
                "number_color": "dd:primary",
            },
            "section": {
                "font": sans,
                "color": "dd:secondary",
                "number_font": sans,
                "number_color": "dd:secondary",
            },
            "subsection": {
                "font": sans,
                "color": "dd:primary",
                "number_font": sans,
                "number_color": "dd:primary",
            },
            "subsubsection": {
                "font": sans,
                "color": "dd:text_muted",
                "number_font": sans,
                "number_color": "dd:text_muted",
            },
        },
        "parts": {
            "font": sans,
            "color": "dd:primary",
            "number_font": sans,
            "number_color": "dd:secondary",
            "number_part_font": sans,
            "number_part_color": "dd:text_muted",
            "number_number_font": sans,
            "number_number_color": "dd:secondary",
        },
        "epigraphs": {
            "font": sans,
            "color": "dd:text_muted",
            "author_font": sans,
            "author_color": "dd:primary",
        },
        "draft": {
            "color": "dd:border",
            "font": sans,
        },
        "admonitions": {
            "generic": _grid_admon_variant("primary", "dd:primary:darken:25"),
            "note": _grid_admon_variant("info"),
            "tip": _grid_admon_variant("success"),
            "hint": _grid_admon_variant("secondary"),
            "important": _grid_admon_variant("primary"),
            "warning": _grid_admon_variant("warning"),
            "caution": _grid_admon_variant("accent"),
            "danger": _grid_admon_variant("danger"),
            "error": _grid_admon_variant("danger", "dd:danger:darken:25"),
            "attention": _grid_admon_variant("warning"),
            "seealso": _grid_admon_variant("secondary"),
        },
        "needs": {
            "generic": _grid_need_variant("primary"),
            "req": _grid_need_variant("secondary"),
            "spec": _grid_need_variant("info"),
            "decision": _grid_need_variant("success"),
            "risk": _grid_need_variant("danger"),
        },
        "highlights": {
            "title_font": sans,
            "title_font_color": "dd:primary",
            "border_color": "dd:secondary",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "todo": {
            "title_font": sans,
            "title_font_color": "dd:warning:contrast:fg:page",
            "title_background_color": "dd:warning",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "code": {
            "generic": {
                "style": "default",
                "show_mac_dots": False,
                "border_width": "1pt",
                "title_font": sans,
                "title_background_color": "dd:surface_alt",
                "title_font_color": "dd:primary",
                "icon_color": "dd:primary",
                "content_font": mono,
                "content_background_color": "dd:code_bg",
                "content_font_color": "dd:code_fg",
                "border_color": "dd:border",
            },
        },
        "tables": {
            "generic": {
                "title_style": "classic",
                "caption_position": "top",
                "header_background_color": "dd:primary",
                "header_font_color": "dd:primary:contrast:fg:page",
                "header_font": sans,
                "row_color_odd": "dd:surface",
                "row_color_even": "dd:page",
                "border_color": "dd:border",
                "title_background_color": "dd:primary",
                "title_font_color": "dd:primary:contrast:fg:page",
                "title_font": sans,
                "title_background_fade_mask_color": "dd:page",
            },
        },
        "figures": {
            "generic": {
                "caption_background_color": "dd:surface",
                "caption_font_color": "dd:secondary",
                "caption_font": sans,
            },
        },
        "sidebar": {
            "border_radius": "0pt",
            "border_width": "1pt",
            "border_color": "dd:secondary",
            "title_font": sans,
            "title_background_color": "dd:secondary",
            "title_font_color": "dd:secondary:contrast:fg:page",
            "title_icon_color": "dd:secondary:contrast:fg:page",
            "subtitle_font": sans,
            "subtitle_font_color": "dd:primary",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "topic": {
            "title_position": "top",
            "border_width": "1pt",
            "cutaway_depth": "0pt",
            "title_font": sans,
            "title_background_color": "dd:primary",
            "title_font_color": "dd:primary:contrast:fg:page",
            "title_icon_color": "dd:primary:contrast:fg:page",
            "border_color": "dd:border",
            "bottom_frame_color": "dd:secondary",
            "cutaway_fill_color": "dd:page",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "contents": {
            "border_width": "1pt",
            "cutaway_depth": "0pt",
            "title_font": sans,
            "title_background_color": "dd:primary",
            "title_font_color": "dd:primary:contrast:fg:page",
            "title_icon_color": "dd:primary:contrast:fg:page",
            "border_color": "dd:border",
            "bottom_frame_color": "dd:secondary",
            "cutaway_fill_color": "dd:page",
            "content_font_color": "dd:text",
            "content_background_color": "dd:surface",
        },
        "containers": {
            "default": {
                "title_style": "classic",
                "container_frame": True,
                "frame_arc": "0pt",
                "show_shadow": False,
                "border_width": "1pt",
                "title_font": sans,
                "title_color": "dd:primary",
                "title_font_color": "dd:primary:contrast:fg:page",
                "title_icon_color": "dd:primary:contrast:fg:page",
                "content_font_color": "dd:text",
                "content_background_color": "dd:surface",
            },
            "highlight-section": {
                "title_style": "classic",
                "container_frame": True,
                "frame_arc": "0pt",
                "show_shadow": False,
                "title_font": sans,
                "title_color": "dd:primary",
                "title_font_color": "dd:primary:contrast:fg:page",
                "title_icon_color": "dd:secondary",
                "content_font_color": "dd:text",
                "content_background_color": "dd:surface_alt",
            },
            "alice": {
                "title_style": "classic",
                "container_frame": True,
                "frame_arc": "0pt",
                "title_font": sans,
                "title_color": "dd:primary",
                "title_font_color": "dd:primary:contrast:fg:page",
                "title_icon_color": "dd:primary:contrast:fg:page",
                "content_font_color": "dd:text",
                "content_background_color": "dd:surface",
            },
            "bob": {
                "title_style": "classic",
                "container_frame": True,
                "frame_arc": "0pt",
                "title_font": sans,
                "title_color": "dd:secondary",
                "title_font_color": "dd:secondary:contrast:fg:page",
                "title_icon_color": "dd:secondary:contrast:fg:page",
                "content_font_color": "dd:text",
                "content_background_color": "dd:surface_alt",
            },
            "folder": {
                "title_style": "classic",
                "container_frame": True,
                "frame_arc": "0pt",
                "show_shadow": False,
                "title_font": sans,
                "title_color": "dd:primary",
                "title_background_color": "dd:secondary",
                "title_font_color": "dd:secondary:contrast:fg:page",
                "content_font_color": "dd:text",
                "content_background_color": "dd:surface",
                "shadow_color": "dd:border",
            },
        },
        "toc": {
            "title_font": sans,
            "title_color": "dd:primary",
            "chapter_font": sans,
            "chapter_color": "dd:primary",
            "section_color": "dd:secondary",
            "subsection_color": "dd:text_muted",
            "dot_leader_color": "dd:border",
            "page_number_font": mono,
            "page_number_color": "dd:primary",
        },
        "links": {
            "inner_color": "dd:secondary",
            "outer_color": "dd:primary",
        },
    }

    heading_fonts = getattr(fonts, "heading_fonts", {}) or {}
    for lvl in ("chapter", "section", "subsection", "subsubsection"):
        if heading_fonts.get(lvl) and lvl in defaults["headings"]:
            defaults["headings"][lvl]["font"] = heading_fonts[lvl]
            defaults["headings"][lvl]["number_font"] = heading_fonts[lvl]
    if heading_fonts.get("part"):
        for k in ("font", "number_font", "number_part_font", "number_number_font"):
            if k in defaults["parts"]:
                defaults["parts"][k] = heading_fonts["part"]
    return defaults


def _on_config_inited_grid_pdf(app: Any, config: Any) -> None:
    """Apply GridCN PDF structural styles without overriding brand or user settings."""
    active = get_active_theme(config)

    existing_paths = list(getattr(config, "doxtr_theme_style_paths", []) or [])
    grid_path = str(LATEX_STYLES_DIR)
    if grid_path not in existing_paths:
        config.doxtr_theme_style_paths = [grid_path, *existing_paths]

    existing_defaults = dict(getattr(config, "doxtr_theme_defaults", {}) or {})
    config.doxtr_theme_defaults = deep_update(
        _build_grid_pdf_defaults(active), existing_defaults
    )

    raw = getattr(config, "_raw_config", None) or {}
    if "doxtr_show_release" not in raw:
        config.doxtr_show_release = True
    if "doxtr_show_list_of_figures" not in raw:
        config.doxtr_show_list_of_figures = True
    if "doxtr_show_list_of_tables" not in raw:
        config.doxtr_show_list_of_tables = True
    if "doxtr_show_list_of_listings" not in raw:
        config.doxtr_show_list_of_listings = True
    if "doxtr_footer_logo_height" not in raw:
        config.doxtr_footer_logo_height = "1.5em"


def setup(app: Any) -> dict[str, Any]:
    """Sphinx extension entry point for ``doxtr_pdf_layout_grid``."""
    app.setup_extension("doxtr_theme_core")
    register_layout("pdf", "grid", "doxtr_pdf_layout_grid", priority=100)
    app.setup_extension("doxtr_pdf_layout_core")
    app.connect("config-inited", _on_config_inited_grid_pdf, priority=850)

    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
