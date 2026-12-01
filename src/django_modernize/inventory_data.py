"""Curated release inventory for Django 3.2 – 6.1 (the ``xtask inventory`` data source).

Derived from the primary upstream sources — the official release notes
(``docs.djangoproject.com/en/stable/releases/<version>/``) for 3.2, 4.0, 4.1, 4.2, 5.0, 5.1,
5.2, 6.0 and 6.1 — and the per-version "Python compatibility" tables.  ``uv run xtask inventory
--flavor django`` renders this table deterministically into ``catalog/inventory/*.toml`` and
regenerates the triage ledger.

Record shape: ``(slug, kind, summary, docs, items)`` with ``items = (item_kind, path, signature)``.
Kinds: ``feature`` | ``breaking`` | ``deprecated`` | ``removed`` | ``security`` | ``note``.
"""

NOTES = "https://docs.djangoproject.com/en/stable/releases/{}"
DOCS = "https://docs.djangoproject.com/en/stable/{}/"


def _notes(version: str) -> str:
    return NOTES.format(version)


V: dict[str, list[tuple]] = {}

# --------------------------------------------------------------------------------------
# 3.2 (LTS, Python 3.6 – 3.10): the coverage floor
# --------------------------------------------------------------------------------------
V["3.2"] = [
    (
        "python_support_matrix",
        "note",
        "Python support per Django release: 3.2 (3.6 – 3.10), 4.0 / 4.1 (3.8 – 3.10 / 3.11), 4.2 (3.8 – 3.12), 5.0 (3.10 – 3.12), 5.1 (3.10 – 3.13), 5.2 (3.10 – 3.14), 6.0 (3.12 – 3.14), 6.1 (3.12 – 3.15)",
        DOCS.format("faq/install/#what-python-version-can-i-use-with-django"),
        [("note", "requires-python", "Django>=X.Y <-> Python floor / ceiling")],
    ),
    (
        "default_auto_field",
        "feature",
        "`DEFAULT_AUTO_FIELD` configures the primary-key type of new apps (`AutoField` by default in 3.2; `BigAutoField` from Django 6.0)",
        DOCS.format("ref/settings/#default-auto-field"),
        [("setting", "DEFAULT_AUTO_FIELD", '"django.db.models.AutoField"')],
    ),
    (
        "queryset_alias",
        "feature",
        "`QuerySet.alias()` annotates without forcing the annotation into the SELECT clause",
        DOCS.format("ref/models/querysets/#alias"),
        [("method", "django.db.models.QuerySet.alias", "alias(**annotations)")],
    ),
    (
        "functional_indexes",
        "feature",
        'Functional indexes: `Index(Lower("name"), name=...)` in `Meta.indexes`',
        DOCS.format("ref/models/indexes/#expressions"),
        [("class", "django.db.models.Index", "Index(*expressions, name=...)")],
    ),
    (
        "jsonfield",
        "feature",
        "`django.db.models.JSONField` on all database backends (replaces `django.contrib.postgres.fields.JSONField`)",
        DOCS.format("ref/models/fields/#jsonfield"),
        [("class", "django.db.models.JSONField", "JSONField()")],
    ),
    (
        "staticfiles_templatetag_removed",
        "removed",
        "The `staticfiles` template tag library was removed in 3.1; `{% load static %}` is the only spelling",
        DOCS.format("ref/templates/builtins/#static"),
        [("tag", "static", "{% load static %}")],
    ),
]

