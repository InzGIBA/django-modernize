"""``django.db.models`` rules: removed fields and options, constraint / save signatures, aggregates."""

from __future__ import annotations

import ast
from typing import ClassVar

from python_modernize.engine.context import Tri
from python_modernize.engine.rule import Edit, ImportFix, Rule, Suggestion, rule
from python_modernize.engine.version import Version

from django_modernize.rules._util import (
    constant_string,
    django_call,
    local_spelling,
    positional_to_keywords,
    remove_keyword,
    rename_keyword,
)

_MODEL_MODULE = "django.db.models"
_POSTGRES_FIELDS = "django.contrib.postgres.fields"
_POSTGRES_AGGREGATES = "django.contrib.postgres.aggregates"
_SAVE_KEYWORDS = ("force_insert", "force_update", "using", "update_fields")


def _call_text(ctx, call: ast.Call, *, drop_kw: str | None = None) -> str:
    parts = [
        ctx.segment(a) if not isinstance(a, ast.Starred) else f"*{ctx.segment(a.value)}"
        for a in call.args
    ]
    for kw in call.keywords:
        if drop_kw is not None and kw.arg == drop_kw:
            continue
        parts.append(ctx.segment(kw))
    return ", ".join(parts)


def _string_list(node: ast.AST) -> list[str] | None:
    """The string elements of a list / tuple literal made only of string constants."""
    if not isinstance(node, (ast.List, ast.Tuple)) or any(
        isinstance(e, ast.Starred) for e in node.elts
    ):
        return None
    out: list[str] = []
    for elt in node.elts:
        text = constant_string(elt)
        if text is None:
            return None
        out.append(text)
    return out


# ----------------------------------------------------------------------------------------
# Fields
# ----------------------------------------------------------------------------------------


