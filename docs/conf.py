"""Sphinx configuration for the Paper World documentation.

hsrc wrote the first version of this file. Edit it freely: hsrc does not
change it again.
"""

import importlib.metadata
import sys
from pathlib import Path

# Import the code from src/ without an install, for autodoc.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

project = "Paper World"
try:
    release = importlib.metadata.version("paper-world")
except importlib.metadata.PackageNotFoundError:
    release = ""

extensions = [
    "myst_parser",  # Markdown pages
    "sphinx.ext.autodoc",  # API reference from docstrings
    "sphinx.ext.napoleon",  # Google-style docstrings
    "sphinx.ext.intersphinx",  # links to the Python documentation
    "sphinx.ext.viewcode",  # links to the highlighted source
    "sphinx.ext.doctest",  # run the examples in the pages: sphinx -b doctest
]

myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3

autodoc_member_order = "bysource"
autodoc_typehints = "description"
# Add third-party modules here when the docs build cannot import them.
autodoc_mock_imports: list[str] = []
napoleon_google_docstring = True
napoleon_numpy_docstring = False

# The doctest builder tests only the {doctest} blocks in the pages. Test the
# >>> examples in the docstrings with: python -m pytest --doctest-modules src
doctest_test_doctest_blocks = ""

intersphinx_mapping = {"python": ("https://docs.python.org/3", None)}

exclude_patterns = ["_build"]
html_theme = "furo"
html_title = project
