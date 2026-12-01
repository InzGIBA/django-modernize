"""Time-zone rules: ``django.utils.timezone.utc`` (removed in 5.0) and ``pytz`` (removed in 5.0)."""

from __future__ import annotations

import ast

from python_modernize.engine.context import Tri
from python_modernize.engine.rule import ImportFix, Rule, Suggestion, rule
from python_modernize.engine.version import Version

from django_modernize.rules._util import django_call, remove_keyword, rewrite_reference

_PY_3_9 = Version((3, 9))
_PY_3_11 = Version((3, 11))


def _fix_imports(suggestion):
    """`import datetime.timezone` is legal but unidiomatic: import the top-level package."""
    if suggestion is None:
        return None
    fixed = tuple(
        ImportFix(f.binding, f.root_name, f.action, new_attr=f.new_attr, module="datetime")
        if f.action == "add_import" and (f.module or "").startswith("datetime.")
        else f
        for f in suggestion.import_fixes
    )
    return Suggestion(
        suggestion.message,
        suggestion.edits,
        suggestion.kind,
        suggestion.preserved_holes,
        fixed,
        suggestion.display,
    )


def _utc_target(ctx) -> str:
    py = ctx.version("python")
    return "datetime.UTC" if py is None or py >= _PY_3_11 else "datetime.timezone.utc"


@rule
class DjangoTimezoneUtc(Rule):
    """``timezone.utc`` -> ``datetime.UTC`` (deprecated 4.1, removed 5.0)."""

    id = "django-timezone-utc"
    roots = (ast.Name, ast.Attribute)
    needles = ("utc",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if ctx.resolves_to(node, "django.utils.timezone.utc") is not Tri.YES:
            return
        target = _utc_target(ctx)
        refs = [
            n
            for n in ast.walk(ctx.tree.tree)
            if isinstance(n, (ast.Name, ast.Attribute))
            and ctx.resolves_to(n, "django.utils.timezone.utc") is Tri.YES
        ]
        suggestion = _fix_imports(
            rewrite_reference(
                ctx,
                node,
                old_path="django.utils.timezone.utc",
                target=target,
                rewritten=refs,
                message=f"use `{target}` (`timezone.utc` was removed in Django 5.0)",
            )
        )
        builder = ctx.emit(self, node, span=ctx.span(node), suggestion=suggestion)
        if suggestion is None:
            builder.check(
                f"`django.utils.timezone.utc` was removed in Django 5.0: import `datetime` and use `{target}`",
                verified_by="reading",
            )


@rule
class DjangoPytz(Rule):
    """``pytz.timezone("Europe/Paris")`` -> ``ZoneInfo("Europe/Paris")``; pytz support was removed in 5.0."""

    id = "django-pytz"
    roots = (ast.Call, ast.Attribute, ast.Import, ast.ImportFrom)
    needles = ("pytz",)

    def _rewritten(self, ctx) -> list[ast.AST]:
        """Every `pytz.timezone(...)` callee and `pytz.utc` attribute: all refs of `pytz` move."""
        out: list[ast.AST] = []
        for n in ast.walk(ctx.tree.tree):
            if isinstance(n, ast.Attribute) and ctx.resolves_to(n, "pytz.utc") is Tri.YES:
                out.append(n)
            elif isinstance(n, ast.Call) and ctx.resolves_to(n.func, "pytz.timezone") is Tri.YES:
                out.append(n.func)
        return out

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            module = node.module if isinstance(node, ast.ImportFrom) else node.names[0].name
            if module == "pytz" or (module or "").startswith("pytz."):
                ctx.emit(self, node).check(
                    "Django 4.0 uses `zoneinfo` by default and removed pytz support in 5.0: replace `pytz.timezone(name)` with `zoneinfo.ZoneInfo(name)` and `pytz.utc` with `datetime.UTC`",
                    verified_by="reading",
                )
            return
        if isinstance(node, ast.Attribute) and ctx.resolves_to(node, "pytz.utc") is Tri.YES:
            target = _utc_target(ctx)
            refs = self._rewritten(ctx)
            suggestion = _fix_imports(
                rewrite_reference(
                    ctx,
                    node,
                    old_path="pytz.utc",
                    target=target,
                    rewritten=refs,
                    message=f"use `{target}` (pytz support was removed in Django 5.0)",
                )
            )
            builder = ctx.emit(self, node, span=ctx.span(node), suggestion=suggestion)
            if suggestion is None:
                builder.check(
                    f"pytz support was removed in Django 5.0: use `{target}`", verified_by="reading"
                )
            return
        call = django_call(ctx, node, "pytz.timezone")
        if call is None:
            return
        py = ctx.version("python")
        if py is not None and py < _PY_3_9:
            ctx.emit(self, node, span=ctx.span(node.func)).check(
                "pytz support was removed in Django 5.0: use `zoneinfo.ZoneInfo` (`backports.zoneinfo` on Python 3.8)",
                verified_by="reading",
            )
            return
        refs = self._rewritten(ctx)
        if len(call.args) != 1 or call.keywords:
            ctx.emit(self, node, span=ctx.span(node.func)).check(
                "`pytz.timezone(...)` with extra arguments has no direct `zoneinfo.ZoneInfo` equivalent",
                verified_by="reading",
            )
            return
        suggestion = _fix_imports(
            rewrite_reference(
                ctx,
                node.func,
                old_path="pytz.timezone",
                target="zoneinfo.ZoneInfo",
                rewritten=refs,
                message="use `zoneinfo.ZoneInfo` (pytz support was removed in Django 5.0)",
            )
        )
        builder = ctx.emit(self, node, span=ctx.span(node.func), suggestion=suggestion)
        if suggestion is None:
            builder.check(
                "pytz support was removed in Django 5.0: use `zoneinfo.ZoneInfo(name)`",
                verified_by="reading",
            )


@rule
class DjangoIsDstArgument(Rule):
    """``timezone.make_aware(value, is_dst=None)`` -> drop ``is_dst=`` (removed in 5.0)."""

    id = "django-is-dst-argument"
    roots = (ast.Call,)
    needles = ("is_dst",)

    _TARGETS = (
        "django.utils.timezone.make_aware",
        "django.db.models.functions.Trunc",
        "django.db.models.functions.TruncSecond",
        "django.db.models.functions.TruncMinute",
        "django.db.models.functions.TruncHour",
        "django.db.models.functions.TruncDay",
        "django.db.models.functions.TruncWeek",
        "django.db.models.functions.TruncMonth",
        "django.db.models.functions.TruncQuarter",
        "django.db.models.functions.TruncYear",
    )

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(ctx, node, *self._TARGETS)
        if call is None:
            return
        for kw in call.keywords:
            if kw.arg == "is_dst":
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(kw),
                    suggestion=Suggestion(
                        "drop `is_dst=` (the pytz-specific argument was removed in Django 5.0)",
                        remove_keyword(ctx, kw),
                        "expr",
                        (),
                        (),
                    ),
                )
