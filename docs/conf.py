"""Sphinx configuration for the Game of Life kata documentation."""

project = "Game of Life Kata"
copyright = "2026, Marina Todorovic"
author = "Marina Todorovic"
release = "1.0.0"

extensions = [
    "sphinx_wagtail_theme",
    "myst_parser",
    "sphinx_new_tab_link",
]

new_tab_link_show_external_link_icon = True

# Course material that lives in docs/ but is not part of the kata documentation.
exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
    "kiro.md",
    "opencode.md",
    "pi.md",
    "modules",
    "survey",
    "tracker*",
]

html_theme = "sphinx_wagtail_theme"

html_theme_options = {
    "project_name": "Game of Life Kata",
    "github_url": "https://github.com/an1raM/agentic-sdlc-marina-todorovic",
    "footer_links": "",
}

html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"
html_show_sphinx = False

myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "tasklist",
]

myst_heading_anchors = 3
