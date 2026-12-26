"""Sphinx configuration file for filetype2 documentation."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import filetype  # noqa: E402

# Project information
project = "filetype2"
copyright = "2026, Tomas Aparicio & Prateek Dagar"
author = "Tomas Aparicio"
release = filetype.__version__
version = filetype.__version__

# General configuration
extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_copybutton",
    "sphinx_autodoc_typehints",
]

# Source file suffixes
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

# MyST Markdown Parser options
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "fieldlist",
    "tasklist",
    "attrs_inline",
    "attrs_block",
    "smartquotes",
]
myst_heading_anchors = 3

# Templates & patterns
templates_path = ["_templates"] if (Path(__file__).parent / "_templates").is_dir() else []
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
suppress_warnings = ["misc.highlighting_failure", "toc.not_included", "intersphinx.external"]

# HTML output theme
html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"] if (Path(__file__).parent / "_static").is_dir() else []

html_theme_options = {
    "logo_only": False,
    "prev_next_buttons_location": "bottom",
    "style_external_links": True,
    "navigation_depth": 4,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "includehidden": True,
    "titles_only": False,
}

# Intersphinx mapping
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# Autodoc settings
autodoc_member_order = "bysource"
autodoc_typehints = "description"
napoleon_google_docstring = True
napoleon_numpy_docstring = True
