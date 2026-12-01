"""Shared helpers for the Django rule detectors."""

from __future__ import annotations

import ast
import re
from collections.abc import Sequence

from python_modernize.engine import sugg
from python_modernize.engine.context import FileContext, Tri
from python_modernize.engine.rule import Edit, ImportFix, Suggestion

SETTINGS_NAME = re.compile(r"^settings")


# ----------------------------------------------------------------------------------------
# Symbol resolution
# ----------------------------------------------------------------------------------------


def resolves_django(ctx: FileContext, node: ast.AST, *paths: str) -> bool:
    return ctx.resolves_to(node, *paths) is Tri.YES


def django_call(ctx: FileContext, node: ast.AST, *paths: str) -> ast.Call | None:
    """``node`` when it is a ``Call`` whose callee resolves to one of ``paths``."""
    if isinstance(node, ast.Call) and ctx.resolves_to(node.func, *paths) is Tri.YES:
        return node
    return None


def is_settings_file(ctx: FileContext) -> bool:
    name = ctx.path.name
    return bool(SETTINGS_NAME.match(name)) or ctx.path.parent.name == "settings"


def local_spelling(
    ctx: FileContext, at: ast.AST, module: str, name: str
) -> tuple[str, tuple[Edit, ...], tuple[ImportFix, ...]]:
    """Spelling for ``<module>.<name>`` at ``at`` plus the import maintenance it needs.

    Prefers an existing ``from <module> import name`` or a module alias (``models.BooleanField``
    through ``from django.db import models``); otherwise extends an existing ``from <module>
    import ...`` statement (returned as ``edits``) or plans a new module import (returned as
    ``import_fixes``).
    """
    existing = ctx.resolver.lookup(at, name)
    if (
        existing is not None
        and existing.kind == "from-import"
        and existing.attr == name
        and existing.module == module
    ):
        return name, (), ()
    leaf_module = module.rsplit(".", 1)[-1]
    alias = ctx.resolver.lookup(at, leaf_module)
    if (
        alias is not None
        and alias.kind == "from-import"
        and f"{ctx.resolver.absolute_module(alias)}.{alias.attr}" == module
    ):
        return f"{alias.name}.{name}", (), ()
    root = module.split(".", 1)[0]
    root_binding = ctx.resolver.lookup(at, root)
    if root_binding is not None and root_binding.kind == "import" and root_binding.module:
        base = root_binding.module
        if module == base:
            return f"{root_binding.name}.{name}", (), ()
        if module.startswith(base + "."):
            rest = module[len(base) + 1 :]
            return f"{root_binding.name}.{rest}.{name}", (), ()
    for stmt in ctx.tree.tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.level == 0 and stmt.module == module:
            if all(a.name != name for a in stmt.names):
                last = stmt.names[-1]
                end = ctx.span(last).end.offset
                return name, (Edit(end, end, f", {name}"),), ()
            return name, (), ()
    add = _add_from_import_edit(ctx, module, name, at)
    if add is not None:
        return name, (add,), ()
    plan = sugg.plan_new_symbol(ctx, f"{module}.{name}", at=at)
    if plan is None:
        return f"{module}.{name}", (), ()
    return plan.spelling, (), tuple(plan.import_fixes)


def _add_from_import_edit(ctx: FileContext, module: str, name: str, at: ast.AST) -> Edit | None:
    """Insert ``from <module> import <name>`` after the last top-level import (Django idiom).

    ``None`` when the module root is bound to something else at ``at`` (a local variable named
    ``django``), which would make the unqualified spelling wrong.
    """
    root = module.split(".", 1)[0]
    root_binding = ctx.resolver.lookup(at, root)
    if root_binding is not None and not (
        root_binding.kind == "import"
        and root_binding.module
        and (module == root_binding.module or module.startswith(root_binding.module + "."))
    ):
        return None
    body = ctx.tree.tree.body
    last_import = next(
        (s for s in reversed(body) if isinstance(s, (ast.Import, ast.ImportFrom))), None
    )
    if last_import is None:
        return None
    _, line_end = ctx.smap.line_span(last_import.end_lineno)  # type: ignore[attr-defined]
    return Edit(
        line_end, line_end, f"from {module} import {name}\n", f"add `from {module} import {name}`"
    )


