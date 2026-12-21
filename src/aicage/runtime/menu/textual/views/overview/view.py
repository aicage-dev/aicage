from pathlib import Path

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.message import Message
from textual.widgets import Button, Header, SelectionList, Static
from textual.widgets.selection_list import Selection

from aicage.cli_types import ConfigScope
from aicage.config.context import ConfigContext
from aicage.config.run_config_draft import RunConfigDraft
from aicage.runtime.menu.scope_change import ConfigScopeChange

from ..._ids import (
    ROW_BASE,
    ROW_EXTENSIONS,
    ROW_EXTRAS,
    SECTION_IDS,
    docker_selection_key,
)
from ..._models import (
    BuiltInShareSource,
    BuiltInShareValue,
    CustomShareValue,
    DockerOptionValue,
)
from ..._state import OverviewState
from ...services.host_access import (
    built_in_group_selection_values,
    current_built_in_shares,
    current_docker_option,
)
from ...services.summary import (
    extensions_summary,
    extras_summary,
    extras_values,
    shares_values,
)
from ._layout import shell_width
from ._selection_list import _OverviewSelectionList, _ScopeSelectionList
from ._shares import (
    current_custom_shares,
    host_access_button_key,
    merge_built_in_shares,
    next_mount_value,
    refresh_shares,
    share_widgets,
)