# --------------------------------------------------------------------------------------
# 4.0 (Python 3.8 – 3.10)
# --------------------------------------------------------------------------------------
V["4.0"] = [
    (
        "zoneinfo_default",
        "breaking",
        "`zoneinfo` (stdlib) is the default time-zone implementation; `pytz` is deprecated and removed in 5.0 (`USE_DEPRECATED_PYTZ` transitional)",
        _notes("4.0"),
        [("setting", "USE_DEPRECATED_PYTZ", "False")],
    ),
    (
        "force_text_removed",
        "removed",
        "`django.utils.encoding.force_text()` and `smart_text()` removed; use `force_str()` / `smart_str()`",
        _notes("4.0"),
        [
            ("function", "django.utils.encoding.force_text", "force_text(s)"),
            ("function", "django.utils.encoding.smart_text", "smart_text(s)"),
        ],
    ),
    (
        "ugettext_removed",
        "removed",
        "`ugettext()`, `ugettext_lazy()`, `ugettext_noop()`, `ungettext()`, `ungettext_lazy()` removed; use the `gettext*` / `ngettext*` names",
        _notes("4.0"),
        [
            ("function", "django.utils.translation.ugettext", "ugettext(message)"),
            ("function", "django.utils.translation.ugettext_lazy", "ugettext_lazy(message)"),
        ],
    ),
    (
        "conf_urls_url_removed",
        "removed",
        "`django.conf.urls.url()` removed; use `path()` for plain routes and `re_path()` for regular expressions",
        _notes("4.0"),
        [("function", "django.conf.urls.url", "url(regex, view, kwargs=None, name=None)")],
    ),
    (
        "is_ajax_removed",
        "removed",
        '`HttpRequest.is_ajax()` removed; use `request.accepts("application/json")`',
        _notes("4.0"),
        [
            ("method", "django.http.HttpRequest.is_ajax", "is_ajax()"),
            ("method", "django.http.HttpRequest.accepts", 'accepts("application/json")'),
        ],
    ),
    (
        "ifequal_removed",
        "removed",
        "`{% ifequal %}` and `{% ifnotequal %}` removed; use `{% if a == b %}` / `{% if a != b %}`",
        _notes("4.0"),
        [("tag", "ifequal", "{% if a == b %}"), ("tag", "ifnotequal", "{% if a != b %}")],
    ),
    (
        "nullboolean_field_removed",
        "removed",
        "`models.NullBooleanField()` removed (except in historical migrations); use `BooleanField(null=True)`",
        _notes("4.0"),
        [("class", "django.db.models.NullBooleanField", "BooleanField(null=True)")],
    ),
    (
        "is_dst_deprecated",
        "deprecated",
        "The pytz-specific `is_dst` argument of `QuerySet.datetimes()`, `timezone.make_aware()` and the `Trunc*` functions is deprecated; removed in 5.0",
        _notes("4.0"),
        [("arg", "django.utils.timezone.make_aware", "make_aware(value, is_dst=None)")],
    ),
    (
        "django_admin_py_removed",
        "removed",
        "The `django-admin.py` entry point was removed; use `django-admin`",
        _notes("4.0"),
        [("command", "django-admin", "django-admin manage.py")],
    ),
    (
        "http_utils_removed",
        "removed",
        "`django.utils.http.urlquote()`, `urlquote_plus()`, `urlunquote()`, `urlunquote_plus()`, `is_safe_url()` removed; use `urllib.parse` / `url_has_allowed_host_and_scheme()`",
        _notes("4.0"),
        [("function", "django.utils.http.is_safe_url", "url_has_allowed_host_and_scheme()")],
    ),
    (
        "postgres_jsonfield_removed",
        "removed",
        "`django.contrib.postgres.fields.JSONField`, `forms.JSONField`, `jsonb.KeyTransform` removed; use `django.db.models.JSONField`",
        _notes("4.0"),
        [("class", "django.contrib.postgres.fields.JSONField", "django.db.models.JSONField")],
    ),
    (
        "hashing_settings_removed",
        "removed",
        "`PASSWORD_RESET_TIMEOUT_DAYS` removed (use `PASSWORD_RESET_TIMEOUT`, seconds) and the `DEFAULT_HASHING_ALGORITHM` transitional setting removed",
        _notes("4.0"),
        [("setting", "PASSWORD_RESET_TIMEOUT_DAYS", "PASSWORD_RESET_TIMEOUT = 3 * 60 * 60 * 24")],
    ),
    (
        "functional_unique",
        "feature",
        '`UniqueConstraint(Lower("first_name"), Lower("last_name"), name=...)` – functional unique constraints',
        _notes("4.0"),
        [
            (
                "class",
                "django.db.models.UniqueConstraint",
                "UniqueConstraint(*expressions, name=...)",
            )
        ],
    ),
    (
        "redis_cache",
        "feature",
        "`django.core.cache.backends.redis.RedisCache` (requires `redis-py`)",
        _notes("4.0"),
        [("class", "django.core.cache.backends.redis.RedisCache", "RedisCache(location)")],
    ),
    (
        "scrypt_hasher",
        "feature",
        "`ScryptPasswordHasher` – recommended over PBKDF2 when OpenSSL 1.1+ is available",
        _notes("4.0"),
        [("class", "django.contrib.auth.hashers.ScryptPasswordHasher", "")],
    ),
    (
        "template_form_rendering",
        "feature",
        "Forms, formsets and `ErrorList` are rendered through template engine (`Form.template_name`, `render()`, `get_context()`)",
        _notes("4.0"),
        [("attr", "django.forms.Form.template_name", '"django/forms/div.html"')],
    ),
    (
        "async_cache",
        "feature",
        "Async cache API: `aget()`, `aadd()`, `aset()`, `aget_or_set()`, `adelete_many()`",
        _notes("4.0"),
        [("method", "django.core.cache.backends.base.BaseCache.aget", "aget(key)")],
    ),
    (
        "capture_on_commit",
        "feature",
        "`TestCase.captureOnCommitCallbacks(execute=True)` captures `transaction.on_commit()` callbacks",
        _notes("4.0"),
        [
            (
                "method",
                "django.test.TestCase.captureOnCommitCallbacks",
                "captureOnCommitCallbacks(execute=True)",
            )
        ],
    ),
    (
        "use_tz_default_change",
        "deprecated",
        "`USE_TZ` defaults to `True` from Django 5.0 (announced in 4.0)",
        _notes("4.0"),
        [("setting", "USE_TZ", "True")],
    ),
    (
        "baseconv_datetimesafe_deprecated",
        "deprecated",
        "Undocumented `django.utils.baseconv` and `django.utils.datetime_safe` deprecated (removed in 5.0)",
        _notes("4.0"),
        [("module", "django.utils.baseconv", ""), ("module", "django.utils.datetime_safe", "")],
    ),
    (
        "aggregate_empty_result",
        "deprecated",
        "`ArrayAgg`, `JSONBAgg`, `StringAgg` return `None` instead of `[]` / `''` for no rows from 5.0; set `default=Value(...)` explicitly",
        _notes("4.0"),
        [("arg", "django.contrib.postgres.aggregates.ArrayAgg", "default=Value([])")],
    ),
]

