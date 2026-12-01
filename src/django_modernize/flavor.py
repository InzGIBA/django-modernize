"""The ``django-modernize`` flavor: Django 3.2 – 6.1 as the primary axis, Python as secondary."""

from python_modernize.engine.flavor import PYTHON_AXIS, ToolFlavor, VersionAxis
from python_modernize.engine.version import Version

DJANGO_COVERS = (Version((3, 2)), Version((6, 1)))

FLAVOR = ToolFlavor(
    name="django-modernize",
    package="django_modernize",
    version="0.1.0",
    subject="Django",
    primary_axis=VersionAxis(
        "django", "Django", "framework", "Django", "--assume-django-version", DJANGO_COVERS
    ),
    secondary_axes=(PYTHON_AXIS,),
    guidelines_title="django-modern-guidelines",
    docs_url="https://github.com/inzgiba/django-modernize",
    code_prefix="django_modernize",
)

__all__ = ["DJANGO_COVERS", "FLAVOR"]
