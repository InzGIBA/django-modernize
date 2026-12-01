"""URL declaration rules: ``django.conf.urls.url`` (removed in 4.0) and regex-free ``re_path`` patterns."""

from __future__ import annotations

import ast

from python_modernize.engine.context import Tri
from python_modernize.engine.rule import Edit, Rule, Suggestion, rule

_REGEX_META = set("^$()[]{}+*?|\\")


def _pattern(node: ast.AST | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _is_regex(node: ast.AST | None) -> bool:
    """``True`` when the pattern needs a regular expression (or is not a known string).

    The ``^`` / ``$`` anchors every ``url()`` / ``re_path()`` pattern carries do not count:
    they are exactly what ``path()`` drops.
    """
    pattern = _pattern(node)
    if pattern is None:
        return True
    return any(ch in _REGEX_META for ch in _strip_anchors(pattern))


def _strip_anchors(pattern: str) -> str:
    if pattern.startswith("^"):
        pattern = pattern[1:]
    if pattern.endswith("$") and not pattern.endswith("\\$"):
        pattern = pattern[:-1]
    return pattern


@rule
class DjangoConfUrlsUrl(Rule):
    """``from django.conf.urls import url`` -> ``from django.urls import path`` / ``re_path`` (removed in 4.0)."""

    id = "django-conf-urls-url"
    roots = (ast.ImportFrom,)
    needles = ("django.conf.urls",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.ImportFrom) or node.module != "django.conf.urls":
            return
        alias = next((a for a in node.names if a.name == "url"), None)
        if alias is None:
            return
        calls = [
            c
            for c in ast.walk(ctx.tree.tree)
            if isinstance(c, ast.Call)
            and ctx.resolves_to(c.func, "django.conf.urls.url") is Tri.YES
        ]
        plain = [c for c in calls if c.args and not _is_regex(c.args[0])]
        has_regex = len(plain) != len(calls)
        # `path()` is only correct when *every* `url()` pattern is regex-free; otherwise the import
        # becomes `re_path` (a drop-in replacement) and the regex-free calls use `path()` when it is
        # already in scope.
        target = "re_path" if has_regex else "path"
        stmt_span = ctx.span(node)
        module_text = ctx.segment(node)
        module_offset = module_text.find("django.conf.urls")
        if module_offset < 0:
            return
        module_start = stmt_span.start.offset + module_offset
        alias_span = ctx.span(alias)
        alias_text = f"{target} as {alias.asname}" if alias.asname else target
        edits = (
            Edit(module_start, module_start + len("django.conf.urls"), "django.urls"),
            Edit(alias_span.start.offset, alias_span.end.offset, alias_text),
        )
        builder = ctx.emit(
            self,
            node,
            span=alias_span,
            suggestion=Suggestion(
                f"import `{target}` from `django.urls` (`django.conf.urls.url` was removed in Django 4.0)",
                edits,
                "expr",
                (),
                (),
                display=f"from django.urls import {alias_text}",
            ),
        )
        if has_regex and plain:
            builder.check(
                "`path()` fits the regex-free pattern(s) at line "
                + ", ".join(str(ctx.span(c).start.line) for c in plain[:5])
                + " (import it from `django.urls`); `re_path()` keeps the regular expressions",
                verified_by="reading",
            )
        for call in calls:
            if alias.asname:
                continue  # the alias keeps its name; only the import line changes
            fspan = ctx.span(call.func)
            call_target = target
            pattern_text = ctx.segment(call.args[0]) if call.args else ""
            call_edits = [Edit(fspan.start.offset, fspan.end.offset, call_target)]
            if call in plain and has_regex and self._path_in_scope(ctx, call):
                call_target = "path"
                call_edits[0] = Edit(fspan.start.offset, fspan.end.offset, "path")
            if call_target == "path" and call.args:
                # `path()` takes the plain route: drop the `^` / `$` anchors and the raw prefix.
                pattern_text = '"' + _strip_anchors(_pattern(call.args[0]) or "") + '"'
                arg_span = ctx.span(call.args[0])
                call_edits.append(Edit(arg_span.start.offset, arg_span.end.offset, pattern_text))
            ctx.emit(
                self,
                call,
                span=fspan,
                suggestion=Suggestion(
                    f"use `{call_target}()` (`django.conf.urls.url` was removed in Django 4.0)",
                    tuple(call_edits),
                    "expr",
                    (),
                    (),
                    display=f"{call_target}({pattern_text})",
                ),
            )

    @staticmethod
    def _path_in_scope(ctx, call: ast.Call) -> bool:
        binding = ctx.resolver.lookup(call, "path")
        return (
            binding is not None
            and binding.kind == "from-import"
            and binding.attr == "path"
            and binding.module in ("django.urls", "django.conf.urls")
        )


@rule
class DjangoRePathToPath(Rule):
    """``re_path("^items/$", view)`` -> ``path("items/", view)``: anchor-only patterns need no regex."""

    id = "django-re-path-to-path"
    roots = (ast.Call,)
    needles = ("re_path",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.Call) or not node.args:
            return
        if (
            ctx.resolves_to(node.func, "django.urls.re_path", "django.conf.urls.re_path")
            is not Tri.YES
        ):
            return
        pattern = _pattern(node.args[0])
        if pattern is None or _is_regex(node.args[0]):
            return
        stripped = _strip_anchors(pattern)
        if stripped == pattern:
            return  # nothing to simplify
        arg_span = ctx.span(node.args[0])
        fspan = ctx.span(node.func)
        ctx.emit(
            self,
            node,
            span=fspan,
            suggestion=Suggestion(
                "use `path()` and drop the `^` / `$` anchors (the pattern has no regex metacharacters)",
                (
                    Edit(fspan.start.offset, fspan.end.offset, "path"),
                    Edit(arg_span.start.offset, arg_span.end.offset, f'"{stripped}"'),
                ),
                "expr",
                (),
                (),
                display=f'path("{stripped}", ...)',
            ),
        )
