"""``settings.py`` rules: removed / transitional settings, removed imports, renamed test assertions."""

from __future__ import annotations

import ast
from typing import ClassVar

from python_modernize.engine.context import Tri
from python_modernize.engine.rule import Edit, ImportFix, Rule, Suggestion, rule
from python_modernize.engine.scopes import Binding
from python_modernize.engine.version import Version

from django_modernize.rules._util import (
    assignment_target_name,
    constant_string,
    django_call,
    is_settings_file,
    remove_keyword,
    statement_line_span,
)


def _v(text: str) -> Version:
    return Version(tuple(int(p) for p in text.split(".")))


# ----------------------------------------------------------------------------------------
# Settings
# ----------------------------------------------------------------------------------------

# setting -> (first Django version that deprecates / removes it, handler name)
_REMOVE = {
    "USE_L10N": _v("4.0"),  # deprecated 4.0 (default True), removed 5.0
    "USE_DEPRECATED_PYTZ": _v("4.0"),
    "CSRF_COOKIE_MASKED": _v("4.1"),
    "DEFAULT_HASHING_ALGORITHM": _v("3.2"),
    "SERIALIZE": _v("4.0"),
}
_STORAGES = {"DEFAULT_FILE_STORAGE": "default", "STATICFILES_STORAGE": "staticfiles"}
_REMOVED_HASHERS = {
    "django.contrib.auth.hashers.SHA1PasswordHasher": _v("4.2"),
    "django.contrib.auth.hashers.UnsaltedSHA1PasswordHasher": _v("4.2"),
    "django.contrib.auth.hashers.UnsaltedMD5PasswordHasher": _v("4.2"),
    "django.contrib.auth.hashers.CryptPasswordHasher": _v("4.1"),
}
_EMAIL_SETTINGS = {
    "EMAIL_BACKEND",
    "EMAIL_FILE_PATH",
    "EMAIL_HOST",
    "EMAIL_HOST_PASSWORD",
    "EMAIL_HOST_USER",
    "EMAIL_PORT",
    "EMAIL_USE_TLS",
    "EMAIL_USE_SSL",
    "EMAIL_SSL_CERTFILE",
    "EMAIL_SSL_KEYFILE",
    "EMAIL_TIMEOUT",
}