# --------------------------------------------------------------------------------------
# 4.1 (Python 3.8 – 3.11)
# --------------------------------------------------------------------------------------
V["4.1"] = [
    (
        "async_orm",
        "feature",
        "Asynchronous ORM interface: `acreate()`, `aget()`, `afirst()`, `aupdate()`, `adelete()`, `aaggregate()`, ... (DB operations stay synchronous, wrapped in `sync_to_async`)",
        DOCS.format("topics/async/#asynchronous-orm"),
        [("method", "django.db.models.QuerySet.aget", "aget(**kwargs)")],
    ),
    (
        "async_cbv_handlers",
        "feature",
        "Asynchronous class-based view handlers: `async def get(self, request, ...)` on `View` subclasses",
        _notes("4.1"),
        [
            (
                "method",
                "django.views.generic.base.View.get",
                "async def get(self, request, *args, **kwargs)",
            )
        ],
    ),
    (
        "constraint_validation",
        "feature",
        "`CheckConstraint`, `UniqueConstraint`, `ExclusionConstraint` in `Meta.constraints` are validated by `Model.full_clean()`",
        _notes("4.1"),
        [("class", "django.db.models.CheckConstraint", "CheckConstraint(condition=..., name=...)")],
    ),
    (
        "div_form_templates",
        "feature",
        "`<div>`-based form templates (`Form.as_div()`, `template_name_div`); default from 5.0; transitional `DjangoDivFormRenderer`",
        _notes("4.1"),
        [("method", "django.forms.Form.as_div", "as_div()")],
    ),
    (
        "logout_via_get",
        "deprecated",
        "Logging out via GET (`LogoutView`, `{% url 'logout' %}` links) deprecated; removed in 5.0 – use a POST form with `{% csrf_token %}`",
        _notes("4.1"),
        [("view", "django.contrib.auth.views.LogoutView", "POST only")],
    ),
    (
        "timezone_utc_deprecated",
        "deprecated",
        "`django.utils.timezone.utc` deprecated; use `datetime.timezone.utc` (`datetime.UTC` on Python 3.11+)",
        _notes("4.1"),
        [("attr", "django.utils.timezone.utc", "datetime.UTC")],
    ),
    (
        "csrf_cookie_masked",
        "deprecated",
        "`CsrfViewMiddleware` no longer masks the CSRF cookie; the `CSRF_COOKIE_MASKED` transitional setting was deprecated immediately and removed in 5.0",
        _notes("4.1"),
        [("setting", "CSRF_COOKIE_MASKED", "True")],
    ),
    (
        "pickle_serializer",
        "deprecated",
        "`django.contrib.sessions.serializers.PickleSerializer` deprecated (remote code execution risk); removed in 5.0",
        _notes("4.1"),
        [("class", "django.contrib.sessions.serializers.PickleSerializer", "JSONSerializer")],
    ),
    (
        "nulls_first_false",
        "deprecated",
        "Passing `nulls_first=False` / `nulls_last=False` to `Expression.asc()` / `desc()` / `OrderBy` deprecated; use `None` (removed in 5.0)",
        _notes("4.1"),
        [("arg", "django.db.models.Expression.asc", "asc(nulls_first=None)")],
    ),
    (
        "cached_property_name",
        "deprecated",
        "The `name` argument of `django.utils.functional.cached_property()` deprecated (unnecessary since Python 3.6)",
        _notes("4.1"),
        [("arg", "django.utils.functional.cached_property", "cached_property(func)")],
    ),
    (
        "secret_key_fallbacks",
        "feature",
        "`SECRET_KEY_FALLBACKS` setting for secret-key rotation",
        _notes("4.1"),
        [("setting", "SECRET_KEY_FALLBACKS", "[]")],
    ),
    (
        "optimizemigration",
        "feature",
        "New `optimizemigration` command; `makemigrations --scriptable`; `migrate --prune`",
        _notes("4.1"),
        [("command", "optimizemigration", "python manage.py optimizemigration app migration")],
    ),
    (
        "query_iterator_prefetch",
        "deprecated",
        "`QuerySet.iterator()` on a prefetching queryset without `chunk_size` deprecated (no prefetching was done)",
        _notes("4.1"),
        [("arg", "django.db.models.QuerySet.iterator", "iterator(chunk_size=...)")],
    ),
]

# --------------------------------------------------------------------------------------
# 4.2 (LTS, Python 3.8 – 3.12)
# --------------------------------------------------------------------------------------
V["4.2"] = [
    (
        "storages_setting",
        "feature",
        "`STORAGES` setting with `default` and `staticfiles` keys replaces `DEFAULT_FILE_STORAGE` / `STATICFILES_STORAGE` (deprecated, removed in 5.1)",
        DOCS.format("ref/settings/#storages"),
        [("setting", "STORAGES", 'STORAGES = {"default": {"BACKEND": ...}}')],
    ),
    (
        "psycopg3",
        "feature",
        "Psycopg 3 support (`psycopg >= 3.1.8`) alongside `psycopg2`",
        _notes("4.2"),
        [("dep", "psycopg", ">=3.1.8")],
    ),
    (
        "db_comments",
        "feature",
        "`Field.db_comment` and `Meta.db_table_comment`; `AlterModelTableComment` migration operation",
        _notes("4.2"),
        [("arg", "django.db.models.Field.db_comment", 'db_comment="..."')],
    ),
    (
        "in_memory_storage",
        "feature",
        "`django.core.files.storage.InMemoryStorage`",
        _notes("4.2"),
        [("class", "django.core.files.storage.InMemoryStorage", "")],
    ),
    (
        "gzip_breach_mitigation",
        "security",
        "`GZipMiddleware` adds up to 100 random bytes to gzip responses (BREACH mitigation)",
        _notes("4.2"),
        [("class", "django.middleware.gzip.GZipMiddleware", "")],
    ),
    (
        "index_together_deprecated",
        "deprecated",
        "`Meta.index_together` deprecated in favour of `Meta.indexes` (migration generates `RenameIndex`); removed in 5.1",
        _notes("4.2"),
        [("option", "django.db.models.Options.index_together", "indexes = [Index(fields=[...])]")],
    ),
    (
        "citext_deprecated",
        "deprecated",
        "`CICharField` / `CIEmailField` / `CITextField` / `CIText` deprecated; use `*Field(db_collation=...)` with a case-insensitive non-deterministic collation (removed in 5.1)",
        _notes("4.2"),
        [("class", "django.contrib.postgres.fields.CICharField", 'CharField(db_collation="...")')],
    ),
    (
        "make_random_password_deprecated",
        "deprecated",
        "`BaseUserManager.make_random_password()` deprecated; use `django.utils.crypto.get_random_string()` / `secrets` (removed in 5.1)",
        _notes("4.2"),
        [
            (
                "method",
                "django.contrib.auth.base_user.BaseUserManager.make_random_password",
                "get_random_string(12)",
            )
        ],
    ),
    (
        "length_is_deprecated",
        "deprecated",
        "`length_is` template filter deprecated; use `{% if value|length == 4 %}` (removed in 5.1)",
        _notes("4.2"),
        [("filter", "length_is", "{% if value|length == 4 %}")],
    ),
    (
        "sha1_hashers_deprecated",
        "deprecated",
        "`SHA1PasswordHasher`, `UnsaltedSHA1PasswordHasher`, `UnsaltedMD5PasswordHasher` deprecated (removed in 5.1)",
        _notes("4.2"),
        [("setting", "PASSWORD_HASHERS", "django.contrib.auth.hashers.SHA1PasswordHasher")],
    ),
    (
        "assert_names_deprecated",
        "deprecated",
        "`assertFormsetError()` -> `assertFormSetError()`, `assertQuerysetEqual()` -> `assertQuerySetEqual()` (removed in 5.1)",
        _notes("4.2"),
        [("method", "django.test.SimpleTestCase.assertFormsetError", "assertFormSetError()")],
    ),
    (
        "signer_positional_deprecated",
        "deprecated",
        "Positional arguments to `Signer` and `TimestampSigner` deprecated; use keyword-only arguments (removed in 5.1)",
        _notes("4.2"),
        [("class", "django.core.signing.Signer", "Signer(key=...)")],
    ),
    (
        "storage_settings_deprecated",
        "deprecated",
        "`DEFAULT_FILE_STORAGE` / `STATICFILES_STORAGE` settings and `get_storage_class()` deprecated; use `STORAGES` / `django.core.files.storage.storages` (removed in 5.1)",
        _notes("4.2"),
        [("setting", "DEFAULT_FILE_STORAGE", 'STORAGES["default"]')],
    ),
    (
        "async_model_methods",
        "feature",
        "`Model.adelete()`, `arefresh_from_db()`, `asave()`; async related managers `aadd()`, `aclear()`, `aremove()`, `aset()`",
        _notes("4.2"),
        [("method", "django.db.models.Model.asave", "asave()")],
    ),
    (
        "on_commit_robust",
        "feature",
        "`transaction.on_commit(func, robust=True)` – errors in callbacks are logged, not propagated",
        _notes("4.2"),
        [("arg", "django.db.transaction.on_commit", "on_commit(func, robust=True)")],
    ),
    (
        "client_headers",
        "feature",
        '`Client.get("/", headers={...})` / `RequestFactory` `headers` parameter',
        _notes("4.2"),
        [("arg", "django.test.Client.get", 'headers={"accept-language": "fr"}')],
    ),
    (
        "json_string_literals",
        "deprecated",
        'Passing encoded JSON string literals to `JSONField` lookups (`Value("null")`) deprecated; pass Python values',
        _notes("4.2"),
        [("note", "JSONField", "Value(None, JSONField())")],
    ),
]

