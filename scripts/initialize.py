"""Initialize a project created from the Bedrock template.

The initializer changes scaffold identity only. It does not rewrite
application-specific code or documentation.
"""

from __future__ import annotations

import argparse
import json
from html import escape as html_escape
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "bedrock-init.toml"
MARKER_PATH = ROOT / ".bedrock-initialized"

TEXT_SUFFIXES = {".py", ".toml", ".md", ".yml", ".yaml", ".ini", ".cfg", ".html"}

TEMPLATE_APP_NAME = "Bedrock Example"
TEMPLATE_APP_ID = "bedrock-example"
TEMPLATE_HTML_TITLE = "<title>Bedrock Example</title>"
TEMPLATE_HTML_EYEBROW = ">BEDROCK STARTER</p>"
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

    return config


def _project_files(root: Path):
    """Yield relevant scaffold text files, excluding generated and VCS content."""
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        relative = path.relative_to(root)
        if any(part in {".git", ".venv", "__pycache__", "build", "dist"} for part in relative.parts):
            continue
        if relative == Path("bedrock-init.toml"):
            continue
        if relative.parts[0] not in {"src", "tests", "docs", "frontend"} and len(relative.parts) > 1:
            continue
        yield path


def build_changes(root: Path, config: InitConfig) -> dict[Path, str]:
    """Build proposed changes without modifying the project."""
    pyproject = root / "pyproject.toml"
    old_package_dir = root / "src" / "bedrock"
    if not pyproject.is_file():
        raise ValueError(f"Not a Bedrock project: {pyproject} is missing")
    if not old_package_dir.is_dir() and config.package != "bedrock":
        raise ValueError(f"Expected template package directory: {old_package_dir}")

    changes: dict[Path, str] = {}
    for path in _project_files(root):
        original = path.read_text(encoding="utf-8")
        updated = original

        if path == pyproject:
            updated = updated.replace(
                'name = "bedrock-desktop-app"',
                f"name = {json.dumps(config.executable)}",
            )
            updated = updated.replace(
                'description = "A desktop application built from the Bedrock template"',
                f"description = {json.dumps(config.description)}",
            )
            updated = updated.replace(
                'bedrock = "bedrock.desktop.launcher:main"',
                f'{config.executable} = "{config.package}.desktop.launcher:main"',
            )

        updated = updated.replace("bedrock.", f"{config.package}.")
        updated = updated.replace("BEDROCK_", f"{config.environment_prefix}_")
        updated = updated.replace(json.dumps(TEMPLATE_APP_NAME), json.dumps(config.app_name))
        updated = updated.replace(json.dumps(TEMPLATE_APP_ID), json.dumps(config.app_id))

        if path.suffix == ".html":
            updated = updated.replace(
                TEMPLATE_HTML_TITLE,
                f"<title>{html_escape(config.app_name, quote=False)}</title>",
            )
            updated = updated.replace(
                TEMPLATE_HTML_EYEBROW,
                f">{html_escape(config.app_name.upper(), quote=False)}</p>",
            )

        if updated != original:
            changes[path] = updated

    return changes


def _replace_file(path: Path, content: str) -> None:
    """Replace one file atomically using a temporary sibling file."""
    temporary = path.with_name(f".{path.name}.bedrock-init-tmp")
    try:
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def initialize(root: Path, config: InitConfig, *, dry_run: bool = False) -> list[str]:
    """Apply identity changes, refusing to run twice or overwrite a package."""
    marker = root / MARKER_PATH.name
    if marker.exists():
        raise ValueError(
            f"This project was already initialized (marker exists: {marker.name}). "
            "Do not rerun the initializer."
        )

    changes = build_changes(root, config)
    old_package_dir = root / "src" / "bedrock"
    new_package_dir = root / "src" / config.package

    if config.package != "bedrock" and new_package_dir.exists():
        raise ValueError(f"Target package directory already exists: {new_package_dir}")

    actions = [f"Update {path.relative_to(root)}" for path in changes]
    if config.package != "bedrock":
        actions.append(f"Rename src/bedrock to src/{config.package}")
    identity_path = root / ".bedrock" / "identity.toml"
    identity_content = (
        "# Authoritative application identity. Updated only by initialization or rebranding.\n\n"
        "[application]\n"
        f"name = {json.dumps(config.app_name)}\n"
        f"id = {json.dumps(config.app_id)}\n"
        f"description = {json.dumps(config.description)}\n\n"
        "[python]\n"
        f"package = {json.dumps(config.package)}\n"
        f"executable = {json.dumps(config.executable)}\n"
    )
    changes[identity_path] = identity_content
    actions.append("Write .bedrock/identity.toml (authoritative application identity)")
    actions.append(f"Create {marker.name}")

    if dry_run:
        return actions

    originals = {path: path.read_bytes() for path in changes if path.exists()}
    created_paths = {path for path in changes if not path.exists()}
    renamed = False
    try:
        for path, content in changes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            _replace_file(path, content)
        if config.package != "bedrock":
            old_package_dir.rename(new_package_dir)
            renamed = True
        marker.write_text("initialized\n", encoding="utf-8")
    except Exception:
        for path, content in originals.items():
            path.write_bytes(content)
        for path in created_paths:
            path.unlink(missing_ok=True)
        if renamed:
            new_package_dir.rename(old_package_dir)
        marker.unlink(missing_ok=True)
        raise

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

    print("Planned changes:" if args.dry_run else "Applied changes:")
    for action in actions:
        print(f"  - {action}")
    if not actions:
        print("  (no changes)")
    if args.dry_run:
        print("\nDry run only; no files were modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
