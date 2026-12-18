from dataclasses import dataclass
from pathlib import Path

from aicage.cli_types import ConfigScope


@dataclass(frozen=True)
class ConfigScopeChange:
    scope: ConfigScope
    directory_path: Path | None = None
