from pathlib import Path
import json

import pytest

from scripts.initialize import InitConfig, build_changes, initialize, load_config


# Keep fixture tokens assembled so the initializer cannot rewrite its own
# pristine-template fixture when this test module is part of an initialized app.
TEMPLATE_PACKAGE = "bed" + "rock"
TEMPLATE_APP_NAME = "Bedrock" + " Example"
TEMPLATE_APP_ID = "bedrock" + "-example"
TEMPLATE_ENV_PREFIX = "BEDROCK" + "_"
TEMPLATE_DISTRIBUTION = "bedrock" + "-desktop-app"
TEMPLATE_DESCRIPTION = "A desktop application built from the " + "Bedrock template"
TEMPLATE_EYEBROW = "BEDROCK" + " STARTER"


def config(**overrides):
    values = {
        "app_name": "Forma: A \"Better\" Tool",
        "app_id": "forma-tool",
        "description": "A tool for \"structured\" work",
        "package": "forma",
        "executable": "forma-tool",
    }
    values.update(overrides)
    return InitConfig(**values)


def make_project(root: Path):
    package_dir = root / "src" / TEMPLATE_PACKAGE
    package_dir.mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "frontend").mkdir()
    (root / "pyproject.toml").write_text(
        "[project]\n"
        f"name = {json.dumps(TEMPLATE_DISTRIBUTION)}\n"
        f"description = {json.dumps(TEMPLATE_DESCRIPTION)}\n"
        "[project.scripts]\n"
        f"{TEMPLATE_PACKAGE} = {json.dumps(TEMPLATE_PACKAGE + '.desktop.launcher:main')}\n",
        encoding="utf-8",
    )
    (package_dir / "config.py").write_text(
        f"APP = {json.dumps(TEMPLATE_APP_NAME)}\n"
        f"IDENTIFIER = {json.dumps(TEMPLATE_APP_ID)}\n"
        f"ENV = {json.dumps(TEMPLATE_ENV_PREFIX + 'DEBUG')}\n",
        encoding="utf-8",
    )
    (root / "tests" / "test_example.py").write_text(
        f"from {TEMPLATE_PACKAGE}.config import Settings\n",
        encoding="utf-8",
    )
    (root / "frontend" / "index.html").write_text(
        "<!doctype html>\n"
        '<html lang="en">\n'
        "  <head>\n"
        '    <meta charset="utf-8" />\n'
        '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
        '    <meta name="color-scheme" content="light dark" />\n'
        f"    <title>{TEMPLATE_APP_NAME}</title>\n"
        '    <link rel="stylesheet" href="/assets/styles.css" />\n'
        '    <script type="module" src="/assets/app.js"></script>\n'
        "  </head>\n"
        "  <body>\n"
        '    <main class="shell">\n'
        f'      <p class="eyebrow">{TEMPLATE_EYEBROW}</p>\n'
        '      <h1>Build something good.</h1>\n'
        '      <p class="intro">Your desktop application starts here.</p>\n'
        '      <p id="backend-status" role="status">Checking local service…</p>\n'
        "    </main>\n"
        "  </body>\n"
        "</html>\n",
        encoding="utf-8",
    )
    (root / "bedrock-init.toml").write_text(
        '[application]\nname = "Example"\nid = "example"\n'
        'description = "Example"\n[python]\npackage = "example"\n'
        'executable = "example"\n',
        encoding="utf-8",
    )