@rule
class DjangoRemovedSettings(Rule):
    """Settings removed or superseded between 3.2 and 6.1 (per-setting version gates inside)."""

    id = "django-removed-settings"
    roots = (ast.Assign, ast.AnnAssign)
    needles = ()

    @classmethod
    def prefilter(cls, source: str) -> bool:
        return any(
            name in source
            for name in (
                *_REMOVE,
                *_STORAGES,
                "USE_TZ",
                "ADMINS",
                "MANAGERS",
                "EMAIL_",
                "PASSWORD_HASHERS",
                "SESSION_SERIALIZER",
                "FORM_RENDERER",
                "FORMS_URLFIELD_ASSUME_HTTPS",
                "PASSWORD_RESET_TIMEOUT_DAYS",
            )
        )

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not is_settings_file(ctx):
            return
        name = assignment_target_name(node)
        if name is None:
            return
        version = ctx.version("django")
        value = getattr(node, "value", None)

        def applies(since: Version) -> bool:
            return version is None or version >= since

        if name in _REMOVE and applies(_REMOVE[name]):
            if name == "USE_L10N" and not _is_true(value):
                ctx.emit(self, node, span=ctx.span(_target(node))).check(
                    "`USE_L10N` was removed in Django 5.0 (localization is always on); drop the setting and localize values explicitly where needed",
                    verified_by="reading",
                )
                return
            self._remove(ctx, node, f"`{name}` was removed in Django 5.0")
        elif name == "PASSWORD_RESET_TIMEOUT_DAYS" and applies(_v("4.0")):
            self._password_timeout(ctx, node, value)
        elif name == "FORMS_URLFIELD_ASSUME_HTTPS" and applies(_v("5.0")):
            builder = self._remove(
                ctx,
                node,
                "`FORMS_URLFIELD_ASSUME_HTTPS` is a transitional setting removed in Django 6.0 (`URLField` assumes `https` by default)",
            )
            if builder is not None:
                builder.check(
                    "verify the project is on Django >= 6.0 (before that, removing the setting restores the `http` default scheme)",
                    verified_by="reading",
                )
        elif name == "FORM_RENDERER" and applies(_v("5.0")):
            text = constant_string(value) if value is not None else None
            if text and text.endswith("DivFormRenderer"):
                self._remove(
                    ctx,
                    node,
                    f"`{text}` was removed in Django 6.0 (`<div>` rendering is the default since 5.0)",
                )
        elif name in _STORAGES and applies(_v("4.2")):
            backend = constant_string(value) if value is not None else None
            ctx.emit(self, node, span=ctx.span(_target(node))).check(
                f'`{name}` was removed in Django 5.1: declare `STORAGES = {{"{_STORAGES[name]}": {{"BACKEND": {backend or "..."}}}}}` (or merge the key into the existing `STORAGES`)',
                verified_by="build",
            )
        elif name == "USE_TZ":
            if _is_true(value) and applies(_v("5.0")):
                self._remove(ctx, node, "`USE_TZ = True` is the default since Django 5.0")
            elif value is not None and not _is_true(value) and applies(_v("4.0")):
                ctx.emit(self, node, span=ctx.span(_target(node))).check(
                    "`USE_TZ` defaults to `True` since Django 5.0: `False` keeps naive datetimes and is no longer recommended; migrate aware datetimes and drop the setting",
                    verified_by="reading",
                )
        elif name in ("ADMINS", "MANAGERS") and applies(_v("6.0")):
            self._admin_emails(ctx, node, name, value)
        elif name in _EMAIL_SETTINGS and applies(_v("6.1")):
            ctx.emit(self, node, span=ctx.span(_target(node))).check(
                f'`{name}` is deprecated in favour of `MAILERS` (removed in Django 2028): move it into `MAILERS = {{"default": {{"BACKEND": ..., "OPTIONS": {{...}}}}}}` and pass `using=` instead of `connection=`',
                verified_by="reading",
            )
        elif name == "PASSWORD_HASHERS" and isinstance(value, (ast.List, ast.Tuple)):
            self._hashers(ctx, node, value, applies)
        elif name == "SESSION_SERIALIZER" and applies(_v("4.1")):
            text = constant_string(value)
            if text and text.endswith("PickleSerializer"):
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(value),
                    suggestion=Suggestion(
                        "`PickleSerializer` was removed in Django 5.0 (remote code execution risk): use `JSONSerializer`",
                        (
                            Edit(
                                ctx.span(value).start.offset,
                                ctx.span(value).end.offset,
                                '"django.contrib.sessions.serializers.JSONSerializer"',
                            ),
                        ),
                        "expr",
                        (),
                        (),
                    ),
                )

    def _remove(self, ctx, node: ast.AST, message: str):
        lines = statement_line_span(ctx, node)  # type: ignore[arg-type]
        builder = ctx.emit(self, node, span=ctx.span(_target(node)))
        if lines is not None:
            builder.suggestion = Suggestion(
                message, (Edit(lines[0], lines[1], ""),), "stmts", (), ()
            )
        else:
            builder.message(message).check(
                "remove the assignment (it shares its line with another statement)",
                verified_by="reading",
            )
        return builder

    def _password_timeout(self, ctx, node, value) -> None:
        target = _target(node)
        if (
            isinstance(value, ast.Constant)
            and isinstance(value.value, int)
            and not isinstance(value.value, bool)
        ):
            replacement = (
                f"PASSWORD_RESET_TIMEOUT = {value.value} * 60 * 60 * 24  # {value.value} day(s)\n"
            )
            lines = statement_line_span(ctx, node)  # type: ignore[arg-type]
            if lines is not None:
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(target),
                    suggestion=Suggestion(
                        "`PASSWORD_RESET_TIMEOUT_DAYS` was removed in Django 4.0: use `PASSWORD_RESET_TIMEOUT` (seconds)",
                        (Edit(lines[0], lines[1], replacement),),
                        "stmts",
                        (),
                        (),
                        display=replacement,
                    ),
                )
                return
        ctx.emit(self, node, span=ctx.span(target)).check(
            "`PASSWORD_RESET_TIMEOUT_DAYS` was removed in Django 4.0: use `PASSWORD_RESET_TIMEOUT = <days> * 60 * 60 * 24`",
            verified_by="reading",
        )

    def _admin_emails(self, ctx, node, name: str, value) -> None:
        target = _target(node)
        if not isinstance(value, (ast.List, ast.Tuple)):
            return
        pairs: list[tuple[str, str]] = []
        for elt in value.elts:
            if (
                isinstance(elt, (ast.Tuple, ast.List))
                and len(elt.elts) == 2
                and constant_string(elt.elts[0]) is not None
                and constant_string(elt.elts[1]) is not None
            ):
                pairs.append((constant_string(elt.elts[0]), constant_string(elt.elts[1])))  # type: ignore[arg-type]
            elif constant_string(elt) is not None:
                continue  # already an email string
            else:
                ctx.emit(self, node, span=ctx.span(elt)).check(
                    f'`{name}` entries as `(name, address)` tuples are deprecated (removed in Django 2028): use `"Name <address>"` strings or `email.utils.formataddr()`',
                    verified_by="reading",
                )
                return
        if not pairs:
            return
        rendered = ", ".join(f'"{n} <{a}>"' for n, a in pairs)
        ctx.emit(self, node, span=ctx.span(target)).check(
            f"`{name}` entries as `(name, address)` tuples are deprecated (removed in Django 2028): use `{rendered}`",
            verified_by="reading",
        )

    def _hashers(self, ctx, node, value, applies) -> None:
        for elt in value.elts:
            text = constant_string(elt)
            if text is None or text not in _REMOVED_HASHERS or not applies(_REMOVED_HASHERS[text]):
                continue
            ctx.emit(self, node, span=ctx.span(elt)).check(
                f"`{text.rsplit('.', 1)[-1]}` was removed in Django 5.1 (deprecated since 4.2): remove it from `PASSWORD_HASHERS` and let the remaining hashers upgrade passwords on login",
                verified_by="reading",
            )


