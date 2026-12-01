"""Django 4.0 removals in ``django.utils.encoding`` / ``django.utils.translation``: the ``*_text`` and
``u*gettext`` aliases (``django-force-text``, ``django-ugettext``)."""

from __future__ import annotations

import ast
from typing import ClassVar

from python_modernize.engine.rule import Rule, rule

from django_modernize.rules._util import rename_django_symbol

_ENCODING = "django.utils.encoding"
_TRANSLATION = "django.utils.translation"


def _is_reference(node: ast.AST) -> bool:
    return isinstance(node, (ast.Name, ast.Attribute))


class _DedupeAliasedImports:
    """One finding per aliased import: every use of ``ugettext_lazy as _`` yields the same
    import-line fix, so only the first use is reported."""

    _seen: set[tuple[int, str]]

    def check(self, ctx) -> None:  # type: ignore[override]
        self._seen = set()
        super().check(ctx)  # type: ignore[misc]

    def _first_use(self, binding_id: int, leaf: str) -> bool:
        key = (binding_id, leaf)
        if key in self._seen:
            return False
        self._seen.add(key)
        return True

    def _match(self, ctx, node: ast.AST, module: str) -> None:
        if not _is_reference(node):
            return
        resolution = ctx.resolve(node)
        if resolution is None or not resolution.path.startswith(module + "."):
            return
        leaf = resolution.path.rsplit(".", 1)[-1]  # the *imported* name, not a possible alias
        new = self._MAP.get(leaf)  # type: ignore[attr-defined]
        if new is None:
            return
        suggestion = rename_django_symbol(
            ctx, node, leaf, new, message=f"use `{new}()` (removed in Django 4.0)"
        )
        if suggestion is None:
            return
        aliased = resolution.binding.name != leaf
        if not aliased or self._first_use(id(resolution.binding), leaf):
            ctx.emit(self, node, span=ctx.span(node), suggestion=suggestion)


@rule
class DjangoForceText(_DedupeAliasedImports, Rule):
    """``force_text(x)`` -> ``force_str(x)``; ``smart_text(x)`` -> ``smart_str(x)`` (removed in 4.0)."""

    id = "django-force-text"
    roots = (ast.Name, ast.Attribute)
    any_needles = ("force_text", "smart_text")
    _MAP: ClassVar[dict[str, str]] = {"force_text": "force_str", "smart_text": "smart_str"}

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        self._match(ctx, node, _ENCODING)


@rule
class DjangoUgettext(_DedupeAliasedImports, Rule):
    """``ugettext("x")`` -> ``gettext("x")``; ``ungettext_lazy`` -> ``ngettext_lazy`` (removed in 4.0)."""

    id = "django-ugettext"
    roots = (ast.Name, ast.Attribute)
    any_needles = ("ugettext", "ungettext")
    _MAP: ClassVar[dict[str, str]] = {
        "ugettext": "gettext",
        "ugettext_lazy": "gettext_lazy",
        "ugettext_noop": "gettext_noop",
        "ungettext": "ngettext",
        "ungettext_lazy": "ngettext_lazy",
    }

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        self._match(ctx, node, _TRANSLATION)
