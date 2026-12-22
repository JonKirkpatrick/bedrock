"""Initialize a project created from the Bedrock template.

The initializer deliberately handles only the scaffold's mechanical identity
changes. It does not rewrite domain-specific documentation or application code.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "bedrock-init.toml"


TEXT_SUFFIXES = {".py", ".toml", ".md", ".yml", ".yaml", ".ini", ".cfg"}
PACKAGE_PATTERN = re.compile(r"^[A-Za-z_]\w*$")
EXECUTABLE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


@dataclass(frozen=True, slots=True)
class InitConfig:
    app_name: str
    app_id: str
    description: str
    package: str
    executable: str

    @property
    def environment_prefix(self) -> str:
        return re.sub(r"[^A-Za-z0-9]+", "_", self.app_id).strip("_").upper()


def load_config(path: Path = CONFIG_PATH) -> InitConfig:
    """Load and validate the initialization configuration."""
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Configuration file not found: {path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"Invalid TOML in {path}: {exc}") from exc

    try:
        application = raw["application"]
        python = raw["python"]
        config = InitConfig(
            app_name=application["name"],
            app_id=application["id"],
            description=application["description"],
            package=python["package"],
            executable=python["executable"],
        )
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Missing or invalid configuration field: {exc}") from exc

    for field_name in ("app_name", "app_id", "description", "package", "executable"):
        value = getattr(config, field_name)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string")

    if not PACKAGE_PATTERN.fullmatch(config.package):
        raise ValueError("python.package must be a valid Python identifier")
    if not EXECUTABLE_PATTERN.fullmatch(config.executable):
        raise ValueError("python.executable may contain letters, digits, hyphens, and underscores")
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", config.app_id):
        raise ValueError("application.id must be a lowercase hyphen-separated identifier")
    if not config.environment_prefix:
        raise ValueError("application.id must produce a non-empty environment prefix")

    return config


def build_changes(root: Path, config: InitConfig) -> dict[Path, str]:
    """Build proposed text-file changes without modifying the project."""
    pyproject = root / "pyproject.toml"
    if not pyproject.is_file():
        raise ValueError(f"Not a Bedrock project: {pyproject} is missing")

    old_package_dir = root / "src" / "bedrock"
    if not old_package_dir.is_dir() and config.package != "bedrock":
        raise ValueError(f"Expected template package directory: {old_package_dir}")

    changes: dict[Path, str] = {}
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        if any(part in {".git", ".venv", "__pycache__"} for part in path.parts):
            continue
        if path == CONFIG_PATH or path.name == "bedrock-init.toml":\n            continue\n        original = path.read_text(encoding="utf-8")
        updated = original

        if path == pyproject:
            updated = updated.replace('name = "bedrock-desktop-app"', f'name = "{config.executable}"')
            updated = updated.replace(
                'description = "A desktop application built from the Bedrock template"',
                f'description = "{config.description}"',
            )
            updated = updated.replace(
                'bedrock = "bedrock.desktop.launcher:main"',
                f'{config.executable} = "{config.package}.desktop.launcher:main"',
            )

        updated = updated.replace("bedrock.", f"{config.package}.")
        updated = updated.replace("BEDROCK_", f"{config.environment_prefix}_")
        updated = updated.replace('"Bedrock Example"', repr(config.app_name))
        updated = updated.replace('"bedrock-example"', repr(config.app_id))
        if updated != original:
            changes[path] = updated

    return changes


def initialize(root: Path, config: InitConfig, *, dry_run: bool = False) -> list[str]:
    """Apply the configured identity changes and rename the Python package."""
    changes = build_changes(root, config)
    old_package_dir = root / "src" / "bedrock"
    new_package_dir = root / "src" / config.package

    if config.package != "bedrock" and new_package_dir.exists():
        raise ValueError(f"Target package directory already exists: {new_package_dir}")

    actions = [f"Update {path.relative_to(root)}" for path in changes]
    if config.package != "bedrock":
        actions.append(f"Rename src/bedrock to src/{config.package}")

    if dry_run:
        return actions

    for path, content in changes.items():
        path.write_text(content, encoding="utf-8")
    if config.package != "bedrock":
        old_package_dir.rename(new_package_dir)

    return actions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize an application created from Bedrock.")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH, help="initialization TOML file")
    parser.add_argument("--root", type=Path, default=ROOT, help="project root directory")
    parser.add_argument("--dry-run", action="store_true", help="show changes without applying them")
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
        actions = initialize(args.root.resolve(), config, dry_run=args.dry_run)
    except (OSError, ValueError) as exc:
        print(f"Initialization failed: {exc}", file=sys.stderr)
        return 1

    heading = "Planned changes:" if args.dry_run else "Applied changes:"
    print(heading)
    for action in actions:
        print(f"  - {action}")
    if not actions:
        print("  (no changes)")
    if args.dry_run:
        print("\\nDry run only; no files were modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