def _is_true(value: ast.AST | None) -> bool:
    return isinstance(value, ast.Constant) and value.value is True


# ----------------------------------------------------------------------------------------
# Removed / renamed imports
# ----------------------------------------------------------------------------------------

# module -> {name: (first Django version, replacement or None)}
_REMOVED_IMPORTS: dict[str, dict[str, tuple[Version, str | None]]] = {
    "django.utils.http": {
        "urlquote": (_v("4.0"), "urllib.parse.quote"),
        "urlquote_plus": (_v("4.0"), "urllib.parse.quote_plus"),
        "urlunquote": (_v("4.0"), "urllib.parse.unquote"),
        "urlunquote_plus": (_v("4.0"), "urllib.parse.unquote_plus"),
        "is_safe_url": (_v("4.0"), "django.utils.http.url_has_allowed_host_and_scheme"),
    },
    "django.utils.text": {"unescape_entities": (_v("4.0"), "html.unescape")},
    "django.db.models.query_utils": {
        "InvalidQuery": (_v("4.0"), "django.core.exceptions.FieldError")
    },
    "django.contrib.postgres.fields": {
        "JSONField": (_v("4.0"), "django.db.models.JSONField"),
        "CICharField": (_v("4.2"), "models.CharField(db_collation=...)"),
        "CIEmailField": (_v("4.2"), "models.EmailField(db_collation=...)"),
        "CITextField": (_v("4.2"), "models.TextField(db_collation=...)"),
        "CIText": (_v("4.2"), None),
    },
    "django.contrib.postgres.forms": {"JSONField": (_v("4.0"), "django.forms.JSONField")},
    "django.contrib.postgres.fields.jsonb": {
        "KeyTransform": (_v("4.0"), "django.db.models.fields.json.KeyTransform"),
        "KeyTextTransform": (_v("4.0"), "django.db.models.fields.json.KeyTextTransform"),
    },
    "django.contrib.gis.admin": {
        "GeoModelAdmin": (_v("4.0"), "django.contrib.gis.admin.GISModelAdmin"),
        "OSMGeoAdmin": (_v("4.0"), "django.contrib.gis.admin.GISModelAdmin"),
    },
    "django.contrib.sitemaps": {
        "ping_google": (_v("4.0"), "the `ping_google` management command"),
        "SitemapNotFound": (_v("4.0"), None),
    },
    "django.contrib.auth.hashers": {
        "CryptPasswordHasher": (_v("4.1"), None),
        "SHA1PasswordHasher": (_v("4.2"), None),
        "UnsaltedSHA1PasswordHasher": (_v("4.2"), None),
        "UnsaltedMD5PasswordHasher": (_v("4.2"), None),
    },
    "django.contrib.sessions.serializers": {"PickleSerializer": (_v("4.1"), "JSONSerializer")},
    "django.core.files.storage": {
        "get_storage_class": (_v("4.2"), "django.core.files.storage.storages")
    },
    "django.utils.itercompat": {"is_iterable": (_v("5.1"), "collections.abc.Iterable")},
    "django.db.models.enums": {"ChoicesMeta": (_v("5.0"), "ChoicesType")},
    "django.core.mail": {
        "SafeMIMEText": (_v("6.0"), "email.message.EmailMessage"),
        "SafeMIMEMultipart": (_v("6.0"), "email.message.EmailMessage"),
        "BadHeaderError": (_v("6.0"), "ValueError"),
    },
    "django.contrib.postgres.aggregates": {
        "BitAnd": (_v("6.1"), "django.db.models.BitAnd"),
        "BitOr": (_v("6.1"), "django.db.models.BitOr"),
        "BitXor": (_v("6.1"), "django.db.models.BitXor"),
        "StringAgg": (_v("6.0"), "django.db.models.StringAgg"),
    },
}
# (module, old name) pairs whose replacement lives in the *same* module: a pure import rename.
_SAME_MODULE_RENAMES = {
    ("django.db.models.enums", "ChoicesMeta"),
    ("django.contrib.sessions.serializers", "PickleSerializer"),
}
_REMOVED_MODULES = {
    "django.utils.baseconv": _v("4.0"),
    "django.utils.datetime_safe": _v("4.0"),
    "django.utils.itercompat": _v("5.1"),
}