def test_load_config_validates_and_derives_environment_prefix(tmp_path):
    path = tmp_path / "bedrock-init.toml"
    path.write_text(
        '[application]\nname = "My App"\nid = "my-app"\n'
        'description = "A test"\n[python]\npackage = "my_app"\n'
        'executable = "my-app"\n',
        encoding="utf-8",
    )

    loaded = load_config(path)

    assert loaded.package == "my_app"
    assert loaded.environment_prefix == "MY_APP"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("package", "not-valid"),
        ("package", "1package"),
        ("executable", "bad name"),
        ("app_id", "Bad_ID"),
    ],
)
def test_load_config_rejects_invalid_identifiers(tmp_path, field, value):
    path = tmp_path / "bedrock-init.toml"
    data = {
        "app_name": "Example",
        "app_id": "example",
        "description": "Example",
        "package": "example",
        "executable": "example",
    }
    data[field] = value
    path.write_text(
        f'[application]\nname = "{data["app_name"]}"\nid = "{data["app_id"]}"\n'
        f'description = "{data["description"]}"\n[python]\npackage = "{data["package"]}"\n'
        f'executable = "{data["executable"]}"\n',
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_config(path)


def test_build_changes_escapes_python_and_toml_strings(tmp_path):
    make_project(tmp_path)

    changes = build_changes(tmp_path, config())

    pyproject = changes[tmp_path / "pyproject.toml"]
    module_path = next(path for path in changes if path.name == "config.py")
    module = changes[module_path]
    assert 'description = "A tool for \\"structured\\" work"' in pyproject
    assert 'forma-tool = "forma.desktop.launcher:main"' in pyproject
    assert 'APP = "Forma: A \\"Better\\" Tool"' in module
    assert 'IDENTIFIER = "forma-tool"' in module
    assert 'ENV = "FORMA_TOOL_DEBUG"' in module
    frontend = changes[tmp_path / "frontend" / "index.html"]
    assert '<title>Forma: A "Better" Tool</title>' in frontend
    assert '<p class="eyebrow">FORMA: A "BETTER" TOOL</p>' in frontend


def test_dry_run_does_not_modify_project(tmp_path):
    make_project(tmp_path)
    before = (tmp_path / "src" / TEMPLATE_PACKAGE / "config.py").read_text()

    actions = initialize(tmp_path, config(), dry_run=True)

    assert any(
        f"Rename src/{TEMPLATE_PACKAGE} to src/{config().package}" in action
        for action in actions
    )
    assert (tmp_path / "src" / TEMPLATE_PACKAGE / "config.py").read_text() == before
    assert not (tmp_path / ".bedrock-initialized").exists()


def test_initialize_renames_package_and_writes_marker(tmp_path):
    make_project(tmp_path)
    settings = config()

    actions = initialize(tmp_path, settings)

    initialized_package = tmp_path / "src" / settings.package
    assert (initialized_package / "config.py").is_file()
    assert not (tmp_path / "src" / TEMPLATE_PACKAGE).exists()
    pyproject = (tmp_path / "pyproject.toml").read_text()
    assert f'{settings.executable} = "{settings.package}.desktop.launcher:main"' in pyproject
    assert f"from {settings.package}.config import Settings" in (
        tmp_path / "tests" / "test_example.py"
    ).read_text()
    assert (tmp_path / ".bedrock-initialized").read_text() == "initialized\n"
    identity = (tmp_path / ".bedrock" / "identity.toml").read_text()
    assert 'name = "Forma: A \\"Better\\" Tool"' in identity
    assert 'id = "forma-tool"' in identity
    assert f'package = "{settings.package}"' in identity
    assert f'executable = "{settings.executable}"' in identity
    assert any("identity.toml" in action for action in actions)
    assert any("Create .bedrock-initialized" in action for action in actions)
    frontend = (tmp_path / "frontend" / "index.html").read_text()
    assert '<title>Forma: A "Better" Tool</title>' in frontend
    assert '<p class="eyebrow">FORMA: A "BETTER" TOOL</p>' in frontend


def test_initialize_refuses_to_run_twice(tmp_path):
    make_project(tmp_path)
    initialize(tmp_path, config())

    with pytest.raises(ValueError, match="already initialized"):
        initialize(tmp_path, config())


def test_initialize_refuses_to_overwrite_existing_package(tmp_path):
    make_project(tmp_path)
    (tmp_path / "src" / config().package).mkdir()

    with pytest.raises(ValueError, match="already exists"):
        initialize(tmp_path, config())
