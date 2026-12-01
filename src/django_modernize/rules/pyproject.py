"""Structural ``pyproject.toml`` detectors for Django projects (``catalog/pyproject-rules.toml``)."""

from python_modernize.engine.manifest_rules import ManifestEmission
from python_modernize.engine.pep508 import parse_requirement
from python_modernize.engine.version import SpecifierSet, Version

# Django release -> minimum / maximum Python (per-version "Python compatibility" tables).
# A `django>=X` requirement admits every later release, so the *floor* of the lowest allowed
# release decides the minimum Python, and a `django<Y` cap decides the maximum.
FLOORS: tuple[tuple[Version, Version], ...] = (
    (Version((3, 2)), Version((3, 6))),
    (Version((4, 0)), Version((3, 8))),
    (Version((5, 0)), Version((3, 10))),
    (Version((6, 0)), Version((3, 12))),
)
CEILINGS: tuple[tuple[Version, Version], ...] = (
    (Version((3, 2)), Version((3, 10))),
    (Version((4, 0)), Version((3, 10))),
    (Version((4, 1)), Version((3, 11))),
    (Version((4, 2)), Version((3, 12))),
    (Version((5, 1)), Version((3, 13))),
    (Version((5, 2)), Version((3, 14))),
    (Version((6, 1)), Version((3, 15))),
)


def _floor_for(version: Version) -> Version:
    floor = FLOORS[0][1]
    for since, py in FLOORS:
        if version >= since:
            floor = py
    return floor


def _ceiling_for(version: Version) -> Version:
    ceiling = CEILINGS[0][1]
    for since, py in CEILINGS:
        if version >= since:
            ceiling = py
    return ceiling


def _django_requirements(ctx) -> list:
    deps = ctx.table_data("project", "dependencies") or []
    out = []
    for raw in deps:
        if not isinstance(raw, str):
            continue
        req = parse_requirement(raw)
        if req is not None and req.name == "django":
            out.append((raw, req))
    return out


def django_python_floor(ctx) -> list[ManifestEmission]:
    """The declared Django range allows a release whose Python floor is above `requires-python`."""
    requires_key = ctx.index.get("project", "requires-python")
    if requires_key is None:
        return []
    requires_text = ctx.segment(requires_key).strip().strip("\"'")
    py_floor = SpecifierSet.parse(requires_text).minimum()
    if py_floor is None:
        return []
    deps_key = ctx.index.get("project", "dependencies")
    out: list[ManifestEmission] = []
    for raw, req in _django_requirements(ctx):
        low = SpecifierSet.parse(str(req.specifier)).minimum()
        if low is None:
            out.append(
                ManifestEmission(
                    (deps_key.value_start, deps_key.value_end)
                    if deps_key
                    else (requires_key.value_start, requires_key.value_end),
                    message=f"`Django` requirement `{raw}` has no lower bound; pin `Django>=X.Y` so the Python floor can be checked",
                    scope_chain="project.dependencies",
                )
            )
            continue
        needed = _floor_for(low)
        if py_floor < needed:
            out.append(
                ManifestEmission(
                    (requires_key.value_start, requires_key.value_end),
                    message=f"`Django>={low}` requires Python {needed}+ but `requires-python` is `{requires_text}`: raise the floor or lower the Django range",
                    replacement=f'">={needed}"',
                    edits=_replace_value(requires_key, f'">={needed}"'),
                    check_notes=[
                        "verify dropping the older interpreters is acceptable for this project"
                    ],
                    scope_chain="project.requires-python",
                )
            )
    return out


def _highest_allowed(spec: SpecifierSet) -> Version | None:
    """The newest release series a specifier admits, when it has an upper / exact bound.

    ``<5.1`` -> ``5.0``; ``<5`` -> ``4.99`` (the last 4.x); ``<=5.0`` / ``==5.0.*`` -> ``5.0``.
    """
    best: Version | None = None
    for clause in spec.clauses:
        if clause.version is None:
            continue
        major, minor = clause.version.major, clause.version.minor
        if clause.op == "<":
            candidate = Version((major, minor - 1)) if minor > 0 else Version((major - 1, 99))
        elif clause.op in ("<=", "==", "===", "~="):
            candidate = clause.version.series(2)
        else:
            continue
        best = candidate if best is None else min(best, candidate)
    return best


def django_python_ceiling(ctx) -> list[ManifestEmission]:
    """A `Django<Y` cap excludes every release that supports the project's minimum Python."""
    requires_key = ctx.index.get("project", "requires-python")
    if requires_key is None:
        return []
    requires_text = ctx.segment(requires_key).strip().strip("\"'")
    py_floor = SpecifierSet.parse(requires_text).minimum()
    if py_floor is None:
        return []
    deps_key = ctx.index.get("project", "dependencies")
    out: list[ManifestEmission] = []
    for raw, req in _django_requirements(ctx):
        spec = SpecifierSet.parse(str(req.specifier))
        highest = _highest_allowed(spec)
        if highest is None:
            continue
        ceiling = _ceiling_for(highest)
        if py_floor > ceiling:
            out.append(
                ManifestEmission(
                    (deps_key.value_start, deps_key.value_end)
                    if deps_key
                    else (requires_key.value_start, requires_key.value_end),
                    message=f"`Django {req.specifier}` caps Django at {highest}, whose newest supported Python is {ceiling}, but `requires-python` is `{requires_text}`: raise or drop the cap",
                    scope_chain="project.dependencies",
                    sketch=raw,
                )
            )
    return out


def django_lower_bound(ctx) -> list[ManifestEmission]:
    """Report a `Django` requirement without a lower bound."""
    key = ctx.index.get("project", "dependencies")
    if key is None:
        return []
    out: list[ManifestEmission] = []
    for raw, req in _django_requirements(ctx):
        if SpecifierSet.parse(str(req.specifier)).minimum() is None:
            span = ctx.index.get("project", "dependencies")
            out.append(
                ManifestEmission(
                    (span.value_start, span.value_end)
                    if span
                    else (key.value_start, key.value_end),
                    message=f"`Django` requirement `{raw}` has no lower bound; declare `Django>=X.Y` so the supported range is explicit",
                    scope_chain="project.dependencies",
                    sketch=raw,
                )
            )
    return out


def _replace_value(key, text: str) -> tuple:
    from python_modernize.engine.rule import Edit

    return (
        Edit(key.value_start, key.value_end, text, "align requires-python with the Django floor"),
    )


DETECTORS = {
    "django_python_floor": django_python_floor,
    "django_python_ceiling": django_python_ceiling,
    "django_lower_bound": django_lower_bound,
}