# --------------------------------------------------------------------------------------
# 5.0 (Python 3.10 – 3.12)
# --------------------------------------------------------------------------------------
V["5.0"] = [
    (
        "cx_oracle_deprecated",
        "deprecated",
        "`cx_Oracle` deprecated in favour of `oracledb` 1.3.2+ (the modern, thin-by-default driver)",
        _notes("5.0"),
        [("dep", "oracledb", ">=1.3.2")],
    ),
    (
        "pytz_removed",
        "removed",
        "`pytz` time-zone support removed; `USE_DEPRECATED_PYTZ`, `USE_L10N`, `is_dst=` arguments removed – use `zoneinfo`",
        _notes("5.0"),
        [("setting", "USE_DEPRECATED_PYTZ", ""), ("setting", "USE_L10N", "")],
    ),
    (
        "timezone_utc_removed",
        "removed",
        "`django.utils.timezone.utc` removed; use `datetime.timezone.utc` / `datetime.UTC`",
        _notes("5.0"),
        [("attr", "django.utils.timezone.utc", "datetime.UTC")],
    ),
    (
        "baseconv_datetimesafe_removed",
        "removed",
        "`django.utils.baseconv` and `django.utils.datetime_safe` modules removed",
        _notes("5.0"),
        [("module", "django.utils.baseconv", ""), ("module", "django.utils.datetime_safe", "")],
    ),
    (
        "pickle_serializer_removed",
        "removed",
        "`PickleSerializer` removed; sessions / cookies use `JSONSerializer`",
        _notes("5.0"),
        [("class", "django.contrib.sessions.serializers.PickleSerializer", "JSONSerializer")],
    ),
    (
        "logout_get_removed",
        "removed",
        "Logout via GET removed from `LogoutView` and `logout_then_login()`; use a POST form",
        _notes("5.0"),
        [("view", "django.contrib.auth.views.LogoutView", "POST only")],
    ),
    (
        "nulls_first_false_removed",
        "removed",
        "`nulls_first=False` / `nulls_last=False` removed from `asc()` / `desc()` / `OrderBy` (use `None`)",
        _notes("5.0"),
        [("arg", "django.db.models.Expression.asc", "asc(nulls_first=None)")],
    ),
    (
        "csrf_cookie_masked_removed",
        "removed",
        "`CSRF_COOKIE_MASKED` transitional setting removed",
        _notes("5.0"),
        [("setting", "CSRF_COOKIE_MASKED", "")],
    ),
    (
        "crypt_hasher_removed",
        "removed",
        "`CryptPasswordHasher` removed",
        _notes("5.0"),
        [("class", "django.contrib.auth.hashers.CryptPasswordHasher", "")],
    ),
    (
        "db_default",
        "feature",
        'Database-computed defaults: `Field(db_default=Now())`, `db_default=Value("...")`',
        _notes("5.0"),
        [("arg", "django.db.models.Field.db_default", "db_default=Now()")],
    ),
    (
        "generated_field",
        "feature",
        '`GeneratedField(expression=F("side") * F("side"), output_field=..., db_persist=True)` – database generated columns',
        _notes("5.0"),
        [("class", "django.db.models.GeneratedField", "GeneratedField(...)")],
    ),
    (
        "field_group",
        "feature",
        "`BoundField.as_field_group()` and the `django/forms/field.html` template for simplified form field rendering",
        _notes("5.0"),
        [("method", "django.forms.boundfield.BoundField.as_field_group", "as_field_group()")],
    ),
    (
        "admin_facets",
        "feature",
        "Facet filters in the admin (`ModelAdmin.show_facets`) with facet counts",
        _notes("5.0"),
        [("attr", "django.contrib.admin.ModelAdmin.show_facets", "SHOW_ALL")],
    ),
    (
        "choices_mappings",
        "feature",
        "`Field.choices` / `forms.ChoiceField.choices` accept mappings, callables and enumeration types without `.choices`",
        _notes("5.0"),
        [("arg", "django.db.models.Field.choices", "choices=TextChoices")],
    ),
    (
        "async_auth",
        "feature",
        "Async auth functions `aauthenticate()`, `aget_user()`, `alogin()`, `alogout()`, `aupdate_session_auth_hash()`; `request.auser()`; async view decorators",
        _notes("5.0"),
        [("function", "django.contrib.auth.aauthenticate", "aauthenticate(request)")],
    ),
    (
        "choices_meta_renamed",
        "deprecated",
        "`django.db.models.enums.ChoicesMeta` renamed to `ChoicesType` (alias removed in 6.0)",
        _notes("5.0"),
        [("class", "django.db.models.enums.ChoicesType", "ChoicesType")],
    ),
    (
        "urlfield_scheme_change",
        "deprecated",
        '`forms.URLField` default scheme changes `http` -> `https` in 6.0; opt in early with `FORMS_URLFIELD_ASSUME_HTTPS = True` (transitional, removed in 6.0) or `URLField(assume_scheme="https")`',
        _notes("5.0"),
        [("setting", "FORMS_URLFIELD_ASSUME_HTTPS", "True")],
    ),
    (
        "format_html_args",
        "deprecated",
        "`format_html()` without args or kwargs deprecated (removed in 6.0); use `mark_safe()`",
        _notes("5.0"),
        [("function", "django.utils.html.format_html", "format_html(fmt, *args)")],
    ),
    (
        "positional_save_deprecated_later",
        "note",
        "`Model.save()` positional arguments are deprecated in 5.1 and removed in 6.0 (keyword-only)",
        _notes("5.0"),
        [
            (
                "method",
                "django.db.models.Model.save",
                "save(force_insert=False, force_update=False, using=None, update_fields=None)",
            )
        ],
    ),
    (
        "div_form_default",
        "breaking",
        "`<div>`-based form rendering is the default; `DjangoDivFormRenderer` / `Jinja2DivFormRenderer` transitional renderers deprecated (removed in 6.0)",
        _notes("5.0"),
        [("setting", "FORM_RENDERER", '"django.forms.renderers.DjangoDivFormRenderer"')],
    ),
    (
        "composite_lookups",
        "feature",
        "`QuerySet.update_or_create(create_defaults=...)`, `bulk_create(update_conflicts=True)`, `UniqueConstraint(nulls_distinct=True)`, `ExpressionWrapper` for mixed types",
        _notes("5.0"),
        [("arg", "django.db.models.QuerySet.update_or_create", "create_defaults=...")],
    ),
]

