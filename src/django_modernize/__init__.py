"""django-modernize: version-accurate Django modernization knowledge catalog, scanner, and fixer.

Reuses the engine from ``python-modernize`` and adds the Django catalog (Django 3.2 – 6.1) with
AST detectors for Python sources, a template track for ``.html`` templates, ``pyproject.toml``
rules for the Django <-> Python support matrix, and text rules for scripts, docs, and requirements.
"""

__version__ = "0.1.0"

__all__ = ["__version__"]
