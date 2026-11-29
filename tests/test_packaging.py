# -*- coding: utf-8 -*-
"""Packaging and launch-asset guards.

These checks are deliberately boring: they keep the install story, entrypoints,
and community documents from drifting after a release.
"""

import re
from pathlib import Path

try:
    from intelliview import intelliview_core as core
except ImportError:  # repository source form
    import intelliview_core as core

ROOT = Path(__file__).resolve().parents[1]


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_console_scripts_are_declared():
    pyproject = _read("pyproject.toml")
    assert 'intelliview = "cli:main"' in pyproject
    assert 'intelliview-mcp = "mcp_server:main"' in pyproject


def test_dev_extra_installs_coverage():
    pyproject = _read("pyproject.toml")
    dev_line = next(line for line in pyproject.splitlines() if line.startswith("dev = "))
    assert "pytest-cov" in dev_line


def test_launch_documents_exist():
    for name in (
        "CONTRIBUTING.md",
        "SECURITY.md",
        "CODE_OF_CONDUCT.md",
        "ROADMAP.md",
        "ARCHITECTURE.md",
        ".github/workflows/release.yml",
    ):
        assert (ROOT / name).is_file(), name


def test_readme_install_story_is_actionable():
    for name in ("README.md", "README_zh.md"):
        text = _read(name)
        assert 'pip install ".[cli]"' in text, name
        assert '"command": "intelliview-mcp"' in text, name
        assert "CONTRIBUTING.md" in text, name
        assert "SECURITY.md" in text, name


def test_version_stays_single_sourced():
    pyproject = _read("pyproject.toml")
    match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.MULTILINE)
    assert match
    assert match.group(1) == core.__version__


def test_changelog_has_unreleased_section():
    assert "## [Unreleased]" in _read("CHANGELOG.md")
