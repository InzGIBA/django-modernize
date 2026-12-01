# Development Guidelines (`AGENTS.md`)

`django-modernize` is a Django modernization knowledge catalog, AI agent skill, and fast read-only scanner built on the `python-modernize` **engine** (the sibling repository `../python-modernize`, a zero-dependency stdlib-only package). It knows Django **3.2 – 6.1** across three source-level tracks: Python (AST), templates (`track = "template"`), and `pyproject.toml` / text files.

## Repository Structure

- `src/django_modernize/flavor.py` — the `ToolFlavor`: primary version axis `django` (`--assume-django-version`, coverage 3.2 – 6.1), secondary axis `python`, package/catalog/rules locations, CLI name.
- `src/django_modernize/rules/` — executable detectors bound 1:1 to passports by `id`:
  - `encoding_translation.py` (`django-force-text`, `django-ugettext`), `urls.py` (`django-conf-urls-url`, `django-re-path-to-path`), `http.py` (`django-is-ajax`), `models.py` (`NullBooleanField`, `index_together`, `CI*` fields, `CheckConstraint`, `save()` / `Signer` positional arguments, `nulls_first=False`, `format_html`, `finders.find`, aggregate `ordering`), `timezones.py` (`timezone.utc`, `pytz`, `is_dst`), `settings_rules.py` (removed / transitional settings, removed imports, renamed assertions, `log_deletion`, `cached_property(name=)`, `get_storage_class`, mail positional arguments) — `track = "ast"`;
  - `template_rules.py` (`django-ifequal`, `django-ifnotequal`, `django-length-is`, `django-logout-get`, `django-load-staticfiles`) — `track = "template"` (`TemplateRule` subclasses visiting `{% tag %}` / `|filter` tokens);
  - `pyproject.py` (`django_python_floor`, `django_python_ceiling`, `django_lower_bound` detectors) — `catalog/pyproject-rules.toml`;
  - `_util.py` (Django symbol resolution, import-aware rename / spelling helpers, keyword-argument edit planning, settings-file detection).
- `src/django_modernize/inventory_data.py` — the curated release inventory for Django 3.2, 4.0, 4.1, 4.2, 5.0, 5.1, 5.2, 6.0, 6.1 (`(slug, kind, summary, docs, items)` records derived from the official release notes and the per-version Python compatibility tables). `uv run xtask --flavor django inventory` renders it into `catalog/inventory/*.toml` and regenerates `catalog/triage.toml`.
- `src/django_modernize/catalog/` (symlinked as `catalog/` at the repository root) — `entries/3.2-4.2.toml` + `entries/5.0-6.1.toml` passports, `inventory/*.toml`, `triage.toml`, `pyproject-rules.toml`, `text-rules.toml`, and paired `fixtures/<id>.py` / `<id>.html` with `<id>.fixed.*` twins.
- `skills/django-modern-guidelines/SKILL.md` — the user-facing agent skill (symlinked into `.agents/skills/` and packaged by `.claude-plugin/`, `.agents/plugins/`, and `plugin.json`).
- `tests/` — pytest suite (CLI integration over temporary Django projects: gating by declared `Django>=` range, settings / model / URL / template rules, template keeps, `--fix` transactionality across `.py` and `.html`, diff scoping, `explain` / `why` / `guidelines`).

## Toolchain & Dependency Constraints

- **Runtime**: Python `>=3.11`; the only dependency is `python-modernize` (stdlib only). Never add runtime dependencies. Local development resolves the engine from `../python-modernize` via `[tool.uv.sources]`; release builds use the PyPI requirement.
- **Development**: `uv` (`uv sync`), `pytest`, `ruff`. The xtask used for catalog maintenance lives in the engine checkout (`uv run xtask --flavor django …`; `--flavor` must precede the subcommand).
- **Engine changes**: detector needs that the engine cannot express are fixed in `python-modernize`, never worked around here (the template track itself was added that way); engine PRs must keep every flavor's `check-catalog` green.
- **Language & License**: All code, diagnostics, documentation, comments, and rule explanations are written in English. Dual-licensed under `MIT OR Apache-2.0`.

## Required Verification Commands

Run all checks before completing any change (from this directory):

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
uv run xtask --flavor django check-catalog
uv run django-modernize --check --format compact          # dogfood: clean on its own sources
```

## Catalog Authoring Principles

- Derive every rule from primary upstream sources: `docs.djangoproject.com/en/stable/releases/<version>/` for the exact version (deprecation *and* removal), the "Python compatibility" table for the interpreter floors, and the reference docs for the modern spelling. Never guess a version — if the release notes do not state it, the rule does not ship.
- `since` is the **Django** version from which the modern form is valid (or the removal version for `C1` rules); `requires` lists the inventory record(s) that justify it (`since` must equal the newest one — put later removals in `see-also`); `py-since` only when the modern form needs a newer interpreter. A rule fires only when the project's declared `Django>=` lower bound (or `--assume-django-version`) is at or after `since`; rules that cover several settings / names with different removal releases gate each item *inside* the detector and name the release in the message.
- Every executable rule needs a 1:1 detector, a fixture with `#//@ python: X.Y` / `#//@ django: X.Y` directives (`#//@ as: settings.py` for name-sensitive rules), at least one `#~ <id>` marker per expected finding and unmarked negative twins, and a `<id>.fixed.*` twin whenever it emits replacements. Template fixtures mark whole lines with `{#~ id #}` comments placed *above* the line they describe. `uv run xtask --flavor django check-catalog` enforces marker positions, byte-for-byte fix reproduction, idempotency, and compilation.
- Prefer exact rewrites (`C1`) over checks (`C3`); a detector must call `ctx.reject(node, reason)` on every early return so `why` can explain a missing finding. Never weaken the `MachineApplicable` preconditions to make a fixture pass — a rewrite that needs a migration, a collation, or a caller change is `MaybeIncorrect` with a `check` note.
- Fixes are written the way a careful Django developer would: imports move to `django.urls` / `django.utils.safestring`, aliases are kept (`gettext_lazy as _`), `path()` patterns lose their `^` / `$` anchors, settings lines are deleted whole, and `{% if %}` keeps Django's spacing.
- Do not commit untracked local scratch directories or ignored paths (`specs/`, `.venv/`, `dist/`).