class Overview(Container):
    _CONTEXT_LABEL_WIDTH = 8

    class AcceptRequested(Message):
        pass

    class CancelRequested(Message):
        pass

    class AddShareRequested(Message):
        pass

    class EditSectionRequested(Message):
        def __init__(self, section_id: str) -> None:
            self.section_id = section_id
            super().__init__()

    class EditCustomShareRequested(Message):
        def __init__(self, current_value: str) -> None:
            self.current_value = current_value
            super().__init__()

    class ScopeChangeRequested(Message):
        def __init__(
            self, scope: ConfigScope, directory_path: Path | None = None
        ) -> None:
            self.scope = scope
            self.directory_path = directory_path
            super().__init__()

    class HostAccessChanged(Message):
        def __init__(
            self,
            source: BuiltInShareSource,
            key: str,
            value: bool | None,
        ) -> None:
            self.source = source
            self.key = key
            self.value = value
            super().__init__()

    def __init__(
        self,
        agent: str,
        project_path: str,
        state: OverviewState,
        scope: ConfigScope = ConfigScope.PROJECT,
    ) -> None:
        super().__init__(id="overview_root")
        self._agent = agent
        self._project_path = project_path
        self._state = state
        self._scope = scope
        self._tree_directories: list[Path] = []
        self._scope_directory: Path | None = None
        self._project_scope_config_exists: dict[ConfigScope, bool] = {}

    def configure_scope_paths(
        self,
        tree_directories: list[Path],
        scope_directory: Path | None,
        project_scope_config_exists: dict[ConfigScope, bool],
    ) -> None:
        self._tree_directories = tree_directories
        self._scope_directory = scope_directory
        self._project_scope_config_exists = project_scope_config_exists

    def compose(self) -> ComposeResult:
        scope_banner = self._scope_banner()
        yield Container(
            Container(
                Header(show_clock=False, classes="app_header"),
                *([scope_banner] if scope_banner is not None else []),
                Static(self._context_line("Agent:", self._agent), id="title"),
                Static(self._context_line("Path:", self._scope_path()), id="context"),
                Static("Configuration Scope", id="scope_title"),
                _ScopeSelectionList(self._scope_markers()),
                Horizontal(
                    Button(id=ROW_EXTENSIONS, classes="section"),
                    Button(id=ROW_EXTRAS, classes="section"),
                    Button(id=ROW_BASE, classes="section"),
                    id="sections",
                ),
                Vertical(
                    Vertical(
                        *share_widgets(
                            self._state,
                            self._scope in {ConfigScope.GLOBAL, ConfigScope.TREE},
                        ),
                        id="shares_overview",
                    ),
                    Vertical(*self._docker_widgets(), id="docker_overview"),
                    id="access_overview",
                ),
                Horizontal(
                    Button("Cancel", id="cancel", variant="default"),
                    Button("OK", id="ok", variant="primary"),
                    id="actions",
                ),
                id="shell",
            ),
            id="overview_frame",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if host_access_button_key(event.button.id) is not None:
            self._change_host_access(event.button)
            return
        if event.button.id == "ok":
            self.post_message(self.AcceptRequested())
        elif event.button.id == "cancel":
            self.post_message(self.CancelRequested())
        elif event.button.id == "add_share":
            self.post_message(self.AddShareRequested())
        elif event.button.id in SECTION_IDS:
            self.post_message(self.EditSectionRequested(event.button.id))

    def on_selection_list_selected_changed(
        self, event: SelectionList.SelectedChanged
    ) -> None:
        if event.selection_list.id == "shares_overview_list":
            self._state.built_in_shares = current_built_in_shares(
                set(event.selection_list.selected),
                self._state.built_in_shares,
            )
            return
        if event.selection_list.id == "docker_overview_list":
            self._state.docker_socket_enabled = (
                docker_selection_key("socket") in event.selection_list.selected
            )
            self.apply_shell_width(self.size.width)

    def on_selection_list_selection_toggled(
        self, event: SelectionList.SelectionToggled
    ) -> None:
        if event.selection_list.id == "scope_overview_list":
            selection_value = event.selection.value
            if not isinstance(selection_value, ConfigScopeChange):
                return
            event.selection_list.deselect(selection_value)
            event.selection_list.select(self._scope_key())
            if selection_value == self._scope_key():
                event.selection_list.highlighted = None
                return
            self.post_message(
                self.ScopeChangeRequested(
                    selection_value.scope, selection_value.directory_path
                )
            )
            return
        if event.selection_list.id != "shares_overview_list":
            return
        selection_value = event.selection.value
        if not isinstance(selection_value, str) or not selection_value.startswith(
            "custom:"
        ):
            if isinstance(selection_value, str):
                self._sync_built_in_share_group_selection(
                    event.selection_list, selection_value
                )
            return
        if any(
            share.value == selection_value.removeprefix("custom:") and share.inherited
            for share in self._state.custom_shares
        ):
            event.selection_list.select(selection_value)
            return
        event.selection_list.select(selection_value)
        self.post_message(
            self.EditCustomShareRequested(selection_value.removeprefix("custom:"))
        )

    def refresh_from(self, draft: RunConfigDraft, context: ConfigContext) -> None:
        effective_agent_cfg = draft.effective_agent_cfg
        built_in_shares = shares_values(draft, context).built_in_shares
        if self._scope in {ConfigScope.GLOBAL, ConfigScope.TREE}:
            built_in_shares = [
                item
                for item in built_in_shares
                if item.source
                not in {
                    BuiltInShareSource.GIT_SUPPORT,
                    BuiltInShareSource.CREDENTIALS,
                }
            ]
        self._state.built_in_shares = merge_built_in_shares(
            built_in_shares,
            self._state.built_in_shares,
        )
        self.apply_shell_width(self.size.width)
        self._section_button(ROW_BASE).label = self._section_label(
            "Base", effective_agent_cfg.base or ""
        )
        self._section_button(ROW_EXTENSIONS).label = self._section_label(
            "Extensions",
            extensions_summary(effective_agent_cfg.extensions),
        )
        self._section_button(ROW_EXTRAS).label = self._section_label(
            "Docker Args",
            extras_summary(extras_values(draft)),
        )
        refresh_shares(
            self,
            self._state,
            self._scope in {ConfigScope.GLOBAL, ConfigScope.TREE},
        )
        self._refresh_docker()

    def apply_shell_width(self, viewport_width: int) -> None:
        width = shell_width(
            self._state.built_in_shares, self._state.custom_shares, viewport_width
        )
        shell = self.query_one("#shell", Container)
        shell.styles.width = width
        shell.styles.min_width = width
        shell.styles.max_width = width
        shell.refresh(layout=True)

    def focus_default(self) -> None:
        self.query_one("#ok", Button).focus()

    def focus_section(self, section_id: str) -> None:
        self._section_button(section_id).focus()

    def hide_shell(self) -> None:
        self.query_one("#shell", Container).display = False

    def show_shell(self) -> None:
        self.query_one("#shell", Container).display = True

    def current_built_in_shares(self) -> list[BuiltInShareValue]:
        return current_built_in_shares(
            set(self.query_one("#shares_overview_list", SelectionList).selected),
            self._state.built_in_shares,
        )

    def current_custom_shares(self) -> list[CustomShareValue]:
        return current_custom_shares(self._state)

    def current_host_options(
        self,
        docker_socket_value: bool | None,
        docker_socket_inherited: bool = False,
    ) -> list[DockerOptionValue]:
        selected = set(self.query_one("#docker_overview_list", SelectionList).selected)
        return [
            current_docker_option(
                selected, docker_socket_value, docker_socket_inherited
            )
        ]

    def refresh_scope(self, scope: ConfigScope) -> None:
        self._scope = scope
        selection_list = self.query_one("#scope_overview_list", SelectionList)
        selection_list.clear_options()
        project = Path(self._project_path)
        options: list[Selection[ConfigScopeChange]] = [
            Selection(
                "Global",
                ConfigScopeChange(ConfigScope.GLOBAL),
                scope == ConfigScope.GLOBAL,
            )
        ]
        for directory in [*self._tree_directories, project]:
            key = ConfigScopeChange(ConfigScope.TREE, directory)
            options.append(
                Selection(f"{'Tree':<7}: {directory}", key, key == self._scope_key())
            )
        options.append(
            Selection(
                f"Project: {project}",
                ConfigScopeChange(ConfigScope.PROJECT),
                scope == ConfigScope.PROJECT,
            )
        )
        selection_list.add_options(options)

    def _scope_path(self) -> str:
        if self._scope == ConfigScope.GLOBAL:
            return "Global"
        return str(self._scope_directory or self._project_path)

    def _scope_markers(self) -> dict[ConfigScopeChange, bool]:
        markers = {
            ConfigScopeChange(scope): self._project_scope_config_exists.get(
                scope, False
            )
            for scope in (ConfigScope.GLOBAL, ConfigScope.PROJECT)
        }
        markers.update(
            {
                ConfigScopeChange(ConfigScope.TREE, path): True
                for path in self._tree_directories
            }
        )
        markers[ConfigScopeChange(ConfigScope.TREE, Path(self._project_path))] = (
            self._project_scope_config_exists.get(ConfigScope.TREE, False)
        )
        return markers

    def _scope_key(self) -> ConfigScopeChange:
        if self._scope == ConfigScope.TREE:
            return ConfigScopeChange(
                ConfigScope.TREE, Path(self._scope_directory or self._project_path)
            )
        return ConfigScopeChange(self._scope)

    def _section_button(self, section_id: str) -> Button:
        return self.query_one(f"#{section_id}", Button)

    def _scope_banner(self) -> Static | None:
        if self._scope is ConfigScope.GLOBAL:
            return Static(
                "GLOBAL CONFIGURATION\nChanges apply to every project.",
                classes="scope_banner",
            )
        if self._scope is ConfigScope.TREE:
            return Static(
                "DIRECTORY TREE CONFIGURATION\n"
                "Changes apply to this directory and all descendant directories/projects.",
                classes="scope_banner",
            )
        return None

    def _sync_built_in_share_group_selection(
        self, selection_list: SelectionList, selection_value: str
    ) -> None:
        related_values = built_in_group_selection_values(
            selection_value, self._state.built_in_shares
        )
        if not related_values:
            return
        selected_values = set(selection_list.selected)
        if selection_value in selected_values:
            for related_value in related_values:
                selection_list.select(related_value)
            return
        for related_value in related_values:
            selection_list.deselect(related_value)

    def _change_host_access(self, button: Button) -> None:
        if button.id is None:
            return
        result = host_access_button_key(button.id)
        if result is None:
            return
        source, key = result
        if key in self._state.locked_mounts:
            return
        values = (
            self._state.git_values
            if source is BuiltInShareSource.GIT_SUPPORT
            else self._state.credential_values
        )
        value = next_mount_value(values.get(key))
        values[key] = value
        button.label = (
            "Auto" if value is None else "On\u00a0\u00a0" if value else "Off\u00a0"
        )
        self.post_message(self.HostAccessChanged(source, key, value))

    def _docker_widgets(self) -> list[Static | SelectionList]:
        selections = [
            Selection(
                "Docker socket",
                docker_selection_key("socket"),
                self._state.docker_socket_enabled,
                disabled=self._state.docker_socket_inherited,
            )
        ]
        return [
            Static("Host Integration", id="docker_overview_title"),
            _OverviewSelectionList(
                *selections,
                id="docker_overview_list",
                compact=True,
            ),
        ]

    def _refresh_docker(self) -> None:
        self.query_one("#docker_overview_title", Static).update("Host Integration")
        selection_list = self.query_one("#docker_overview_list", SelectionList)
        selection_list.clear_options()
        options = [
            Selection(
                "Docker socket",
                docker_selection_key("socket"),
                self._state.docker_socket_enabled,
                disabled=self._state.docker_socket_inherited,
            )
        ]
        selection_list.add_options(options)

    def _section_label(self, title: str, summary: str) -> Text:
        return Text.assemble(
            (title, "bold"),
            "\n",
            (self._truncate_summary(summary), "dim not bold"),
        )

    @classmethod
    def _context_line(cls, label: str, value: str) -> str:
        return f"{label:<{cls._CONTEXT_LABEL_WIDTH}} {value}"

    @staticmethod
    def _truncate_summary(summary: str, limit: int = 34) -> str:
        if len(summary) <= limit:
            return summary
        return f"{summary[: limit - 1]}..."
