"""Generate per-module-pair import-linter contracts into pyproject.toml."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES_DIR = ROOT / "src" / "ecommerce" / "modules"
PYPROJECT_PATH = ROOT / "pyproject.toml"

BEGIN_MARKER = "# BEGIN GENERATED IMPORT CONTRACTS"
END_MARKER = "# END GENERATED IMPORT CONTRACTS"


def discover_modules(modules_dir: Path = MODULES_DIR) -> list[str]:
    """Return sorted module names under src/ecommerce/modules/."""
    if not modules_dir.exists():
        return []
    return sorted(
        p.name
        for p in modules_dir.iterdir()
        if p.is_dir() and not p.name.startswith("_") and (p / "__init__.py").exists()
    )


def render_contracts(modules: list[str]) -> str:
    """Render TOML [[tool.importlinter.contracts]] blocks for all ordered module pairs."""
    lines: list[str] = [BEGIN_MARKER]
    for src in modules:
        for dst in modules:
            if src == dst:
                continue
            lines.extend(
                [
                    "",
                    "[[tool.importlinter.contracts]]",
                    f'name = "Module {src} cannot import {dst} internals"',
                    'type = "forbidden"',
                    f'source_modules = ["ecommerce.modules.{src}"]',
                    "forbidden_modules = [",
                    f'    "ecommerce.modules.{dst}.domain",',
                    f'    "ecommerce.modules.{dst}.application",',
                    f'    "ecommerce.modules.{dst}.infrastructure",',
                    f'    "ecommerce.modules.{dst}.presentation",',
                    "]",
                    "allow_indirect_imports = true",
                ]
            )
    lines.extend(["", END_MARKER])
    return "\n".join(lines)


def update_pyproject(
    pyproject_path: Path = PYPROJECT_PATH,
    modules: list[str] | None = None,
) -> str:
    """Update pyproject.toml between generated markers and return the new content."""
    target_modules = discover_modules() if modules is None else sorted(modules)
    block = render_contracts(target_modules)
    text = pyproject_path.read_text(encoding="utf-8")

    if BEGIN_MARKER in text and END_MARKER in text:
        before, _, rest = text.partition(BEGIN_MARKER)
        _, _, after = rest.partition(END_MARKER)
        new_text = f"{before}{block}{after}"
    else:
        suffix = "" if text.endswith("\n") else "\n"
        new_text = f"{text}{suffix}\n{block}\n"

    pyproject_path.write_text(new_text, encoding="utf-8")
    return new_text


if __name__ == "__main__":
    discovered = discover_modules()
    update_pyproject(modules=discovered)
    print(f"Updated import-linter contracts for {len(discovered)} module(s): {discovered}")