# --------------------------------------------------------------------------------------
# 5.1 (Python 3.10 – 3.13)
# --------------------------------------------------------------------------------------
V["5.1"] = [
    (
        "querystring_tag",
        "feature",
        "`{% querystring page=page.next_page_number %}` template tag for modifying query parameters",
        DOCS.format("ref/templates/builtins/#querystring"),
        [("tag", "querystring", '{% querystring size="M" %}')],
    ),
    (
        "postgres_pools",
        "feature",
        'PostgreSQL connection pools: `"pool": {...}` in `OPTIONS` (psycopg `ConnectionPool`)',
        _notes("5.1"),
        [("setting", "DATABASES", '"OPTIONS": {"pool": {"min_size": 2, "max_size": 4}}')],
    ),
    (
        "login_required_middleware",
        "feature",
        "`django.contrib.auth.middleware.LoginRequiredMiddleware` redirects unauthenticated requests project-wide; `login_not_required()` opts views out",
        DOCS.format("ref/middleware/#loginrequiredmiddleware"),
        [("class", "django.contrib.auth.middleware.LoginRequiredMiddleware", "")],
    ),
    (
        "index_together_removed",
        "removed",
        "`Meta.index_together` removed; use `Meta.indexes`",
        _notes("5.1"),
        [("option", "django.db.models.Options.index_together", "indexes = [Index(fields=[...])]")],
    ),
    (
        "citext_removed",
        "removed",
        "`CICharField`, `CIEmailField`, `CITextField`, `CIText` removed (except in historical migrations)",
        _notes("5.1"),
        [("class", "django.contrib.postgres.fields.CICharField", 'CharField(db_collation="...")')],
    ),
    (
        "length_is_removed",
        "removed",
        "`length_is` template filter removed; use `{% if value|length == 4 %}`",
        _notes("5.1"),
        [("filter", "length_is", "{% if value|length == 4 %}")],
    ),
    (
        "sha1_hashers_removed",
        "removed",
        "`SHA1PasswordHasher`, `UnsaltedSHA1PasswordHasher`, `UnsaltedMD5PasswordHasher` removed",
        _notes("5.1"),
        [("setting", "PASSWORD_HASHERS", "django.contrib.auth.hashers.SHA1PasswordHasher")],
    ),
    (
        "assert_names_removed",
        "removed",
        "`assertFormsetError()` and `assertQuerysetEqual()` removed; use `assertFormSetError()` / `assertQuerySetEqual()`",
        _notes("5.1"),
        [("method", "django.test.SimpleTestCase.assertFormsetError", "assertFormSetError()")],
    ),
    (
        "make_random_password_removed",
        "removed",
        "`BaseUserManager.make_random_password()` removed; use `get_random_string()`",
        _notes("5.1"),
        [
            (
                "method",
                "django.contrib.auth.base_user.BaseUserManager.make_random_password",
                "get_random_string(length=12)",
            )
        ],
    ),
    (
        "storage_settings_removed",
        "removed",
        "`DEFAULT_FILE_STORAGE`, `STATICFILES_STORAGE` settings and `get_storage_class()` removed; use `STORAGES` and `storages[...]`",
        _notes("5.1"),
        [("setting", "DEFAULT_FILE_STORAGE", 'STORAGES["default"]')],
    ),
    (
        "signer_positional_removed",
        "removed",
        "Positional arguments to `Signer` / `TimestampSigner` removed (keyword-only)",
        _notes("5.1"),
        [("class", "django.core.signing.Signer", "Signer(key=...)")],
    ),
    (
        "save_positional_deprecated",
        "deprecated",
        "Positional arguments to `Model.save()` / `Model.asave()` deprecated; use keyword arguments (removed in 6.0)",
        _notes("5.1"),
        [("method", "django.db.models.Model.save", "save(force_insert=False, ...)")],
    ),
    (
        "check_constraint_check_kwarg",
        "deprecated",
        "`CheckConstraint(check=...)` renamed to `condition=` (the `check` keyword removed in 6.0)",
        _notes("5.1"),
        [("arg", "django.db.models.CheckConstraint.check", "condition=...")],
    ),
    (
        "log_deletion_deprecated",
        "deprecated",
        "`ModelAdmin.log_deletion()` -> `log_deletions()`, `LogEntryManager.log_action()` -> `log_actions()` (removed in 6.0)",
        _notes("5.1"),
        [
            (
                "method",
                "django.contrib.admin.ModelAdmin.log_deletion",
                "log_deletions(request, queryset)",
            )
        ],
    ),
    (
        "itercompat_deprecated",
        "deprecated",
        "`django.utils.itercompat.is_iterable()` and the module deprecated; use `isinstance(x, collections.abc.Iterable)` (removed in 6.0)",
        _notes("5.1"),
        [("function", "django.utils.itercompat.is_iterable", "collections.abc.Iterable")],
    ),
    (
        "query_params",
        "feature",
        "`self.client.post(url, query_params={...})` and `RequestFactory(..., query_params=...)`",
        _notes("5.1"),
        [("arg", "django.test.Client.post", 'query_params={"action": "delete"}')],
    ),
    (
        "async_sessions",
        "feature",
        "Async session API: `aget()`, `akeys()`, `acycle_key()`, ...",
        _notes("5.1"),
        [("method", "django.contrib.sessions.backends.base.SessionBase.aget", "aget(key)")],
    ),
    (
        "from_queryset_refresh",
        "feature",
        "`Model.refresh_from_db(from_queryset=...)`",
        _notes("5.1"),
        [("arg", "django.db.models.Model.refresh_from_db", "from_queryset=qs")],
    ),
    (
        "domain_name_validator",
        "feature",
        "`django.core.validators.DomainNameValidator`",
        _notes("5.1"),
        [("class", "django.core.validators.DomainNameValidator", "")],
    ),
]

