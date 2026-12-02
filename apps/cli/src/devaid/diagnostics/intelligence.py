"""Unified local-first project intelligence report."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from devaid.analyzers.project import (
    _detect_frameworks,
    _detect_languages,
    _detect_package_managers,
    _read_manifest_text,
)
from devaid.diagnostics.audit import collect_project_audit
from devaid.diagnostics.code_intelligence import analyze_code
from devaid.diagnostics.health import _has_tests
from devaid.diagnostics.roadmap import license_inventory
from devaid.diagnostics.vulnerabilities import discover_dependencies


def calculate_project_intelligence(root: Path) -> dict[str, Any]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("project path must be an existing directory")

    manifest_text = _read_manifest_text(root)
    languages = _detect_languages(root)
    frameworks = _detect_frameworks(manifest_text)
    managers = _detect_package_managers(root)
    code = analyze_code(root)
    licenses = license_inventory(root)
    dependencies = discover_dependencies(root)
    audit = collect_project_audit(root)

    project_health = 100
    project_health -= sum(
        12 if item[0] == "HIGH" else 6 if item[0] == "MEDIUM" else 3
        for item in audit
    )
    project_health = max(0, min(100, project_health))

    dependency_health = 100
    if licenses["summary"]["unknown"]:
        dependency_health -= min(30, licenses["summary"]["unknown"] * 5)
    if licenses["summary"]["denied"]:
        dependency_health -= min(30, licenses["summary"]["denied"] * 10)
    dependency_health = max(0, min(100, dependency_health))

    recommendations: list[str] = []
    if len(code["complexFunctions"]) > 0:
        recommendations.append(
            f"{len(code['complexFunctions'])} overly complex function(s) need review"
        )
    if code["duplicateGroups"]:
        recommendations.append(
            f"{len(code['duplicateGroups'])} repeated code group(s) detected"
        )
    if licenses["summary"]["unknown"]:
        recommendations.append(
            f"{licenses['summary']['unknown']} dependency license(s) are unknown"
        )
    if dependencies:
        recommendations.append(
            f"{len(dependencies)} exact dependency version(s) are available for OSV review"
        )
    if not audit:
        recommendations.append("No common project audit problems detected")

    return {
        "project": root.name,
        "languages": languages,
        "frameworks": frameworks,
        "packageManagers": managers,
        "health": {
            "project": project_health,
            "dependency": dependency_health,
            "codeQuality": int(code["maintainability"]),
            "security": 100 - min(100, licenses["summary"]["denied"] * 10),
        },
        "metrics": {
            "sourceFiles": code["sourceFiles"],
            "totalLines": code["totalLines"],
            "dependencies": len(licenses["packages"]),
            "todos": len(code["todos"]),
            "complexFunctions": len(code["complexFunctions"]),
            "duplicateGroups": len(code["duplicateGroups"]),
            "exactDependencyVersions": len(dependencies),
            "testsDetected": _has_tests(root),
        },
        "recommendations": recommendations,
        "audit": audit,
    }