@rule
class DjangoRemovedImports(Rule):
    """Names and modules removed from the ``django`` namespace between 4.0 and 6.1."""

    id = "django-removed-imports"
    roots = (ast.ImportFrom, ast.Import)
    needles = ("django",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        version = ctx.version("django")

        def applies(since: Version) -> bool:
            return version is None or version >= since

        if isinstance(node, ast.Import):
            for alias in node.names:
                for module, since in _REMOVED_MODULES.items():
                    if alias.name == module and applies(since):
                        ctx.emit(self, node, span=ctx.span(alias)).check(
                            f"`{module}` was removed in Django 5.0 (deprecated since 4.0); use the standard library",
                            verified_by="reading",
                        )
            return
        module = node.module or ""
        if module in _REMOVED_MODULES and applies(_REMOVED_MODULES[module]):
            ctx.emit(self, node).check(
                f"`{module}` was removed in Django 5.0: use the standard library (`baseconv` -> `int(..., base)`; `datetime_safe` -> `datetime`)",
                verified_by="reading",
            )
        table = _REMOVED_IMPORTS.get(module, {})
        for alias in node.names:
            # `from django.utils.itercompat import is_iterable` (module table) or
            # `from django.utils import baseconv` (the alias *is* the removed module)
            entry = table.get(alias.name)
            if entry is None and f"{module}.{alias.name}" in _REMOVED_MODULES:
                entry = (_REMOVED_MODULES[f"{module}.{alias.name}"], None)
            if entry is None or not applies(entry[0]):
                continue
            _since, replacement = entry
            if (module, alias.name) in _SAME_MODULE_RENAMES:
                # same-module rename (`ChoicesMeta` -> `ChoicesType`, `PickleSerializer` -> `JSONSerializer`)
                binding = Binding(
                    alias.asname or alias.name, "from-import", module, alias.name, node.level, node
                )
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(alias),
                    suggestion=Suggestion(
                        f"use `{replacement}` (`{alias.name}` was removed)",
                        (),
                        "expr",
                        (),
                        (ImportFix(binding, binding.name, "rename", new_attr=replacement),),
                    ),
                )
                continue
            ctx.emit(self, node, span=ctx.span(alias)).check(
                f"`{module}.{alias.name}` was removed: use {replacement}"
                if replacement
                else f"`{module}.{alias.name}` was removed without a direct replacement",
                verified_by="reading",
            )