# --------------------------------------------------------------------------------------
# 5.2 (LTS, Python 3.10 – 3.14)
# --------------------------------------------------------------------------------------
V["5.2"] = [
    (
        "composite_primary_key",
        "feature",
        '`models.CompositePrimaryKey("version", "name")` – composite primary keys',
        DOCS.format("ref/models/fields/#compositeprimarykey"),
        [("class", "django.db.models.CompositePrimaryKey", 'CompositePrimaryKey("a", "b")')],
    ),
    (
        "shell_autoload",
        "feature",
        "`shell` command auto-imports models",
        _notes("5.2"),
        [("command", "shell", "python manage.py shell")],
    ),
    (
        "bound_field_class",
        "feature",
        "Custom `BoundField` via `BaseRenderer.bound_field_class`, `Form.bound_field_class`, `Field.bound_field_class`",
        _notes("5.2"),
        [("attr", "django.forms.Form.bound_field_class", "")],
    ),
    (
        "new_widgets",
        "feature",
        "`ColorInput`, `SearchInput`, `TelInput` widgets; `Script` media asset object",
        _notes("5.2"),
        [("class", "django.forms.ColorInput", "")],
    ),
    (
        "async_auth_managers",
        "feature",
        "`UserManager.acreate_user()`, `acreate_superuser()`, `User.aget_user_permissions()`, `ahas_perm()`, `ModelBackend.aauthenticate()`, ...",
        _notes("5.2"),
        [("method", "django.contrib.auth.models.UserManager.acreate_user", "acreate_user(...)")],
    ),
    (
        "reverse_query_fragment",
        "feature",
        '`reverse(..., query={...}, fragment="...")`',
        _notes("5.2"),
        [("arg", "django.urls.reverse", 'query={"page": 2}')],
    ),
    (
        "preserve_request_redirect",
        "feature",
        "`HttpResponseRedirect` / `redirect()` `preserve_request=True` (307/308 instead of 302/301)",
        _notes("5.2"),
        [("arg", "django.shortcuts.redirect", "preserve_request=True")],
    ),
    (
        "finders_find_all_deprecated",
        "deprecated",
        "`finders.find(path, all=True)` -> `find_all=True` (removed in 6.1)",
        _notes("5.2"),
        [("arg", "django.contrib.staticfiles.finders.find", "find_all=True")],
    ),
    (
        "aggregate_ordering_deprecated",
        "deprecated",
        "`ordering=` on `ArrayAgg`, `JSONBAgg`, `StringAgg` -> `order_by=` (removed in 6.1)",
        _notes("5.2"),
        [("arg", "django.contrib.postgres.aggregates.ArrayAgg.ordering", "order_by=...")],
    ),
    (
        "login_fallback_deprecated",
        "deprecated",
        "`login()` falling back to `request.user` when `user=None` deprecated (removed in 6.1)",
        _notes("5.2"),
        [("arg", "django.contrib.auth.login", "login(request, user)")],
    ),
    (
        "array_agg_core",
        "breaking",
        "Single-argument aggregates (`Avg`, `Count`, `Max`, ...) raise `TypeError` on wrong argument count",
        _notes("5.2"),
        [("class", "django.db.models.Avg", 'Avg("field")')],
    ),
    (
        "alter_constraint",
        "feature",
        "New `AlterConstraint` migration operation",
        _notes("5.2"),
        [("class", "django.db.migrations.operations.AlterConstraint", "")],
    ),
    (
        "json_array",
        "feature",
        "`JSONArray` database function; `QuerySet.values()` SELECT order matches the given expressions",
        _notes("5.2"),
        [("class", "django.db.models.functions.JSONArray", "JSONArray(...)")],
    ),
]