@rule
class DjangoNullBooleanField(Rule):
    """``NullBooleanField(...)`` -> ``BooleanField(null=True, ...)`` (removed in 4.0)."""

    id = "django-nullboolean-field"
    roots = (ast.Call,)
    needles = ("NullBooleanField",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(ctx, node, f"{_MODEL_MODULE}.NullBooleanField")
        if call is None:
            return
        spelling, import_edits, _import_fixes = local_spelling(
            ctx, node, _MODEL_MODULE, "BooleanField"
        )
        resolution = ctx.resolve(call.func)
        binding = resolution.binding if resolution is not None else None
        extra: tuple[ImportFix, ...] = ()
        if (
            binding is not None
            and binding.kind == "from-import"
            and binding.attr == "NullBooleanField"
        ):
            existing = ctx.resolver.lookup(node, "BooleanField")
            if (
                binding.name != "NullBooleanField"
            ):  # aliased: keep the alias, rename the import only
                extra = (ImportFix(binding, binding.name, "rename", new_attr="BooleanField"),)
                spelling = binding.name
            elif (
                existing is not None
                and existing.kind == "from-import"
                and existing.attr == "BooleanField"
                and existing.module == binding.module
            ):
                extra = (ImportFix(binding, binding.name, "remove"),)
            else:
                extra = (ImportFix(binding, binding.name, "rename", new_attr="BooleanField"),)
            if binding.name == "NullBooleanField":
                spelling = "BooleanField"  # the import rename (or the existing alias) provides the bare name
        rest = _call_text(ctx, call)
        replacement = f"{spelling}(null=True{', ' + rest if rest else ''})"
        span = ctx.span(call)
        ctx.emit(
            self,
            node,
            span=ctx.span(call.func),
            suggestion=Suggestion(
                "use `BooleanField(null=True)` (`NullBooleanField` was removed in Django 4.0)",
                (Edit(span.start.offset, span.end.offset, replacement), *import_edits),
                "expr",
                (),
                extra,
                display=replacement,
            ),
        )


@rule
class DjangoCITextFields(Rule):
    """``CICharField`` / ``CIEmailField`` / ``CITextField`` / ``CIText`` (removed in 5.1, deprecated 4.2)."""

    id = "django-ci-text-fields"
    roots = (ast.Call, ast.ClassDef)
    needles = ("CI",)

    _FIELDS: ClassVar[dict[str, str]] = {
        "CICharField": "CharField",
        "CIEmailField": "EmailField",
        "CITextField": "TextField",
    }

    def check(self, ctx) -> None:  # type: ignore[override]
        for node in ast.walk(ctx.tree.tree):
            if isinstance(node, ast.Call):
                resolution = ctx.resolve(node.func)
                leaf = resolution.path.rsplit(".", 1)[-1] if resolution else None
                if (
                    leaf in self._FIELDS
                    and resolution is not None
                    and resolution.path.startswith(_POSTGRES_FIELDS + ".")
                ):
                    target = self._FIELDS[leaf]
                    ctx.emit(self, node, span=ctx.span(node.func)).check(
                        f'`{leaf}` was removed in Django 5.1: use `{target}(db_collation="...")` with a'
                        " case-insensitive, non-deterministic collation (PostgreSQL: `CREATE COLLATION ... (provider = icu, deterministic = false)`)"
                        " and migrate the column",
                        verified_by="build",
                    )
            elif isinstance(node, ast.ClassDef):
                for base in node.bases:
                    if (
                        ctx.resolves_to(
                            base, f"{_POSTGRES_FIELDS}.CIText", f"{_POSTGRES_FIELDS}.citext.CIText"
                        )
                        is Tri.YES
                    ):
                        ctx.emit(self, node, span=ctx.span(base)).check(
                            "the `CIText` mixin was removed in Django 5.1: drop it and set `db_collation=` on each field",
                            verified_by="build",
                        )


@rule
class DjangoIndexTogether(Rule):
    """``Meta.index_together = [["a", "b"]]`` -> ``Meta.indexes = [Index(fields=["a", "b"])]`` (deprecated 4.2, removed 5.1)."""

    id = "django-index-together"
    roots = (ast.ClassDef,)
    needles = ("index_together",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.ClassDef) or node.name != "Meta":
            return
        parent = ctx.tree.parent(node)
        if not isinstance(parent, ast.ClassDef):
            return
        assigns = [
            s
            for s in node.body
            if isinstance(s, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "index_together" for t in s.targets)
        ]
        if not assigns:
            return
        has_indexes = any(
            isinstance(s, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "indexes" for t in s.targets)
            for s in node.body
        )
        spelling, import_edits, import_fixes = local_spelling(
            ctx, assigns[0], _MODEL_MODULE, "Index"
        )
        groups: list[list[str]] = []
        for stmt in assigns:
            value = stmt.value
            elements: list[ast.AST]
            flat = _string_list(value)
            if flat is not None:
                elements = [value]  # `index_together = ["a", "b"]` is one index on both fields
            elif isinstance(value, (ast.List, ast.Tuple)):
                elements = value.elts
            else:
                ctx.emit(self, stmt, span=ctx.span(stmt)).check(
                    "`Meta.index_together` is deprecated (removed in Django 5.1): move the indexes into `Meta.indexes = [Index(fields=[...])]` and run `makemigrations`",
                    verified_by="build",
                )
                continue
            for element in elements:
                fields = _string_list(element)
                if fields is None:
                    ctx.emit(self, stmt, span=ctx.span(stmt)).check(
                        "`Meta.index_together` is deprecated (removed in Django 5.1): move the indexes into `Meta.indexes = [Index(fields=[...])]` and run `makemigrations`",
                        verified_by="build",
                    )
                    return
                groups.append(fields)
        rendered = ", ".join(
            f"{spelling}(fields=[{', '.join(repr(f) for f in fields)}])" for fields in groups
        )
        target = assigns[0]
        target_span = ctx.span(target)
        if has_indexes or len(assigns) > 1:
            ctx.emit(self, target, span=ctx.span(target.targets[0])).check(
                f"`Meta.index_together` is deprecated (removed in Django 5.1): add {rendered} to the existing `Meta.indexes` and run `makemigrations` (it generates `RenameIndex`)",
                verified_by="build",
            )
            return
        replacement = f"indexes = [{rendered}]"
        ctx.emit(
            self,
            target,
            span=ctx.span(target.targets[0]),
            suggestion=Suggestion(
                "move the indexes into `Meta.indexes` (`index_together` was removed in Django 5.1)",
                (
                    Edit(target_span.start.offset, target_span.end.offset, replacement),
                    *import_edits,
                ),
                "expr",
                (),
                import_fixes,
                display=replacement,
            ),
        ).check("run `makemigrations` (it generates `RenameIndex` operations)", verified_by="build")


# ----------------------------------------------------------------------------------------
# Constraints, save(), signers
# ----------------------------------------------------------------------------------------


@rule
class DjangoCheckConstraintKwargs(Rule):
    """``CheckConstraint(check=..., name=...)`` -> ``condition=...`` (the `check` keyword was removed in 6.0)."""

    id = "django-check-constraint-kwargs"
    roots = (ast.Call,)
    needles = ("CheckConstraint",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(
            ctx,
            node,
            f"{_MODEL_MODULE}.CheckConstraint",
            f"{_MODEL_MODULE}.constraints.CheckConstraint",
        )
        if call is None:
            return
        version = ctx.version("django")
        for kw in call.keywords:
            if kw.arg == "check" and (version is None or version >= _V_5_1):
                if any(k.arg == "condition" for k in call.keywords):
                    ctx.reject(node, "`condition=` is already present; drop `check=` by hand")
                    continue
                kw_span = ctx.span(kw)
                ctx.emit(
                    self,
                    node,
                    span=kw_span,
                    suggestion=Suggestion(
                        "rename `check=` to `condition=` (the `check` keyword was removed in Django 6.0)",
                        (rename_keyword(kw, ctx, "condition"),),
                        "expr",
                        (),
                        (),
                        display=f"condition={ctx.segment(kw.value)}",
                    ),
                )
            elif kw.arg is None:
                ctx.emit(self, node, span=ctx.span(kw)).check(
                    "`CheckConstraint(**opts)` may pass the removed `check=` keyword: pass `condition=` explicitly",
                    verified_by="build",
                )
        if call.args and (version is None or version >= _V_5_0):
            builder = ctx.emit(self, node, span=ctx.span(call.args[0]))
            edits = positional_to_keywords(ctx, call, ("name", "violation_error_message"))
            if (
                edits
                and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str)
            ):
                builder.suggestion = Suggestion(
                    "pass `name=` as a keyword (positional constraint arguments were removed in Django 6.0)",
                    edits,
                    "expr",
                    (),
                    (),
                    display=", ".join(
                        f"{n}={ctx.segment(a)}"
                        for n, a in zip(
                            ("name", "violation_error_message"), call.args, strict=False
                        )
                    ),
                )
            else:
                builder.check(
                    "positional constraint arguments were removed in Django 6.0: use `condition=` / `name=` keywords",
                    verified_by="build",
                )


_V_5_0 = Version((5, 0))
_V_5_1 = Version((5, 1))


@rule
class DjangoSavePositionalArgs(Rule):
    """``super().save(False, False)`` -> keyword arguments; ``def save(self, *, ...)`` (removed in 6.0)."""

    id = "django-save-positional-args"
    roots = (ast.Call, ast.FunctionDef, ast.AsyncFunctionDef)
    needles = ("save",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if isinstance(node, ast.Call):
            self._call(ctx, node)
        else:
            self._definition(ctx, node)

    def _call(self, ctx, call: ast.Call) -> None:
        if not isinstance(call.func, ast.Attribute) or call.func.attr not in ("save", "asave"):
            return
        if not call.args or any(isinstance(a, ast.Starred) for a in call.args):
            return
        receiver = call.func.value
        is_super = (
            isinstance(receiver, ast.Call)
            and isinstance(receiver.func, ast.Name)
            and receiver.func.id == "super"
        )
        is_self = isinstance(receiver, ast.Name) and receiver.id == "self"
        if not (is_super or is_self):
            return
        edits = positional_to_keywords(ctx, call, _SAVE_KEYWORDS)
        if edits is None:
            ctx.emit(self, call, span=ctx.span(call.args[len(_SAVE_KEYWORDS)])).check(
                "`Model.save()` accepts keyword arguments only since Django 6.0",
                verified_by="build",
            )
            return
        ctx.emit(
            self,
            call,
            span=ctx.span(call.args[0]),
            suggestion=Suggestion(
                "pass `save()` arguments by keyword (positional arguments were removed in Django 6.0)",
                edits,
                "expr",
                (),
                (),
                display=", ".join(
                    f"{n}={ctx.segment(a)}" for n, a in zip(_SAVE_KEYWORDS, call.args, strict=False)
                ),
            ),
        )

    def _definition(self, ctx, func) -> None:
        if func.name not in ("save", "asave"):
            return
        args = func.args
        params = [*args.posonlyargs, *args.args]
        if not params or params[0].arg != "self" or len(params) == 1:
            return
        if args.vararg or args.kwonlyargs or args.posonlyargs:
            return  # already keyword-only / *args passthrough
        names = {p.arg for p in params[1:]}
        cls = ctx.tree.parent(func)
        looks_like_model = False
        if isinstance(cls, ast.ClassDef):
            for base in cls.bases:
                target = base.func if isinstance(base, ast.Call) else base
                if ctx.resolves_to(target, f"{_MODEL_MODULE}.Model") is Tri.YES or (
                    isinstance(target, ast.Name) and target.id.endswith(("Model", "Mixin"))
                ):
                    looks_like_model = True
        if not looks_like_model and not names & set(_SAVE_KEYWORDS):
            return
        after_self = params[0]
        span = ctx.span(after_self)  # covers `self` and any annotation
        insert_at = span.end.offset
        ctx.emit(
            self,
            func,
            span=span,
            suggestion=Suggestion(
                "make the `save()` override keyword-only (positional arguments were removed in Django 6.0)",
                (Edit(insert_at, insert_at, ", *"),),
                "expr",
                (),
                (),
                display=f"def {func.name}(self, *, {', '.join(p.arg for p in params[1:])})",
            ),
        )


@rule
class DjangoPositionalSigner(Rule):
    """``Signer("key")`` -> ``Signer(key="key")`` (positional arguments were removed in 5.1)."""

    id = "django-positional-signer"
    roots = (ast.Call,)
    needles = ("Signer",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(
            ctx, node, "django.core.signing.Signer", "django.core.signing.TimestampSigner"
        )
        if call is None or not call.args:
            return
        edits = positional_to_keywords(ctx, call, ("key", "sep", "salt", "algorithm"))
        if edits is None:
            ctx.emit(self, call, span=ctx.span(call.args[0])).check(
                "`Signer` / `TimestampSigner` accept keyword arguments only since Django 5.1",
                verified_by="build",
            )
            return
        ctx.emit(
            self,
            call,
            span=ctx.span(call.args[0]),
            suggestion=Suggestion(
                "pass `Signer` arguments by keyword (positional arguments were removed in Django 5.1)",
                edits,
                "expr",
                (),
                (),
                display=", ".join(
                    f"{n}={ctx.segment(a)}"
                    for n, a in zip(("key", "sep", "salt", "algorithm"), call.args, strict=False)
                ),
            ),
        )


# ----------------------------------------------------------------------------------------
# QuerySet / expression arguments
# ----------------------------------------------------------------------------------------


@rule
class DjangoNullsFirstFalse(Rule):
    """``F("x").asc(nulls_first=False)`` -> ``.asc()``; ``=False`` was removed in 5.0 (use ``None``)."""

    id = "django-nulls-first-false"
    roots = (ast.Call,)
    needles = ("nulls_",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.Call):
            return
        if isinstance(node.func, ast.Attribute) and node.func.attr in ("asc", "desc"):
            pass
        elif (
            django_call(
                ctx, node, f"{_MODEL_MODULE}.OrderBy", f"{_MODEL_MODULE}.expressions.OrderBy"
            )
            is None
        ):
            return
        for kw in node.keywords:
            if (
                kw.arg in ("nulls_first", "nulls_last")
                and isinstance(kw.value, ast.Constant)
                and kw.value.value is False
            ):
                edits = remove_keyword(ctx, kw)
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(kw),
                    suggestion=Suggestion(
                        f"drop `{kw.arg}=False` (removed in Django 5.0; `None` is the default)",
                        edits,
                        "expr",
                        (),
                        (),
                    ),
                )


@rule
class DjangoFindersFindAll(Rule):
    """``finders.find(path, all=True)`` -> ``find_all=True`` (the `all` keyword was removed in 6.1)."""

    id = "django-finders-find-all"
    roots = (ast.Call,)
    needles = ("find",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(ctx, node, "django.contrib.staticfiles.finders.find")
        if call is None:
            return
        for kw in call.keywords:
            if kw.arg == "all":
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(kw),
                    suggestion=Suggestion(
                        "rename `all=` to `find_all=` (the `all` keyword was removed in Django 6.1)",
                        (rename_keyword(kw, ctx, "find_all"),),
                        "expr",
                        (),
                        (),
                        display=f"find_all={ctx.segment(kw.value)}",
                    ),
                )


@rule
class DjangoPostgresAggregateOrdering(Rule):
    """``ArrayAgg("x", ordering="y")`` -> ``order_by="y"`` (the `ordering` keyword was removed in 6.1)."""

    id = "django-postgres-aggregate-ordering"
    roots = (ast.Call,)
    needles = ("ordering",)

    _AGGREGATES = ("ArrayAgg", "JSONBAgg", "StringAgg")

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.Call):
            return
        resolution = ctx.resolve(node.func)
        leaf = resolution.path.rsplit(".", 1)[-1] if resolution else None
        if (
            leaf not in self._AGGREGATES
            or resolution is None
            or not resolution.path.startswith(_POSTGRES_AGGREGATES + ".")
        ):
            return
        for kw in node.keywords:
            if kw.arg == "ordering":
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(kw),
                    suggestion=Suggestion(
                        "rename `ordering=` to `order_by=` (the `ordering` keyword was removed in Django 6.1)",
                        (rename_keyword(kw, ctx, "order_by"),),
                        "expr",
                        (),
                        (),
                        display=f"order_by={ctx.segment(kw.value)}",
                    ),
                )


@rule
class DjangoFormatHtmlNoArgs(Rule):
    """``format_html("<b>hi</b>")`` -> ``mark_safe("<b>hi</b>")`` (no-argument calls were removed in 6.0)."""

    id = "django-format-html-no-args"
    roots = (ast.Call,)
    needles = ("format_html",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(ctx, node, "django.utils.html.format_html")
        if (
            call is None
            or len(call.args) != 1
            or call.keywords
            or isinstance(call.args[0], ast.Starred)
        ):
            return
        if any(kw.arg == "args" or kw.arg == "kwargs" for kw in call.keywords):
            return
        spelling, import_edits, import_fixes = local_spelling(
            ctx, node, "django.utils.safestring", "mark_safe"
        )
        replacement = f"{spelling}({ctx.segment(call.args[0])})"
        span = ctx.span(call)
        edits: list[Edit] = [Edit(span.start.offset, span.end.offset, replacement), *import_edits]
        ctx.emit(
            self,
            node,
            span=ctx.span(call.func),
            suggestion=Suggestion(
                "`format_html()` without arguments was removed in Django 6.0: use `mark_safe()`",
                tuple(edits),
                "expr",
                (),
                import_fixes,
                display=replacement,
            ),
        )