def rename_django_symbol(
    ctx: FileContext, node: ast.AST, old_leaf: str, new_leaf: str, *, message: str
) -> Suggestion | None:
    """Rewrite a reference to ``django.<...>.<old_leaf>`` to ``new_leaf`` keeping imports tidy.

    * ``from django.x import old`` (no alias): rename the import alias *and* the reference;
      when ``new`` is already imported from the same module, drop ``old`` instead.
    * ``from django.x import old as alias``: only the import line changes (the alias is kept).
    * ``module.old`` attribute access: rename the attribute only.
    """
    resolution = ctx.resolve(node)
    if resolution is None:
        return None
    binding = resolution.binding
    if isinstance(node, ast.Name):
        if binding.kind != "from-import" or binding.attr != old_leaf:
            return None
        span = ctx.span(node)
        if binding.name != old_leaf:  # aliased: `ugettext as _` -> `gettext as _`
            import_stmt = binding.node
            alias = (
                next((a for a in getattr(import_stmt, "names", []) if a.name == old_leaf), None)
                if isinstance(import_stmt, ast.ImportFrom)
                else None
            )
            if alias is None:
                return Suggestion(
                    message,
                    (),
                    "expr",
                    (),
                    (ImportFix(binding, binding.name, "rename", new_attr=new_leaf),),
                )
            alias_span = ctx.span(alias)
            return Suggestion(
                message,
                (
                    Edit(
                        alias_span.start.offset,
                        alias_span.end.offset,
                        f"{new_leaf} as {alias.asname}",
                    ),
                ),
                "expr",
                (),
                (),
                display=f"{new_leaf} as {alias.asname}",
            )
        existing = ctx.resolver.lookup(node, new_leaf)
        if (
            existing is not None
            and existing.kind == "from-import"
            and existing.attr == new_leaf
            and existing.module == binding.module
        ):
            return Suggestion(
                message,
                (Edit(span.start.offset, span.end.offset, new_leaf),),
                "expr",
                (),
                (ImportFix(binding, binding.name, "remove"),),
            )
        return Suggestion(
            message,
            (Edit(span.start.offset, span.end.offset, new_leaf),),
            "expr",
            (),
            (ImportFix(binding, binding.name, "rename", new_attr=new_leaf),),
        )
    if isinstance(node, ast.Attribute):
        span = ctx.span(node)
        return Suggestion(
            message,
            (Edit(span.end.offset - len(old_leaf), span.end.offset, new_leaf),),
            "expr",
            (),
            (),
            display=f"{ctx.segment(node.value)}.{new_leaf}",
        )
    return None


def rewrite_reference(
    ctx: FileContext,
    node: ast.AST,
    *,
    old_path: str,
    target: str,
    rewritten: Sequence[ast.AST],
    message: str,
) -> Suggestion | None:
    """Rewrite one reference of ``old_path`` to ``target`` with import maintenance.

    Uses the suggestion SDK; when the SDK cannot plan the rewrite (an attribute chain rooted at a
    from-import alias, e.g. ``timezone.utc`` through ``from django.utils import timezone``), the
    whole chain is replaced by the qualified target spelling and the module import is planned
    separately.
    """
    suggestion = sugg.rewrite_symbol(
        ctx, node, old_path=old_path, target=target, rewritten=rewritten, message=message
    )
    if suggestion is not None:
        return suggestion
    span = ctx.span(node)
    plan = sugg.plan_new_symbol(ctx, target, at=node)
    if plan is None:
        # The module root is bound by a from-import (`from datetime import datetime`): extend it
        # with the target leaf (`from datetime import UTC`) when that name is still free.
        target_module, _, leaf = target.rpartition(".")
        root = target_module.split(".", 1)[0]
        root_binding = ctx.resolver.lookup(node, root)
        if (
            root_binding is not None
            and root_binding.kind == "from-import"
            and root_binding.module == target_module
            and ctx.resolver.lookup(node, leaf) is None
            and isinstance(root_binding.node, ast.ImportFrom)
        ):
            stmt = root_binding.node
            last = stmt.names[-1]
            end = ctx.span(last).end.offset
            resolution = ctx.resolve(node)
            fixes = (
                (ImportFix(resolution.binding, resolution.binding.name, "remove"),)
                if resolution is not None and resolution.binding.is_import
                else ()
            )
            return Suggestion(
                message,
                (Edit(span.start.offset, span.end.offset, leaf), Edit(end, end, f", {leaf}")),
                "expr",
                (),
                fixes,
            )
        return None
    return Suggestion(
        message,
        (Edit(span.start.offset, span.end.offset, plan.spelling),),
        "expr",
        (),
        tuple(plan.import_fixes),
    )


