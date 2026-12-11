"""Tests for import boundary enforcement and contract generation."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from scripts.gen_import_contracts import render_contracts, update_pyproject


@pytest.mark.unit
def test_render_contracts_generates_ordered_pairs() -> None:
    rendered = render_contracts(["orders", "catalog"])
    assert "Module catalog cannot import orders internals" in rendered
    assert "Module orders cannot import catalog internals" in rendered
    assert '"ecommerce.modules.orders.infrastructure"' in rendered
    assert '"ecommerce.modules.catalog.domain"' in rendered


@pytest.mark.unit
def test_update_pyproject_replaces_markers_idempotently(tmp_path: Path) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        '[tool.importlinter]\nroot_packages = ["ecommerce"]\n',
        encoding="utf-8",
    )
    first = update_pyproject(pyproject_path=pyproject, modules=["alpha", "beta"])
    second = update_pyproject(pyproject_path=pyproject, modules=["alpha", "beta"])
    assert first == second
    assert "Module alpha cannot import beta internals" in first
    assert "Module beta cannot import alpha internals" in first


@pytest.mark.unit
def test_bad_domain_import_fails_import_linter(tmp_path: Path) -> None:
    pkg = tmp_path / "samplepkg"
    domain_dir = pkg / "shared" / "domain"
    domain_dir.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "shared" / "__init__.py").write_text("", encoding="utf-8")
    (domain_dir / "__init__.py").write_text("import fastapi\n", encoding="utf-8")

    config = tmp_path / ".importlinter"
    config.write_text(
        "[importlinter]\n"
        "root_package = samplepkg\n"
        "include_external_packages = True\n\n"
        "[importlinter:contract:domain_free]\n"
        "name = Domain is framework-free\n"
        "type = forbidden\n"
        "source_modules =\n"
        "    samplepkg.shared.domain\n"
        "forbidden_modules =\n"
        "    fastapi\n",
        encoding="utf-8",
    )

    lint_exe = Path(sys.executable).parent / "lint-imports"
    proc = subprocess.run(  # noqa: S603
        [str(lint_exe), str(config)],
        cwd=tmp_path,
        env={"PYTHONPATH": str(tmp_path), "PATH": str(Path(sys.executable).parent)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode != 0
    assert "BROKEN" in proc.stdout or "broken" in proc.stdout.lower()
