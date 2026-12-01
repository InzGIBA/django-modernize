# django-modernize

**Modernize Django projects with version-accurate idioms across Django 3.2 – 6.1 — Python sources, `.html` templates, `settings.py`, and `pyproject.toml`: an open knowledge catalog, an AI-agent skill, and a fast read-only scanner with transactional `--fix`.**

`django-modernize` knows — release by release — what Django removed, renamed, deprecated, or added, and tells you **only** what applies to *your* project: every rule is gated on the `Django>=` range you actually declare (and your Python floor), so a project on `Django>=4.2` is never told that `save()` is keyword-only (6.0) while a project on `Django>=6.1` sees everything up to `MAILERS`.

It is the Django sibling of [`python-modernize`](https://github.com/inzgiba/python-modernize) (whose engine it reuses) and [`fastapi-modernize`](https://github.com/inzgiba/fastapi-modernize), and follows the architecture of [`cargo-modernize`](https://github.com/Dankosik/cargo-modernize): a curated **Open Knowledge Catalog**, a **progressive-disclosure agent skill**, and a **fast, read-only scanner** that never touches your working tree unless you opt into `--fix`. Django is the first flavor with a dedicated **template track**: `{% ifequal %}` and friends are detected and rewritten inside `.html` files with the same transactional guarantees as Python fixes.

```
format 1
basis: legacy-django Python 3.10 (pyproject.toml requires-python), Django 4.2 (declared requirement `django`); catalog covers Python 3.10-3.15, Django 3.2-6.1

django-ifequal  since 4.0  1 site
  `{% ifequal %}` and `{% endifequal %}` were removed in Django 4.0
  keep when: never under Django >= 4.0 (`TemplateSyntaxError` at render time)
  MachineApplicable
  7f98994d  blog/templates/blog/archive.html:3  {% ifequal post.status 'draft' %}  ->  {% if post.status == 'draft' %}

django-index-together  since 4.2  1 site
  `Meta.index_together` was deprecated in Django 4.2 and removed in 5.1
  keep when: the project still supports Django < 4.2, or the index definitions need expressions `Index()` cannot express
  check by build: run `makemigrations` (it generates `RenameIndex` operations); merge into an existing `Meta.indexes` by hand
  MaybeIncorrect
  6cc8e062  blog/models.py:11  index_together  ->  indexes = [models.Index(fields=['title', 'featured'])]

django-removed-settings  since 4.0  1 site
  the setting was removed, or is transitional and removed at the stated release
  keep when: the project still supports the Django release that documents the setting (check the per-setting version in the message)
  check by reading: each setting has its own removal release; the message names it — remove only once the project's Django floor is at or above it
  DiagnosticOnly
  738f85eb  settings.py:9  DEFAULT_FILE_STORAGE

summary: 18 sites in 12 rules; Ruff messages not supplied
```

## Why

Django's modernizations are **version-dependent and spread across file types**. Release notes tell you that `force_text` went away in 4.0, `on_event`-style signatures changed in 5.1, `DEFAULT_FILE_STORAGE` was removed in 5.1, `{% ifequal %}` no longer exists, and `EMAIL_*` settings are on their way out in 6.1 — but linters do not know your Django range, `django-upgrade` rewrites without a catalog, and generic AI advice guesses versions. Templates and `settings.py` are usually left out entirely.

`django-modernize` is built on three principles:

1. **Open Knowledge Catalog** — every rule is a TOML *passport* (`catalog/entries/*.toml`) with its exact Django version (`since`), the release-inventory records that justify it (`requires`, `see-also`), impact, class (`C1` exact rewrite / `C3` check / `C4` guideline), behavior differences, SemVer impact, *when to keep the old form*, a `check` note, confidence, and before/after examples. The catalog is generated from a release inventory (`catalog/inventory/3.2.toml` … `6.1.toml`) and a triage ledger (`catalog/triage.toml`) that records, for every upstream change, which rule covers it.
2. **Progressive-disclosure agent skill** — `skills/django-modern-guidelines/SKILL.md` teaches AI agents to load a compact, project-scoped index first (`guidelines list`), pull full details only for relevant IDs (`explain`), and verify changed lines after editing (`--diff`). Nothing needs to fit in a prompt.
3. **Fast, read-only scanner** — a zero-dependency AST + template scanner (the `python-modernize` engine) with import-aware symbol resolution (aliases, shadowing), per-package Django/Python version detection, settings-file awareness, Ruff deduplication, inline keeps in both Python and templates, fingerprints for stable baselines, and an opt-in transactional `--fix --verify`.

## What it knows

The catalog covers Django **3.2 – 6.1** (149 release-inventory records derived from the official release notes):

| Area | Examples |
| --- | --- |
| Removed APIs (4.0) | `force_text` / `smart_text` → `force_str` / `smart_str`; `ugettext*` → `gettext*` / `ngettext*`; `django.conf.urls.url` → `path()` / `re_path()` (anchors stripped for `path()`); `request.is_ajax()` → `request.accepts("application/json")`; `NullBooleanField` → `BooleanField(null=True)`; `re_path("^x/$")` → `path("x/")` |
| Templates | `{% ifequal a b %}` → `{% if a == b %}` (and `{% endifequal %}` → `{% endif %}`, nesting-aware); `{% ifnotequal %}`; `|length_is:"4"` → `{% if x|length == 4 %}`; `{% url 'logout' %}` links → POST form; `{% load staticfiles %}` → `{% load static %}` |
| Settings | `USE_L10N`, `USE_TZ = True`, `CSRF_COOKIE_MASKED`, `SERIALIZE`, `PASSWORD_RESET_TIMEOUT_DAYS` → `PASSWORD_RESET_TIMEOUT`, SHA-1 / MD5 / Crypt hashers, `PickleSerializer` → `JSONSerializer`, `FORMS_URLFIELD_ASSUME_HTTPS`, `DjangoDivFormRenderer`, `DEFAULT_FILE_STORAGE` / `STATICFILES_STORAGE` → `STORAGES`, `ADMINS` / `MANAGERS` tuples → email strings, `EMAIL_*` → `MAILERS` |
| Models & fields | `Meta.index_together` → `Meta.indexes`; `CICharField` / `CIText` → `db_collation=`; `CheckConstraint(check=)` → `condition=`; positional `save()` / `asave()` / `Signer` / mail arguments → keyword-only; `.asc(nulls_first=False)` → `.asc()`; `format_html(x)` → `mark_safe(x)`; `finders.find(all=True)` → `find_all=True`; `ArrayAgg(ordering=)` → `order_by=`; `cached_property(name=)` |
| Time zones | `django.utils.timezone.utc` → `datetime.UTC` (or `datetime.timezone.utc` below 3.11); `pytz.timezone(...)` → `zoneinfo.ZoneInfo(...)`; `make_aware(..., is_dst=)` |
| Tests & admin | `assertFormsetError` → `assertFormSetError`, `assertQuerysetEqual` → `assertQuerySetEqual`; `log_deletion()` → `log_deletions()`; `make_random_password()`; `get_storage_class()` → `storages[...]` |
| Removed imports | `is_safe_url`, `urlquote`, `postgres.fields.JSONField`, `GeoModelAdmin` / `OSMGeoAdmin`, `ping_google`, `itercompat`, `baseconv` / `datetime_safe`, `ChoicesMeta` → `ChoicesType`, `SafeMIMEText`, `BitAnd` → `django.db.models` |
| Modern idioms (`C4`) | async ORM / views / cache / sessions / auth; `STORAGES`; `db_default` / `GeneratedField`; field groups; admin facets; `LoginRequiredMiddleware`; `{% querystring %}`; PostgreSQL pools; `CompositePrimaryKey`; `reverse(query=...)`; CSP (`ContentSecurityPolicyMiddleware`, `csp_nonce_attr`); template partials; background tasks (`@task`); `MAILERS`; fetch modes (`FETCH_PEERS`); `DB_CASCADE`; `JSONNull` |
| Project files | `requires-python` ↔ `Django>=X` floor matrix (3.2 → 3.6, 4.0 → 3.8, 5.0 → 3.10, 6.0 → 3.12), the `Django<Y` ceiling vs. the Python floor, missing `Django` lower bound; `django-admin.py` in scripts; `pytz` and `cx_Oracle` requirements |

Rules are classified as `C1` (**exact**, behavior preserving — machine-applicable), `C3` (**check** — a rewrite you must verify, `MaybeIncorrect`), or `C4` (**guideline-only** idioms that need type or schema knowledge a syntax scanner cannot have; they appear in `guidelines list` and `explain`, never as scan findings).

## Install

The tool runs on Python 3.11+ and analyzes projects targeting any Python 3.6+ / Django 3.2+ version without installing Django. Its only dependency is `python-modernize` (stdlib only).

```sh
uv tool install django-modernize          # or: pipx install django-modernize
curl -LsSf https://raw.githubusercontent.com/inzgiba/django-modernize/main/install.sh | sh
```

## Quick start

```sh
cd my-django-project

django-modernize                               # text report (read-only)
django-modernize --check --format compact      # exit 1 when anything is reported
django-modernize --diff --format compact       # only the lines changed in the working tree
django-modernize --diff main --check           # CI gate on a PR branch
django-modernize --assume-django-version 6.1   # what an upgrade to 6.1 would require
django-modernize --fix --verify                # apply MachineApplicable edits, syntax-check, roll back on failure
django-modernize --fix --verify --allow-maybe-incorrect --verify-cmd "python manage.py test"
```

The Django version is read from the declared `Django` requirement (`Django>=4.2`, `django>=5.1,<6`, Poetry / PDM / requirements), **not** from what happens to be installed; if the project has no requirement yet, pass `--assume-django-version`. The Python floor comes from `requires-python` / `python_requires` / classifiers / tooling targets. Every report prints the basis it used.

### Guidelines for agents and humans

```sh
django-modernize guidelines list --impact high --format compact   # compact index for this project
django-modernize guidelines list --django 6.0 --class c4         # what 6.0 unlocked (CSP, partials, tasks)
django-modernize explain django-removed-settings django-index-together django-ifequal django-save-positional-args
django-modernize why django-ifequal blog/templates/blog/archive.html:3   # why a finding is (not) here
```

`explain` prints the before/after example, the behavioral differences, SemVer impact, *when to keep the old form*, the `check` note, and links to the exact upstream release note or documentation page. `why` works for Python, template, `pyproject.toml`, and text rules alike.

## Fix mode

`--fix` is opt-in and transactional:

- only `MachineApplicable` edits are applied unless `--allow-maybe-incorrect` is passed (settings removals, `index_together`, `pytz`, and the `CI*` fields are `MaybeIncorrect` — read their `check` notes first, and run `makemigrations` after schema-affecting fixes);
- requires a clean Git working tree (or `--allow-dirty`), applies edits leaf-first across up to four passes, and never writes a file it cannot re-parse (templates are validated by balanced edits, not compiled);
- `--verify` syntax-checks every touched Python file and rolls everything back byte-for-byte on failure; `--verify-cmd "python manage.py test"` runs your own suite instead;
- `--dry-run` shows what would change.

Fixes are written the way a careful Django developer would write them: `from django.conf.urls import url` becomes `from django.urls import path` / `re_path` (and `url(r"^items/$")` becomes `path("items/")`), `ugettext_lazy as _` keeps its alias, `Meta.indexes` uses the `models.Index` spelling already in scope, `save()` overrides gain `*,` right after `self`, settings lines are deleted whole, and `{% if %}` keeps Django's spacing.

## Suppressing findings

- Inline, with a reason: `# django-modernize: keep django-index-together — the 4.2 LTS release is still supported` in Python, or `{# django-modernize: keep django-ifequal — the shared theme targets 3.2 #}` in templates. A keep without a reason is reported as an error.
- Project-wide in `.django-modernize.toml`:

  ```toml
  disable = ["django-removed-settings"]
  exclude = ["legacy/**"]

  [keep."django-pytz"]
  reason = "a third-party library still requires pytz objects"

  [[keep-entry]]            # written by `--write-keep --reason "..."`
  rule = "django-ifequal"
  file = "blog/templates/blog/archive.html"
  fingerprint = "7f98994d7f98994d"
  reason = "initial adoption baseline"
  ```

- Ruff: findings whose passport maps a `same-fix` Ruff lint are hidden when that lint is suppressed with `# noqa` or `[tool.ruff.lint] ignore`; `--ruff-messages ruff.json` removes sites Ruff already fixed in the same run.

## Exit codes and formats

| Code | Meaning |
| --- | --- |
| `0` | clean (no unsuppressed findings) |
| `1` | findings reported (`--check`) |
| `2` | usage / config / catalog / VCS error |

Formats: `text` (default, `format 1` header), `compact` (`file:line:col: rule [since X, Applicability, fingerprint] old -> new`), `github` (`::warning file=…,line=…::` annotations, templates included), and Ruff-shaped `json` lines ending in a `modernize-summary` record (with `template_files_scanned`).

## Use as an AI agent skill / plugin

The repository is itself a plugin for Claude Code / Codex-style agents:

```sh
claude plugin marketplace add inzgiba/django-modernize
claude plugin install django-modernize@django-modernize
```

The `django-modern-guidelines` skill triggers before writing or refactoring Django code, templates, or settings and after editing (verification), keeps context small (compact index → batched `explain` → `--diff`), and documents the `check` / `keep-when` nuances an agent must respect.

## Repository layout

```
src/django_modernize/
  flavor.py              the tool flavor (Django axis 3.2–6.1, Python axis, CLI name)
  inventory_data.py      curated release inventory 3.2 … 6.1 (source of catalog/inventory)
  rules/                 detectors: AST (encoding, urls, http, models, timezones, settings), template, pyproject
  catalog/               Open Knowledge Catalog (symlinked as ./catalog)
    entries/*.toml       rule passports (C1 / C3 / C4)
    inventory/*.toml     release inventories rendered by `xtask --flavor django inventory`
    triage.toml          upstream change → rule ledger
    pyproject-rules.toml, text-rules.toml
    fixtures/<id>.py     paired legacy/modern fixtures (Python and .html) with #~ markers
skills/django-modern-guidelines/SKILL.md
plugin.json, .claude-plugin/, .agents/plugins/
tests/                   CLI integration tests
```

## Contributing

- New rules start with the primary source (release note / docs link) in `inventory_data.py`; `uv run xtask --flavor django inventory` regenerates the inventories and triage ledger. `uv run xtask --flavor django check-catalog` enforces passport ↔ detector ↔ fixture parity, marker positions, byte-exact fix reproduction, idempotency, and compilation.
- Verification before any change: `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q`, `uv run xtask --flavor django check-catalog`, `uv run django-modernize --check --format compact`.
- The engine lives in [`python-modernize`](https://github.com/inzgiba/python-modernize); local development expects both checkouts side by side.

## License

Dual-licensed under MIT or Apache-2.0, at your option (`LICENSE-MIT`, `LICENSE-APACHE`).