# --------------------------------------------------------------------------------------
# 6.0 (Python 3.12 – 3.14)
# --------------------------------------------------------------------------------------
V["6.0"] = [
    (
        "csp",
        "feature",
        "Content Security Policy: `ContentSecurityPolicyMiddleware`, `csp()` context processor, `SECURE_CSP` / `SECURE_CSP_REPORT_ONLY` with `django.utils.csp.CSP` constants",
        DOCS.format("topics/csp"),
        [
            (
                "class",
                "django.middleware.csp.ContentSecurityPolicyMiddleware",
                "ContentSecurityPolicyMiddleware",
            )
        ],
    ),
    (
        "template_partials",
        "feature",
        "`{% partialdef name %}` / `{% partial name %}` template tags; `template_name#partial_name`",
        DOCS.format("ref/templates/language/#template-partials"),
        [("tag", "partialdef", "{% partialdef header %}")],
    ),
    (
        "background_tasks",
        "feature",
        "`@task` decorator (`django.tasks`) with `.enqueue()`; `TASKS` setting; external workers",
        DOCS.format("topics/background-tasks"),
        [("function", "django.tasks.task", "@task def email_users(...)")],
    ),
    (
        "save_positional_removed",
        "removed",
        "Positional arguments to `Model.save()` / `Model.asave()` removed (keyword-only)",
        _notes("6.0"),
        [("method", "django.db.models.Model.save", "save(force_insert=False, ...)")],
    ),
    (
        "check_constraint_check_removed",
        "removed",
        "`CheckConstraint(check=...)` removed; use `condition=`",
        _notes("6.0"),
        [("arg", "django.db.models.CheckConstraint.condition", "condition=...")],
    ),
    (
        "choices_meta_removed",
        "removed",
        "`ChoicesMeta` alias removed; use `django.db.models.enums.ChoicesType`",
        _notes("6.0"),
        [("class", "django.db.models.enums.ChoicesType", "ChoicesType")],
    ),
    (
        "log_deletion_removed",
        "removed",
        "`ModelAdmin.log_deletion()` and `LogEntryManager.log_action()` removed; use `log_deletions()` / `log_actions()`",
        _notes("6.0"),
        [
            (
                "method",
                "django.contrib.admin.ModelAdmin.log_deletions",
                "log_deletions(request, queryset)",
            )
        ],
    ),
    (
        "itercompat_removed",
        "removed",
        "`django.utils.itercompat.is_iterable()` and the module removed",
        _notes("6.0"),
        [("function", "django.utils.itercompat.is_iterable", "collections.abc.Iterable")],
    ),
    (
        "format_html_args_removed",
        "removed",
        "`format_html()` without args or kwargs removed; use `mark_safe()`",
        _notes("6.0"),
        [("function", "django.utils.html.format_html", "mark_safe(html)")],
    ),
    (
        "urlfield_https",
        "removed",
        "`forms.URLField` assumes `https` by default; the `FORMS_URLFIELD_ASSUME_HTTPS` transitional setting removed",
        _notes("6.0"),
        [("setting", "FORMS_URLFIELD_ASSUME_HTTPS", "")],
    ),
    (
        "div_renderers_removed",
        "removed",
        "`DjangoDivFormRenderer` / `Jinja2DivFormRenderer` transitional renderers removed (div rendering is the default)",
        _notes("6.0"),
        [("setting", "FORM_RENDERER", '"django.forms.renderers.DjangoDivFormRenderer"')],
    ),
    (
        "default_auto_field_big",
        "breaking",
        "`DEFAULT_AUTO_FIELD` defaults to `BigAutoField` and is no longer written by `startproject` / `startapp`",
        _notes("6.0"),
        [("setting", "DEFAULT_AUTO_FIELD", '"django.db.models.BigAutoField"')],
    ),
    (
        "aggregate_order_by",
        "feature",
        "`Aggregate(order_by=...)` and `Aggregate.allow_order_by`; `StringAgg` is database-agnostic (`django.db.models.StringAgg`)",
        _notes("6.0"),
        [("arg", "django.db.models.Aggregate.order_by", 'order_by="name"')],
    ),
    (
        "async_paginator",
        "feature",
        "`AsyncPaginator` and `AsyncPage`",
        _notes("6.0"),
        [("class", "django.core.paginator.AsyncPaginator", "")],
    ),
    (
        "forloop_length",
        "feature",
        "`forloop.length` available in `{% for %}`; `querystring` tag always prefixes `?`",
        _notes("6.0"),
        [("var", "forloop.length", "{{ forloop.length }}")],
    ),
    (
        "mail_positional_deprecated",
        "deprecated",
        "`fail_silently` and later arguments of `get_connection()`, `mail_admins()`, `mail_managers()`, `send_mail()`, `send_mass_mail()` keyword-only; `EmailMessage` only `subject`, `body`, `from_email`, `to` positional",
        _notes("6.0"),
        [
            (
                "function",
                "django.core.mail.send_mail",
                "send_mail(subject, message, from_email, recipient_list, *, fail_silently=False)",
            )
        ],
    ),
    (
        "admins_managers_emails",
        "deprecated",
        '`ADMINS` / `MANAGERS` as `(name, address)` tuples deprecated; use email strings (`"Name" <address>`)',
        _notes("6.0"),
        [("setting", "ADMINS", "[('Name', 'email')] -> ['Name <email>']")],
    ),
    (
        "modern_email_message",
        "breaking",
        "`EmailMessage.message()` returns `email.message.EmailMessage`; `SafeMIMEText` / `SafeMIMEMultipart` / `BadHeaderError` deprecated",
        _notes("6.0"),
        [("method", "django.core.mail.EmailMessage.message", "message()")],
    ),
    (
        "queryset_raw_composite",
        "feature",
        "`QuerySet.raw()` supports `CompositePrimaryKey`; `AnyValue` aggregate; `GeneratedField` refreshed after `save()` on RETURNING-capable backends",
        _notes("6.0"),
        [("method", "django.db.models.QuerySet.raw", "raw(sql)")],
    ),
]

