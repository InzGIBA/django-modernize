"""Template-track rules (``track = "template"``): removed template tags and filters."""

from __future__ import annotations

from python_modernize.engine.rule import Edit, Suggestion
from python_modernize.engine.template import (
    FilterUse,
    TemplateContext,
    TemplateRule,
    TemplateToken,
    matching_end_tag,
    template_rule,
)


def _replace_tag(ctx: TemplateContext, tag: TemplateToken, inner: str) -> Edit:
    """Rewrite the inside of ``{% ... %}`` keeping Django's `{% tag args %}` spacing."""
    return Edit(tag.inner_start, tag.inner_end, f" {inner} ")


@template_rule
class DjangoIfequal(TemplateRule):
    """``{% ifequal a b %}`` -> ``{% if a == b %}`` and its ``{% endifequal %}`` -> ``{% endif %}`` (removed in 4.0)."""

    id = "django-ifequal"
    tags = ("ifequal",)
    needles = ("ifequal",)

    def match_tag(self, ctx: TemplateContext, tag: TemplateToken) -> None:
        if len(tag.args) != 2:
            ctx.reject(tag, "`ifequal` needs exactly two operands")
            return
        end = matching_end_tag(ctx.tokens, tag)
        if end is None:
            ctx.reject(tag, "no matching `{% endifequal %}` in this template")
            return
        left, right = tag.args
        ctx.emit(
            self,
            tag,
            suggestion=Suggestion(
                "`{% ifequal %}` was removed in Django 4.0: use `{% if a == b %}`",
                (
                    _replace_tag(ctx, tag, f"if {left} == {right}"),
                    _replace_tag(ctx, end, "endif"),
                ),
                "expr",
                (),
                (),
                display=f"{{% if {left} == {right} %}}",
            ),
        )


@template_rule
class DjangoIfnotequal(TemplateRule):
    """``{% ifnotequal a b %}`` -> ``{% if a != b %}`` and ``{% endifnotequal %}`` -> ``{% endif %}`` (removed in 4.0)."""

    id = "django-ifnotequal"
    tags = ("ifnotequal",)
    needles = ("ifnotequal",)

    def match_tag(self, ctx: TemplateContext, tag: TemplateToken) -> None:
        if len(tag.args) != 2:
            ctx.reject(tag, "`ifnotequal` needs exactly two operands")
            return
        end = matching_end_tag(ctx.tokens, tag)
        if end is None:
            ctx.reject(tag, "no matching `{% endifnotequal %}` in this template")
            return
        left, right = tag.args
        ctx.emit(
            self,
            tag,
            suggestion=Suggestion(
                "`{% ifnotequal %}` was removed in Django 4.0: use `{% if a != b %}`",
                (
                    _replace_tag(ctx, tag, f"if {left} != {right}"),
                    _replace_tag(ctx, end, "endif"),
                ),
                "expr",
                (),
                (),
                display=f"{{% if {left} != {right} %}}",
            ),
        )


@template_rule
class DjangoLengthIs(TemplateRule):
    """``{{ value|length_is:"4" }}`` -> ``{% if value|length == 4 %}`` (deprecated 4.2, removed 5.1)."""

    id = "django-length-is"
    filters = ("length_is",)
    needles = ("length_is",)

    def match_filter(self, ctx: TemplateContext, use: FilterUse) -> None:
        arg = use.arg or "N"
        ctx.emit(self, use).check(
            f"the `length_is` filter was removed in Django 5.1: use `{{% if value|length == {arg} %}}` instead",
            verified_by="reading",
        )


@template_rule
class DjangoLogoutGet(TemplateRule):
    """``<a href="{% url 'logout' %}">`` -> POST form (GET logout was removed in 5.0)."""

    id = "django-logout-get"
    tags = ("url",)
    needles = ("logout",)

    def match_tag(self, ctx: TemplateContext, tag: TemplateToken) -> None:
        if not any(arg.strip("\"'") == "logout" for arg in tag.args):
            return
        line = ctx.line_of(tag)
        line_text = ctx.smap.line_text(line)
        if "action=" in line_text:
            return  # already a POST form target
        ctx.emit(self, tag).check(
            'logging out via GET was removed in Django 5.0: submit a `<form method="post" action="{% url \'logout\' %}">{% csrf_token %}</form>`',
            verified_by="reading",
        )


@template_rule
class DjangoLoadStaticfiles(TemplateRule):
    """``{% load staticfiles %}`` -> ``{% load static %}`` (the `staticfiles` library was removed in 3.1)."""

    id = "django-load-staticfiles"
    tags = ("load",)
    needles = ("staticfiles",)

    def match_tag(self, ctx: TemplateContext, tag: TemplateToken) -> None:
        if "staticfiles" not in tag.args:
            return
        libraries = ["static" if lib == "staticfiles" else lib for lib in tag.args]
        deduped = list(dict.fromkeys(libraries))
        inner = "load " + " ".join(deduped)
        ctx.emit(
            self,
            tag,
            suggestion=Suggestion(
                "the `staticfiles` template library was removed in Django 3.1: `{% load static %}`",
                (_replace_tag(ctx, tag, inner),),
                "expr",
                (),
                (),
                display=f"{{% {inner} %}}",
            ),
        )
