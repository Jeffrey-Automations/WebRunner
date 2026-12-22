# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import sys
from pathlib import Path

# Reach the repo root so ``import je_web_runner`` works inside autodoc.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# -- Project information -----------------------------------------------------

project = 'WebRunner'
copyright = '2021 ~ 2026, JE-Chen'
author = 'JE-Chen'

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.autosectionlabel",
    "sphinx.ext.napoleon",
    "sphinxcontrib.mermaid",
]

# Autosummary writes per-module reference pages on every build.
autosummary_generate = True
# autosectionlabel collides on common section titles (Overview, Methods,
# Parameters, plus repeated CJK headings). Prefix every label with the
# document path so duplicates become unique.
autosectionlabel_prefix_document = True
# Public dataclasses have fields named ``bytes`` and ``type`` (EncodedChunk.bytes, FigmaHint.type ...).
# Every ``bytes`` / ``type`` annotation in a signature then matches those attributes as well as the
# builtin, and Sphinx reports the reference as ambiguous. The fields are public API and keep their
# names, so that one category is silenced; the links still resolve to the first match.
suppress_warnings = ["ref.python"]
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}
# Autodoc imports the modules it documents; some carry soft deps that
# aren't installed in the docs build environment, so silence them.
autodoc_mock_imports = [
    "selenium",
    "appium",
    "playwright",
    "PIL",
    "faker",
    "sqlalchemy",
    "locust",
    "opentelemetry",
    "axe_selenium_python",
    "testcontainers",
    "webdriver_manager",
    "requests",
    "dotenv",
    "defusedxml",
]

# sphinxcontrib-mermaid renders the ``.. mermaid::`` diagrams of the architecture pages. The Read the Docs
# build installs it, like everything else that is not mocked above, from ``docs/requirements.txt``.
mermaid_version = "10.9.0"

templates_path = ['_templates']
exclude_patterns = []

# -- Options for HTML output -------------------------------------------------

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static'] if (Path(__file__).resolve().parent / '_static').is_dir() else []