# --------------------------------------------------------------------------------------
# 6.1 (Python 3.12 – 3.15)
# --------------------------------------------------------------------------------------
V["6.1"] = [
    (
        "fetch_modes",
        "feature",
        "Field fetch modes `models.FETCH_ONE` (default), `FETCH_PEERS`, `FETCH_RAISE`; `QuerySet.fetch_mode()`; `fetch_mode=None` in `Model.from_db()`",
        _notes("6.1"),
        [("attr", "django.db.models.FETCH_PEERS", "Book.objects.fetch_mode(models.FETCH_PEERS)")],
    ),
    (
        "db_level_delete",
        "feature",
        "`ForeignKey(on_delete=DB_CASCADE | DB_SET_NULL | DB_SET_DEFAULT)` – database-level delete options (no `pre_delete` / `post_delete` signals)",
        _notes("6.1"),
        [("attr", "django.db.models.DB_CASCADE", "on_delete=models.DB_CASCADE")],
    ),
    (
        "mailers",
        "feature",
        "`MAILERS` setting (aliases with `BACKEND` / `OPTIONS`), `using=` on every mail function, `mail.mailers[alias]`; replaces `EMAIL_*` settings in Django 2028",
        DOCS.format("topics/email/#mailers"),
        [("setting", "MAILERS", 'MAILERS = {"default": {"BACKEND": ..., "OPTIONS": {...}}}')],
    ),
    (
        "calendar_versioning",
        "note",
        "DEP 20: Django 7.0 / 7.1 become Django 2028 / 2029; `RemovedInDjango70Warning` -> `RemovedInDjango2028Warning`",
        _notes("6.1"),
        [("note", "RemovedInDjango2028Warning", "")],
    ),
    (
        "finders_find_all_removed",
        "removed",
        "`finders.find(all=True)` removed; use `find_all=True`",
        _notes("6.1"),
        [("arg", "django.contrib.staticfiles.finders.find", "find_all=True")],
    ),
    (
        "aggregate_ordering_removed",
        "removed",
        "`ordering=` removed from `ArrayAgg`, `JSONBAgg`, `StringAgg`; use `order_by=`",
        _notes("6.1"),
        [("arg", "django.contrib.postgres.aggregates.ArrayAgg.order_by", "order_by=...")],
    ),
    (
        "login_fallback_removed",
        "removed",
        "`login()` / `alogin()` no longer fall back to `request.user` when `user=None`",
        _notes("6.1"),
        [("arg", "django.contrib.auth.login", "login(request, user)")],
    ),
    (
        "email_settings_deprecated",
        "deprecated",
        "`EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_FILE_PATH`, `EMAIL_TIMEOUT`, `EMAIL_SSL_CERTFILE`, `EMAIL_SSL_KEYFILE` deprecated; use `MAILERS`. Also deprecated: `connection=` / `fail_silently=` / `auth_user=` / `auth_password=` arguments, `mail.get_connection()`",
        _notes("6.1"),
        [("setting", "EMAIL_BACKEND", 'MAILERS["default"]["BACKEND"]')],
    ),
    (
        "select_related_no_args",
        "deprecated",
        "`select_related()` with no arguments deprecated; specify fields or use `FETCH_PEERS`",
        _notes("6.1"),
        [("method", "django.db.models.QuerySet.select_related", 'select_related("author")')],
    ),
    (
        "values_list_flat",
        "deprecated",
        '`values_list(flat=True)` without a field name deprecated; pass an explicit field (`values_list("pk", flat=True)`)',
        _notes("6.1"),
        [("method", "django.db.models.QuerySet.values_list", 'values_list("pk", flat=True)')],
    ),
    (
        "json_null",
        "feature",
        "`django.db.models.JSONNull` expression replaces `None` as a top-level JSON scalar null in queries",
        _notes("6.1"),
        [("class", "django.db.models.JSONNull", "JSONNull()")],
    ),
    (
        "core_bit_aggregates",
        "feature",
        "`BitAnd`, `BitOr`, `BitXor` aggregates in `django.db.models` (previously PostgreSQL-only)",
        _notes("6.1"),
        [("class", "django.db.models.BitAnd", 'BitAnd("flags")')],
    ),
    (
        "blank_choice_dash",
        "deprecated",
        "`BLANK_CHOICE_DASH` -> `BLANK_CHOICE_LABEL`; transitional `USE_BLANK_CHOICE_DASH` setting",
        _notes("6.1"),
        [("setting", "USE_BLANK_CHOICE_DASH", "")],
    ),
    (
        "bit_aggregates_pg_deprecated",
        "deprecated",
        "`BitAnd` / `BitOr` / `BitXor` in `django.contrib.postgres.aggregates` deprecated; use `django.db.models`",
        _notes("6.1"),
        [("class", "django.contrib.postgres.aggregates.BitAnd", "django.db.models.BitAnd")],
    ),
    (
        "admin_action_location",
        "feature",
        "`admin.action(..., location=..., description_plural=...)`; `ModelAdmin.delete_confirmation_max_display`",
        _notes("6.1"),
        [("arg", "django.contrib.admin.action", 'location="changeform"')],
    ),
    (
        "redirect_max_length",
        "feature",
        "`HttpResponseRedirect` / `redirect()` accept `max_length`",
        _notes("6.1"),
        [("arg", "django.shortcuts.redirect", "max_length=...")],
    ),
    (
        "uuid_functions",
        "feature",
        "`UUID4` and `UUID7` database functions; `StringAgg(distinct=True)` on SQLite; `QuerySet.totally_ordered`",
        _notes("6.1"),
        [("class", "django.db.models.functions.UUID7", "UUID7()")],
    ),
    (
        "pbkdf2_iterations_1500000",
        "security",
        "PBKDF2 iteration count raised to 1,500,000",
        _notes("6.1"),
        [("setting", "PASSWORD_HASHERS", "PBKDF2PasswordHasher (1_500_000 iterations)")],
    ),
    (
        "csp_nonce_tag",
        "feature",
        "`csp_nonce_attr` template tag; nonce attributes in admin / built-in templates; check `security.W027`",
        _notes("6.1"),
        [("tag", "csp_nonce_attr", '{% csp_nonce_attr "script" %}')],
    ),
    (
        "db_support_dropped",
        "breaking",
        "PostgreSQL 14, MySQL < 8.4, MariaDB < 10.11 dropped; SQLite minimum 3.37.0",
        _notes("6.1"),
        [("dep", "sqlite", ">=3.37.0")],
    ),
]

FILES = {"django": V}

# Minimum Python required by Django release (per-version "Python compatibility" table).
PYTHON_FLOORS: list[tuple[str, str]] = [
    ("3.2", "3.6"),
    ("4.0", "3.8"),
    ("5.0", "3.10"),
    ("6.0", "3.12"),
]

TRIAGE_TITLE = "Django 3.2..=6.1"

NEEDS_TYPES: set[str] = {
    "5.0::feature::db_default",
    "5.0::feature::generated_field",
    "5.0::feature::choices_mappings",
    "6.1::feature::fetch_modes",
    "6.1::feature::db_level_delete",
    "5.2::feature::bound_field_class",
}
OUT_OF_SCOPE: set[str] = {
    "6.1::note::calendar_versioning",
    "6.0::note::positional_save_deprecated_later",
    "6.1::security::pbkdf2_iterations_1500000",
    "6.1::breaking::db_support_dropped",
    "4.2::feature::psycopg3",
    "5.1::feature::postgres_pools",
}


def classify(entry_id: str, since: str, kind: str, feature: str) -> tuple[str, str]:
    if entry_id in NEEDS_TYPES:
        return (
            "needs-types",
            "needs model / field / form type resolution (C4 guideline documents the idiom)",
        )
    if entry_id in OUT_OF_SCOPE or kind in ("note", "meta"):
        return (
            "out-of-scope",
            "dependency, platform, or deployment change with no source-level idiom",
        )
    if kind in ("breaking", "removed", "deprecated"):
        return (
            "no-old-form",
            "behaviour or packaging change without a single universal legacy idiom (see the matching rule or guideline)",
        )
    return "no-old-form", "net-new framework capability (C0: no universal legacy idiom)"
