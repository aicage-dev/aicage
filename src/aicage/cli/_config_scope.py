from dataclasses import dataclass
from pathlib import Path

from aicage.cli_types import ConfigLabel, ConfigScope
from aicage.config.config_store import SettingsStore


@dataclass(frozen=True)
class ConfigLocation:
    path: Path
    label: ConfigLabel


def config_location(
    store: SettingsStore,
    project_path: Path,
    scope: ConfigScope | None,
) -> ConfigLocation:
    if scope == "global":
        return ConfigLocation(store.global_config_path(), "Global")
    if scope == "tree":
        return ConfigLocation(store.tree_config_path(project_path), "Directory tree")
    return ConfigLocation(store.project_config_path(project_path), "Project")
