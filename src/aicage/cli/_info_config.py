from pathlib import Path

from aicage._logging import get_logger
from aicage.cli._config_scope import config_location
from aicage.cli_types import ConfigScope
from aicage.config.config_store import SettingsStore


def info_config(scope: ConfigScope, path: str) -> None:
    logger = get_logger()
    store = SettingsStore()
    project_path = Path(path).resolve()
    if scope == ConfigScope.TREE:
        _info_tree_configs(store, project_path)
        return
    location = config_location(store, project_path, scope)
    logger.info("Printing %s config at %s", location.label.lower(), location.path)
    print(f"{location.label} config path:")
    print(location.path)
    print()
    print("Project config content:")
    _print_contents(location.path)


def _info_tree_configs(store: SettingsStore, directory: Path) -> None:
    found = False
    for tree_directory in (*reversed(directory.parents), directory):
        config_path = store.tree_config_path(tree_directory)
        if not config_path.exists():
            continue
        if found:
            print()
        found = True
        get_logger().info("Printing directory tree config at %s", config_path)
        print(f"Directory tree: {tree_directory}")
        print(f"Config path: {config_path}")
        print("Config content:")
        _print_contents(config_path)
    if not found:
        print("Directory tree configs: (missing)")


def _print_contents(path: Path) -> None:
    if path.exists():
        contents = path.read_text(encoding="utf-8").rstrip()
        if contents:
            print(contents)
        else:
            print("(empty)")
    else:
        print("(missing)")