# ----------------------------------------------------------------------------------------
# Edit planning
# ----------------------------------------------------------------------------------------


def rename_keyword(kw: ast.keyword, ctx: FileContext, new_name: str) -> Edit:
    span = ctx.span(kw)
    return Edit(span.start.offset, span.start.offset + len(kw.arg or ""), new_name)


def remove_keyword(ctx: FileContext, kw: ast.keyword) -> tuple[Edit, ...]:
    """Edits deleting the keyword argument ``kw`` together with its separating comma."""
    span = ctx.span(kw)
    start, end = span.start.offset, span.end.offset
    after = ctx.source[end:]
    stripped_after = after.lstrip()
    if stripped_after.startswith(","):
        # `..., kw=value, next=...` -> drop the keyword, the comma that follows it, and the
        # whitespace after that comma
        before = ctx.source[:start]
        after_comma = stripped_after[1:]
        return (
            Edit(
                len(before.rstrip()),
                end
                + (len(after) - len(stripped_after))
                + 1
                + (len(after_comma) - len(after_comma.lstrip())),
                "",
            ),
        )
    before = ctx.source[:start].rstrip()
    if before.endswith(","):
        return (Edit(len(before) - 1, end, ""),)
    return (Edit(start, end, ""),)


def statement_line_span(ctx: FileContext, stmt: ast.stmt) -> tuple[int, int] | None:
    """``(start, end)`` covering the whole lines of a statement that sits alone on its line(s)."""
    span = ctx.span(stmt)
    line_start = ctx.smap.line_span(span.start.line)[0]
    _, line_end = ctx.smap.line_span(span.end.line)
    before = ctx.source[line_start : span.start.offset]
    after = ctx.source[span.end.offset : line_end]
    if before.strip() or after.strip():
        return None
    return line_start, line_end


def positional_to_keywords(
    ctx: FileContext, call: ast.Call, names: Sequence[str]
) -> tuple[Edit, ...] | None:
    """Edits turning the positional arguments of ``call`` into ``name=`` keywords.

    Returns ``None`` when any positional argument is starred or there are more positional
    arguments than ``names`` (the call cannot be rewritten mechanically).
    """
    if any(isinstance(a, ast.Starred) for a in call.args) or len(call.args) > len(names):
        return None
    edits: list[Edit] = []
    for arg, name in zip(call.args, names, strict=False):
        start = ctx.span(arg).start.offset
        edits.append(Edit(start, start, f"{name}="))
    return tuple(edits)


def assignment_target_name(stmt: ast.AST) -> str | None:
    """The single ``Name`` target of a plain assignment statement, if any."""
    if (
        isinstance(stmt, ast.Assign)
        and len(stmt.targets) == 1
        and isinstance(stmt.targets[0], ast.Name)
    ):
        return stmt.targets[0].id
    if (
        isinstance(stmt, ast.AnnAssign)
        and isinstance(stmt.target, ast.Name)
        and stmt.value is not None
    ):
        return stmt.target.id
    return None


def constant_string(node: ast.AST) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


__all__ = [
    "FileContext",
    "Tri",
    "assignment_target_name",
    "constant_string",
    "django_call",
    "is_settings_file",
    "local_spelling",
    "positional_to_keywords",
    "remove_keyword",
    "rename_django_symbol",
    "rename_keyword",
    "resolves_django",
    "statement_line_span",
]