def _target(node: ast.AST) -> ast.AST:
    if isinstance(node, ast.Assign):
        return node.targets[0]
    if isinstance(node, ast.AnnAssign):
        return node.target
    return node


# ----------------------------------------------------------------------------------------
# Other Python-level idioms
# ----------------------------------------------------------------------------------------


@rule
class DjangoAssertNames(Rule):
    """``assertFormsetError`` -> ``assertFormSetError``; ``assertQuerysetEqual`` -> ``assertQuerySetEqual`` (removed in 5.1)."""

    id = "django-assert-names"
    roots = (ast.Attribute,)
    any_needles = ("assertFormsetError", "assertQuerysetEqual")
    _MAP: ClassVar[dict[str, str]] = {
        "assertFormsetError": "assertFormSetError",
        "assertQuerysetEqual": "assertQuerySetEqual",
    }

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        new = self._MAP.get(node.attr)
        if new is None:
            return
        parent = ctx.tree.parent(node)
        if isinstance(parent, ast.Attribute):
            return
        span = ctx.span(node)
        ctx.emit(
            self,
            node,
            span=span,
            suggestion=Suggestion(
                f"use `{new}()` (the old spelling was removed in Django 5.1)",
                (Edit(span.end.offset - len(node.attr), span.end.offset, new),),
                "expr",
                (),
                (),
                display=f"{ctx.segment(node.value)}.{new}",
            ),
        )


