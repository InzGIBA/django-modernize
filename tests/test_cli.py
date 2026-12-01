"""CLI integration tests for django-modernize: scanning (AST + template tracks), formats, gating, fixes."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

from tests.conftest import git, json_lines, make_project, run


def _sites(out) -> list[str]:
    return [line for line in out.lines if re.match(r"\S+:\d+:\d+: [a-z0-9-]+ \[", line)]


def _at(project: Path, *args: str) -> str:
    return run(["--format", "compact", *args], cwd=project)[1].text


# ---------------------------------------------------------------- scan / formats
def test_scan_is_read_only_and_reports_expected_rules(project: Path) -> None:
    before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
    code, out = run(["--format", "compact"], cwd=project)
    assert code == 0
    for rule in (
        "django-removed-settings",
        "django-nullboolean-field",
        "django-index-together",
        "django-force-text",
        "django-ugettext",
        "django-conf-urls-url",
        "django-is-ajax",
        "django-load-staticfiles",
        "django-ifequal",
        "django-length-is",
    ):
        assert rule in out.text, rule
    # gated out: the project declares `Django>=4.2`
    assert "django-save-positional-args" not in out.text
    assert "blog/templates/blog/archive.html:3:3: django-ifequal" in out.text
    # `USE_TZ = True` only becomes redundant in 5.0: it stays silent at the 4.2 floor.
    assert out.text.endswith("summary: 14 sites in 10 rules; Ruff messages not supplied\n")
    assert {p: p.read_bytes() for p in project.rglob("*") if p.is_file()} == before


def test_text_report_layout(project: Path) -> None:
    code, out = run([], cwd=project)
    assert code == 0
    lines = out.lines
    assert lines[0] == "format 1"
    assert lines[1].startswith(
        "basis: sample Python 3.10 (pyproject.toml requires-python), Django 4.2"
    )
    assert "Django 3.2-6.1" in lines[1]
    assert any(line.startswith("django-ifequal  since 4.0  1 site") for line in lines)
    assert "MachineApplicable" in out.text and "DiagnosticOnly" in out.text
    assert lines[-1].startswith("summary: ")


def test_check_exit_codes(project: Path) -> None:
    assert run(["--check"], cwd=project)[0] == 1
    assert run(["--check", "--rule", "django-async-orm"], cwd=project)[0] == 0  # guideline-only
    assert run(["--rule", "does-not-exist"], cwd=project)[0] == 2
    assert run(["--write-keep"], cwd=project)[0] == 2
    assert run(["--fix", "--check"], cwd=project)[0] == 2
    assert run(["--diff", "-", "--ruff-messages", "-"], cwd=project)[0] == 2


def test_version_gate_follows_django_floor(project: Path) -> None:
    old = _at(project, "--assume-django-version", "3.2")
    assert "archive.html:1:1: django-load-staticfiles" in old  # the 3.1 removal is the floor rule
    assert "django-force-text" not in old and "django-ifequal" not in old
    assert "summary: 1 site" in old
    new = _at(project, "--assume-django-version", "6.1")
    assert "blog/models.py:16:22: django-save-positional-args" in new
    assert (
        "settings.py:6:1: django-removed-settings" in new
    )  # USE_TZ = True is the default since 5.0
    text_report = run(["--assume-django-version", "6.1"], cwd=project)[1].text
    assert "was removed in Django 5.1" in text_report  # each setting names its removal release
    (project / "settings.py").write_text(
        (project / "settings.py").read_text(encoding="utf-8")
        + 'EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"\nADMINS = [("Admin", "a@example.com")]\n',
        encoding="utf-8",
    )
    at_6 = _at(project, "--assume-django-version", "6.1")
    assert "settings.py:10:1: django-removed-settings" in at_6  # EMAIL_BACKEND (6.1)
    assert "settings.py:11:1: django-removed-settings" in at_6  # ADMINS (6.0)
    assert "EMAIL_BACKEND" not in _at(project)  # 4.2: not yet deprecated


def test_json_lines_are_ruff_shaped_with_summary(project: Path) -> None:
    _, out = run(["--format", "json"], cwd=project)
    records = json_lines(out)
    summary = records[-1]
    assert (
        summary["reason"] == "modernize-summary" and summary["sites_reported"] == len(records) - 1
    )
    first = records[0]
    assert first["code"].startswith("django_modernize::")
    assert len(first["modernize"]["fingerprint"]) == 16
    assert summary["covers"]["django"] == ["3.2", "6.1"]
    assert summary["basis"][0]["versions"] == {"python": "3.10", "django": "4.2"}
    assert summary["stats"]["template_files_scanned"] == 1
    template = [r for r in records[:-1] if r["filename"].endswith(".html")]
    assert len(template) == 3  # load-staticfiles, ifequal, length_is


def test_github_annotations_cover_templates(project: Path) -> None:
    _, out = run(["--format", "github"], cwd=project)
    assert "::warning file=blog/templates/blog/archive.html,line=3,col=3," in out.text
    assert ",title=django-ifequal::" in out.text


# ---------------------------------------------------------------- template track
def test_template_rules_scan_why_and_fix(project: Path) -> None:
    _, out = run(
        [
            "--format",
            "compact",
            "--rule",
            "django-ifequal,django-ifnotequal,django-length-is,django-load-staticfiles,django-logout-get",
        ],
        cwd=project,
    )
    assert [
        line.split(": ", 1)[0] + ": " + line.split(": ", 1)[1].split(" [", 1)[0]
        for line in _sites(out)
    ] == [
        "blog/templates/blog/archive.html:1:1: django-load-staticfiles",
        "blog/templates/blog/archive.html:3:3: django-ifequal",
        "blog/templates/blog/archive.html:4:20: django-length-is",
    ]
    _, hit = run(["why", "django-ifequal", "blog/templates/blog/archive.html:3"], cwd=project)
    assert (
        "MATCHED on line 3:3 [MachineApplicable] -> `{% if post.status == 'draft' %}`" in hit.text
    )
    assert ", Django 4.2, template" in hit.text
    _, miss = run(["why", "django-ifequal", "blog/templates/blog/archive.html:2"], cwd=project)
    assert "MATCHED" not in miss.text and "has `for post in posts`" in miss.text


def test_inline_keep_in_template_needs_a_reason(tmp_path: Path) -> None:
    project = make_project(
        tmp_path / "sample",
        template=(
            "{% load staticfiles %}\n"
            "{# django-modernize: keep django-ifequal — the 3.2 theme still renders this partial #}\n"
            "{% ifequal a b %}x{% endifequal %}\n"
            "{% ifnotequal a b %}y{% endifnotequal %}\n"
        ),
    )
    _, out = run(["--rule", "django-ifequal,django-ifnotequal", "--format", "compact"], cwd=project)
    assert "django-ifequal" not in out.text and "django-ifnotequal" in out.text
    assert "suppressed by keep: 1 site" in out.text
    (project / "blog" / "templates" / "blog" / "archive.html").write_text(
        "{# django-modernize: keep django-ifequal #}\n{% ifequal a b %}x{% endifequal %}\n",
        encoding="utf-8",
    )
    _, out = run(["--rule", "django-ifequal", "--format", "compact"], cwd=project)
    assert "archive.html:2:1: django-ifequal" in out.text and "missing a reason" in out.text


# ---------------------------------------------------------------- suppression / config
def test_config_disable_enable_and_unknown_rule_warning(project: Path) -> None:
    (project / ".django-modernize.toml").write_text(
        'disable = ["django-ifequal", "not-a-rule"]\nexclude = ["settings.py"]\n', encoding="utf-8"
    )
    _, out = run(["--format", "compact"], cwd=project)
    assert "django-ifequal" not in out.text and "settings.py" not in out.text
    assert "unknown rule `not-a-rule` in `.django-modernize.toml`" in out.text
    _, enabled = run(["--format", "compact", "--enable", "django-ifequal"], cwd=project)
    assert "django-ifequal" in enabled.text


def test_write_keep_then_check_is_clean(project: Path) -> None:
    count = len(_sites(run(["--format", "compact"], cwd=project)[1]))
    code, out = run(["--write-keep", "--reason", "initial adoption baseline"], cwd=project)
    assert code == 0 and f"wrote {count} new keep entries" in out.text
    config = (project / ".django-modernize.toml").read_text(encoding="utf-8")
    assert "[[keep-entry]]" in config and 'reason = "initial adoption baseline"' in config
    assert run(["--check"], cwd=project)[0] == 0


def test_required_version_mismatch_is_a_config_error(project: Path) -> None:
    (project / ".django-modernize.toml").write_text('required-version = "9.9"\n', encoding="utf-8")
    assert run([], cwd=project)[0] == 2


# ---------------------------------------------------------------- diff scoping
def test_diff_working_tree_and_revision(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "init")
    template = project / "blog" / "templates" / "blog" / "archive.html"
    template.write_text(
        template.read_text(encoding="utf-8")
        .replace("{% ifequal post.status 'draft' %}", "{% if post.status == 'draft' %}", 1)
        .replace("{% endifequal %}", "{% endif %}", 1),
        encoding="utf-8",
    )
    git(project, "add", "-A")
    git(project, "commit", "-qm", "ifequal")
    template.write_text(
        template.read_text(encoding="utf-8").replace(
            "{% load staticfiles %}",
            "{% load staticfiles %}\n{% ifequal a b %}late{% endifequal %}",
            1,
        ),
        encoding="utf-8",
    )
    git(project, "add", "-A")
    git(project, "commit", "-qm", "legacy helper")
    assert (
        _sites(run(["--diff", "--format", "compact", "--rule", "django-ifequal"], cwd=project)[1])
        == []
    )
    _, rev = run(
        ["--diff", "HEAD~1", "--format", "compact", "--rule", "django-ifequal"], cwd=project
    )
    assert re.search(r"blog/templates/blog/archive.html:2:1: django-ifequal", rev.text)
    _, stdin = run(
        ["--diff", "-", "--format", "compact", "--rule", "django-ifequal"],
        stdin=git(project, "diff", "-U0", "HEAD~1", "HEAD"),
        cwd=project,
    )
    assert re.search(r"archive.html:2:1: django-ifequal", stdin.text)


# ---------------------------------------------------------------- fix
def test_fix_requires_clean_git_tree(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "init")
    (project / "blog" / "models.py").write_text(
        (project / "blog" / "models.py").read_text(encoding="utf-8") + "\nDIRTY = 1\n",
        encoding="utf-8",
    )
    code, out = run(["--fix"], cwd=project)
    assert code == 2 and "refusing to run `--fix` on a dirty Git working tree" in out.stderr
    assert run(["--fix", "--dry-run"], cwd=project)[0] == 0


def test_fix_applies_machine_applicable_then_maybe_incorrect(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "init")
    code, out = run(["--fix", "--verify"], cwd=project)
    assert code == 0, out.stderr
    assert "verified: syntax check of 3 file(s) passed" in out.text  # models, urls, template
    models = (project / "blog" / "models.py").read_text(encoding="utf-8")
    assert "models.BooleanField(null=True, default=None)" in models
    assert (
        "from django.utils.encoding import force_str" in models
        and "force_str(self.title)" in models
    )
    assert "from django.utils.translation import gettext_lazy as _" in models
    assert "index_together" in models  # MaybeIncorrect: waits for the flag
    urls = (project / "blog" / "urls.py").read_text(encoding="utf-8")
    assert urls.startswith("from django.urls import path\n") and 'path("", home)' in urls
    assert 'request.accepts("application/json")' in urls
    template = (project / "blog" / "templates" / "blog" / "archive.html").read_text(
        encoding="utf-8"
    )
    assert (
        template.startswith("{% load static %}\n") and "{% if post.status == 'draft' %}" in template
    )
    assert "{% endif %}" in template and "{% endifequal %}" not in template
    assert "USE_L10N" in (project / "settings.py").read_text(encoding="utf-8")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "machine fixes")
    code, out = run(["--fix", "--verify", "--allow-maybe-incorrect"], cwd=project)
    assert code == 0, out.stderr
    models = (project / "blog" / "models.py").read_text(encoding="utf-8")
    assert "indexes = [models.Index(fields=['title', 'featured'])]" in models
    settings = (project / "settings.py").read_text(encoding="utf-8")
    assert "USE_L10N" not in settings and "CSRF_COOKIE_MASKED" not in settings
    assert "PASSWORD_RESET_TIMEOUT = 3 * 60 * 60 * 24" in settings
    assert (
        "DEFAULT_FILE_STORAGE" in settings
    )  # diagnostic-only: stays until the Django floor is 5.1


def test_fix_rolls_back_when_verify_fails(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "init")
    template = project / "blog" / "templates" / "blog" / "archive.html"
    before = template.read_bytes()
    code, out = run(["--fix", "--verify-cmd", "false"], cwd=project)
    assert code != 0 and "rolled back" in out.stderr + out.text
    assert template.read_bytes() == before


# ---------------------------------------------------------------- pyproject / text rules
def test_pyproject_rules(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample", python=">=3.8", deps=("Django>=5.0",))
    text = _at(project)
    assert "pyproject-django-python-floor" in text  # 5.0 needs Python 3.10
    assert run(["--fix", "--allow-maybe-incorrect"], cwd=project)[0] == 0
    assert 'requires-python = ">=3.10"' in (project / "pyproject.toml").read_text(encoding="utf-8")

    capped = make_project(tmp_path / "capped", python=">=3.13", deps=("Django>=4.2,<5",))
    assert "pyproject-django-python-ceiling" in _at(capped)  # Django 4.2 stops at Python 3.12

    unbounded = make_project(tmp_path / "unbounded", deps=("Django",))
    text = _at(unbounded)
    assert "pyproject-django-lower-bound" in text and "pyproject-django-python-floor" in text


def test_text_rules_scan_requirements_and_scripts(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample")
    (project / "scripts").mkdir()
    (project / "scripts" / "deploy.sh").write_text(
        "#!/bin/sh\ndjango-admin.py collectstatic --noinput\n", encoding="utf-8"
    )
    (project / "requirements.txt").write_text("Django>=4.2\npytz\ncx_Oracle\n", encoding="utf-8")
    text = _at(project)
    assert "scripts/deploy.sh:2:1: django-admin-py" in text
    assert "requirements.txt:2:1: django-pytz-requirement" in text
    assert "django-cx-oracle" not in text  # deprecated in 5.0: gated at 4.2
    assert "requirements.txt:3:1: django-cx-oracle" in _at(
        project, "--assume-django-version", "5.0"
    )


def test_pyproject_toml_stays_valid_after_fix(tmp_path: Path) -> None:
    project = make_project(tmp_path / "sample", python=">=3.8", deps=("Django>=6.0",))
    assert "pyproject-django-python-floor" in _at(project)
    assert run(["--fix", "--allow-maybe-incorrect"], cwd=project)[0] == 0
    text = (project / "pyproject.toml").read_text(encoding="utf-8")
    tomllib.loads(text)
    assert 'requires-python = ">=3.12"' in text


# ---------------------------------------------------------------- explain / why / guidelines
def test_guidelines_filters_and_formats() -> None:
    _, compact = run(
        ["guidelines", "list", "--django", "5.1", "--impact", "high", "--format", "compact"]
    )
    assert compact.lines[0].startswith("django-modern-guidelines (")
    assert "django <= 5.1, python <= 3.11, impact = high" in compact.lines[0]
    assert any(line.startswith("django-async-orm [4.1,C4]") for line in compact.lines)
    assert not any(line.startswith("django-composite-primary-key") for line in compact.lines)
    _, text = run(["guidelines", "list", "--django", "4.0", "--class", "c1"])
    assert "hint: run `django-modernize explain" in text.text
    assert "django-force-text [4.0, C1" in text.text and "django-removed-settings" not in text.text
    _, js = run(["guidelines", "list", "--django", "6.1", "--format", "json"])
    rows = json.loads(js.text)
    assert rows and {"id", "since", "class", "impact", "track", "summary"} <= rows[0].keys()
    assert {row["id"] for row in rows if row["class"] == "C4"} >= {
        "django-csp",
        "django-mailers",
        "django-template-partials",
    }


def test_explain_multiple_ids_sections() -> None:
    _, out = run(
        [
            "explain",
            "django-ifequal",
            "django-save-positional-args",
            "pyproject-django-python-floor",
        ]
    )
    text = out.text
    assert text.count("\n---\n") == 2
    assert "Rule: django-ifequal (track: template, class: C1, impact: high)" in text
    assert "Minimum Django version: 4.0" in text
    assert "Behavioral differences:" in text and "docs:      https://docs.djangoproject.com" in text
    assert "Rule: pyproject-django-python-floor (track: pyproject)" in text
    assert run(["explain", "nope"])[0] == 2 and run(["explain"])[0] == 2


def test_why_reports_gates(project: Path) -> None:
    _, hit = run(["why", "django-is-ajax", "blog/urls.py:6"], cwd=project)
    assert "Tracing rule `django-is-ajax` at blog/urls.py:6" in hit.text
    assert "context: file = `blog/urls.py`, Python 3.10, Django 4.2" in hit.text
    assert re.search(r"Result: rule `django-is-ajax` MATCHED on line 6:\d+", hit.text)
    _, gated = run(["why", "django-save-positional-args", "blog/models.py:15"], cwd=project)
    assert (
        "rejected by version gate — rule `django-save-positional-args` requires Django 5.1"
        in gated.text
    )
    assert run(["why", "django-is-ajax"], cwd=project)[0] == 2
