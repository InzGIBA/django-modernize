"""``django.http`` rules: ``HttpRequest.is_ajax()`` was removed in Django 4.0."""

from __future__ import annotations

import ast

from python_modernize.engine.context import Tri
from python_modernize.engine.rule import Edit, Rule, Suggestion, rule

_JSON = 'accepts("application/json")'
_REQUEST_NAMES = ("request", "req", "self", "http_request")


@rule
class DjangoIsAjax(Rule):
    """``request.is_ajax()`` -> ``request.accepts("application/json")`` (removed in 4.0)."""

    id = "django-is-ajax"
    roots = (ast.Call,)
    needles = ("is_ajax",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            return
        if node.func.attr != "is_ajax" or node.args or node.keywords:
            return
        # `request` is a plain view parameter (it never resolves to the class), so the receiver
        # is accepted by its conventional name; anything else must resolve to the HttpRequest class.
        receiver = node.func.value
        proven = isinstance(receiver, ast.Name) and receiver.id in _REQUEST_NAMES
        if (
            not proven
            and ctx.resolves_to(
                receiver, "django.http.request.HttpRequest", "django.http.HttpRequest"
            )
            is not Tri.YES
        ):
            return
        span = ctx.span(node)
        attr_span = ctx.span(node.func)
        ctx.emit(
            self,
            node,
            span=attr_span,
            suggestion=Suggestion(
                'use `accepts("application/json")` (`is_ajax()` was removed in Django 4.0)',
                (Edit(attr_span.end.offset - len("is_ajax"), span.end.offset, _JSON),),
                "expr",
                (),
                (),
                display=f"{ctx.segment(receiver)}.{_JSON}",
            ),
        )