@rule
class DjangoMakeRandomPassword(Rule):
    """``User.objects.make_random_password()`` was removed in 5.1 (deprecated 4.2)."""

    id = "django-make-random-password"
    roots = (ast.Attribute,)
    needles = ("make_random_password",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if node.attr != "make_random_password":
            return
        ctx.emit(self, node, span=ctx.span(node)).check(
            "`make_random_password()` was removed in Django 5.1: use `django.utils.crypto.get_random_string(length, allowed_chars)` or `secrets.token_urlsafe()`",
            verified_by="reading",
        )


@rule
class DjangoLogDeletion(Rule):
    """``ModelAdmin.log_deletion(self, request, obj, object_id)`` -> ``log_deletions(self, request, queryset)`` (removed in 6.0)."""

    id = "django-log-deletion"
    roots = (ast.FunctionDef,)
    needles = ("log_deletion",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.FunctionDef) or node.name != "log_deletion":
            return
        cls = ctx.tree.parent(node)
        if not isinstance(cls, ast.ClassDef):
            return
        if not any(
            ctx.resolves_to(
                b.func if isinstance(b, ast.Call) else b, "django.contrib.admin.ModelAdmin"
            )
            is Tri.YES
            for b in cls.bases
        ):
            return
        ctx.emit(self, node, span=ctx.span(node)).check(
            "`ModelAdmin.log_deletion()` was removed in Django 6.0: override `log_deletions(self, request, queryset)` (the signature changed: it receives the whole queryset) and loop over `queryset` inside",
            verified_by="reading",
        )


@rule
class DjangoCachedPropertyName(Rule):
    """``cached_property(func, name="x")`` -> ``cached_property(func)`` (the `name` argument was removed in 5.0)."""

    id = "django-cached-property-name"
    roots = (ast.Call,)
    needles = ("cached_property",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        call = django_call(ctx, node, "django.utils.functional.cached_property")
        if call is None:
            return
        parent = ctx.tree.parent(call)
        as_decorator = (
            isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and call in parent.decorator_list
        )
        for kw in call.keywords:
            if kw.arg == "name":
                if as_decorator and not call.args and len(call.keywords) == 1:
                    edits = (
                        Edit(
                            ctx.span(call).start.offset,
                            ctx.span(call).end.offset,
                            ctx.segment(call.func),
                        ),
                    )
                else:
                    edits = remove_keyword(ctx, kw)
                ctx.emit(
                    self,
                    node,
                    span=ctx.span(kw),
                    suggestion=Suggestion(
                        "drop `name=` (the argument was removed in Django 5.0; the function `__name__` is used)",
                        edits,
                        "expr",
                        (),
                        (),
                    ),
                )


@rule
class DjangoGetStorageClass(Rule):
    """``get_storage_class("import.path")()`` -> ``storages[...]`` (deprecated 4.2, removed 5.1)."""

    id = "django-get-storage-class"
    roots = (ast.Call,)
    needles = ("get_storage_class",)

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if django_call(ctx, node, "django.core.files.storage.get_storage_class") is None:
            return
        ctx.emit(self, node, span=ctx.span(node.func)).check(
            "`get_storage_class()` was removed in Django 5.1: configure the backend under `STORAGES` and use `from django.core.files.storage import storages; storages[alias]`",
            verified_by="reading",
        )


@rule
class DjangoMailPositionalArgs(Rule):
    """``send_mail(subject, message, from_email, to, False)`` -> ``fail_silently=False`` (keyword-only since 6.0)."""

    id = "django-mail-positional-args"
    roots = (ast.Call,)
    any_needles = (
        "send_mail",
        "send_mass_mail",
        "mail_admins",
        "mail_managers",
        "get_connection",
        "EmailMessage(",
        "EmailMultiAlternatives(",
    )

    _SPEC: ClassVar[dict[str, tuple[tuple[str, ...], int]]] = {
        "django.core.mail.send_mail": (
            ("fail_silently", "auth_user", "auth_password", "connection"),
            4,
        ),
        "django.core.mail.send_mass_mail": (
            ("fail_silently", "auth_user", "auth_password", "connection"),
            1,
        ),
        "django.core.mail.mail_admins": (
            ("fail_silently", "auth_user", "auth_password", "connection"),
            2,
        ),
        "django.core.mail.mail_managers": (
            ("fail_silently", "auth_user", "auth_password", "connection"),
            2,
        ),
        "django.core.mail.get_connection": (("backend", "fail_silently"), 0),
        "django.core.mail.EmailMessage": (
            ("bcc", "connection", "attachments", "headers", "cc", "reply_to"),
            4,
        ),
        "django.core.mail.EmailMultiAlternatives": (
            ("bcc", "connection", "attachments", "headers", "cc", "reply_to"),
            4,
        ),
    }

    def match(self, ctx, node: ast.AST) -> None:  # type: ignore[override]
        if not isinstance(node, ast.Call):
            return
        resolution = ctx.resolve(node.func)
        if resolution is None:
            return
        spec = self._SPEC.get(resolution.path)
        if spec is None:
            return
        names, allowed = spec
        if len(node.args) <= allowed or any(isinstance(a, ast.Starred) for a in node.args):
            return
        extra = node.args[allowed:]
        if len(extra) > len(names):
            return
        edits = tuple(
            Edit(ctx.span(a).start.offset, ctx.span(a).start.offset, f"{n}=")
            for a, n in zip(extra, names, strict=False)
        )
        ctx.emit(
            self,
            node,
            span=ctx.span(extra[0]),
            suggestion=Suggestion(
                "pass the remaining arguments by keyword (they are keyword-only since Django 6.0)",
                edits,
                "expr",
                (),
                (),
                display=", ".join(
                    f"{n}={ctx.segment(a)}" for a, n in zip(extra, names, strict=False)
                ),
            ),
        )
