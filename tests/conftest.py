"""Shared helpers for CLI integration tests: build throw-away Django projects and run the tool in-process."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
from collections.abc import Sequence
from pathlib import Path

import pytest
from python_modernize.engine.app import run_cli

from django_modernize.flavor import FLAVOR

# Settings, models and a template as a Django 3.2 / 4.0-era project would have them.
LEGACY_SETTINGS = """from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

USE_L10N = True
USE_TZ = True
CSRF_COOKIE_MASKED = True
PASSWORD_RESET_TIMEOUT_DAYS = 3
DEFAULT_FILE_STORAGE = "storages.backends.s3.S3Boto3Storage"
"""

LEGACY_MODELS = '''"""Legacy-style Django models used by the integration tests."""
from django.db import models
from django.utils.encoding import force_text
from django.utils.translation import ugettext_lazy as _


class Post(models.Model):
    title = models.CharField(max_length=100)
    featured = models.NullBooleanField(default=None)

    class Meta:
        index_together = [["title", "featured"]]

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        self.title = force_text(self.title)
        super().save(force_insert, force_update, using, update_fields)


class Tag(models.Model):
    name = models.CharField(max_length=50, choices=_(("a", "A"), ("b", "B")))
'''

LEGACY_URLS = """from django.conf.urls import url
from django.http import HttpResponse


def home(request):
    if request.is_ajax():
        return HttpResponse("json")
    return HttpResponse("html")


urlpatterns = [
    url(r"^$", home),
]
"""

LEGACY_TEMPLATE = """{% load staticfiles %}
{% for post in posts %}
  {% ifequal post.status 'draft' %}<s>{{ post.title }}</s>{% endifequal %}
  {% if post.title|length_is:"4" %}short{% endif %}
{% endfor %}
"""


class _Stdin:
    def __init__(self, text: str = "") -> None:
        self.text = text

    def read(self) -> str:
        return self.text


class Output:
    def __init__(self) -> None:
        self.chunks: list[str] = []
        self.errors: list[str] = []

    def write(self, text: str) -> int:
        self.chunks.append(text)
        return len(text)

    def write_error(self, text: str) -> int:
        self.errors.append(text)
        return len(text)

    def flush(self) -> None:
        return None

    @property
    def text(self) -> str:
        return "".join(self.chunks)

    @property
    def stderr(self) -> str:
        return "".join(self.errors)

    @property
    def lines(self) -> list[str]:
        return self.text.splitlines()


def run(args: Sequence[str], *, stdin: str = "", cwd: Path | None = None) -> tuple[int, Output]:
    out = Output()
    previous = Path.cwd()
    if cwd is not None:
        os.chdir(cwd)
    try:
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = run_cli(FLAVOR, list(args), stdin=_Stdin(stdin), stdout=out)
        out.errors.append(err.getvalue())
    finally:
        os.chdir(previous)
    return code, out


def make_project(
    root: Path,
    *,
    python: str = ">=3.10",
    deps: tuple[str, ...] = ("Django>=4.2",),
    extra_pyproject: str = "",
    settings: str = LEGACY_SETTINGS,
    models: str = LEGACY_MODELS,
    urls: str = LEGACY_URLS,
    template: str = LEGACY_TEMPLATE,
) -> Path:
    (root / "blog").mkdir(parents=True)
    (root / "blog" / "__init__.py").write_text("", encoding="utf-8")
    (root / "blog" / "models.py").write_text(models, encoding="utf-8")
    (root / "blog" / "urls.py").write_text(urls, encoding="utf-8")
    if template:
        (root / "blog" / "templates" / "blog").mkdir(parents=True)
        (root / "blog" / "templates" / "blog" / "archive.html").write_text(
            template, encoding="utf-8"
        )
    (root / "settings.py").write_text(settings, encoding="utf-8")
    deps_text = "".join(f'    "{d}",\n' for d in deps)
    (root / "pyproject.toml").write_text(
        '[project]\nname = "sample"\nversion = "0.1.0"\n'
        f'requires-python = "{python}"\n'
        + ("dependencies = [\n" + deps_text + "]\n" if deps_text else "")
        + extra_pyproject,
        encoding="utf-8",
    )
    return root


def git(root: Path, *args: str) -> str:
    env = dict(
        os.environ,
        GIT_AUTHOR_NAME="t",
        GIT_AUTHOR_EMAIL="t@example.com",
        GIT_COMMITTER_NAME="t",
        GIT_COMMITTER_EMAIL="t@example.com",
    )
    proc = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, env=env, check=False
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def json_lines(out: Output) -> list[dict]:
    return [json.loads(line) for line in out.lines if line.strip()]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return make_project(tmp_path / "sample")
