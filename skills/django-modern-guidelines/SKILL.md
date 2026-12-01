---
name: django-modern-guidelines
description: Consults the version-accurate Django modernization catalog (`django-modernize guidelines` + `explain`) before writing or refactoring Django code, templates, or settings (removed APIs, async ORM, STORAGES, lifespan-style signatures, CSP, tasks, MAILERS) and verifies changed lines — including `.html` templates — with `django-modernize --diff` after editing.
---

# Django Modern Guidelines (`django-modernize`)

Use this three-step progressive-disclosure workflow whenever writing new Django code, upgrading a project's `Django` requirement, reviewing a Django PR, or touching `settings.py`, models, URLs, or templates. It keeps context small while covering **the whole Django 3.2 – 6.1 modernization surface** — AST-detectable idioms in Python (`C1`, `C3`), template idioms (`{% ifequal %}`, `length_is`, `{% load staticfiles %}`, GET logout links), `settings.py` rules, *and* the guideline-only idioms (`C4`) a syntax scanner cannot prove. Every rule is gated on the project's **declared `Django>=` range** (and Python floor), so a project on `Django>=4.2` is never told to use `MAILERS` (6.1) or that `save()` is keyword-only (6.0).

Requires the `django-modernize` CLI (`django-modernize --version`). If it is not installed yet, install it with `uv tool install django-modernize` (or `pipx install django-modernize`); it analyzes projects targeting Python 3.6+ / Django 3.2+ without installing Django.

## Step 1 — Load the Compact Index (Before Writing Code)

Run `django-modernize guidelines list` inside the target project so the declared `Django` requirement (or `--assume-django-version`) and `requires-python` select the applicable entries. Start with `--impact high --format compact` to stay compact and avoid extra tool turns:

```sh
django-modernize guidelines list --impact high --format compact
```

- When upgrading across a window of releases, filter with `--since 5.0` (database defaults, generated columns, async auth) or `--since 6.0` (CSP, template partials, background tasks, keyword-only `save()`).
- For the type-wall idioms (`async` ORM / views, `LoginRequiredMiddleware`, `CompositePrimaryKey`, `MAILERS`, fetch modes), inspect `--class c4 --impact high --format compact`.
- Machine-readable output is available via `--format json`.

## Step 2 — Pull Full Details in One Batched Call

Select the 3–8 rule IDs relevant to the code you are about to write or review, then fetch **all** of their before/after examples, behavioral edge cases, migration notes, `keep-when` notes, and upstream release-note links in **a single batched call**:

```sh
django-modernize explain django-removed-settings django-index-together django-ifequal django-save-positional-args django-storages django-async-orm
```

Apply the modern forms directly while respecting each rule's `When to keep old form` and `What to check` notes (for example: `Meta.indexes` needs `makemigrations`, `CICharField` needs a case-insensitive collation first, and `log_deletions()` receives a queryset instead of a single object).

## Step 3 — Verify Changed Lines Once After Editing

After making edits, run the fast read-only scanner on your diff — it covers Python sources **and `.html` templates** and never touches the working tree or `.git/index`; batch it with `pytest` / `ruff check` to minimize round-trips:

```sh
django-modernize --diff --format compact
```

- Scope a PR branch strictly to its diff with `django-modernize --diff <base> --format compact` (e.g. `--diff main`).
- Apply machine-applicable fixes transactionally with `django-modernize --fix --verify` (syntax check by default; `--verify-cmd "python manage.py test"` runs your suite) and roll back automatically on failure. Settings removals, `index_together`, `pytz`, and the `CI*` fields are `MaybeIncorrect`: pass `--allow-maybe-incorrect` once the `check` notes have been read, and run `makemigrations` after schema-affecting fixes.
- If a site is intentionally kept (a historical migration, a project that still supports Django < 4.2), add a reasoned inline keep — `# django-modernize: keep <rule-id> — <reason>` in Python, `{# django-modernize: keep <rule-id> — <reason> #}` in templates — or record it in `.django-modernize.toml` via `--write-keep --reason "..."`.
- If a rule did not fire where expected, inspect the exact rejection gate with `django-modernize why <rule-id> <file>:<line>` (works for template rules too). The usual answer is the version gate: the declared `Django>=` range still allows releases where the idiom is valid — raise the lower bound or pass `--assume-django-version`.
- For CI enforcement, run `django-modernize --diff origin/main --check` (exits `0` clean, `1` findings, `2` error).
