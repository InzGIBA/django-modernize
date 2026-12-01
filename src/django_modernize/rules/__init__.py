"""Executable rule detectors for Django (bound 1:1 to passports by ``id``).

``track = "ast"`` passports map to :class:`~python_modernize.engine.rule.Rule` subclasses in the
``*_rules`` / ``models`` / ``urls`` / ``http`` / ``timezones`` modules; ``track = "template"``
passports map to :class:`~python_modernize.engine.template.TemplateRule` subclasses in
``template_rules``.  Importing this package registers every detector.
"""

from python_modernize.engine.rule import Rule, registered_rules
from python_modernize.engine.template import TemplateRule, registered_template_rules

from django_modernize.rules import (  # noqa: F401  (importing registers the rules)
    encoding_translation,
    http,
    models,
    settings_rules,
    template_rules,
    timezones,
    urls,
)

__all__ = ["Rule", "TemplateRule", "all_rules", "all_template_rules", "registered_rules"]


def all_rules() -> list[Rule]:
    return registered_rules("django_modernize")


def all_template_rules() -> list[TemplateRule]:
    return registered_template_rules("django_modernize")
