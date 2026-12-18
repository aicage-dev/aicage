from rich.segment import Segment
from textual import events
from textual.strip import Strip
from textual.widgets import SelectionList

from aicage.runtime.menu.scope_change import ConfigScopeChange


class _OverviewSelectionList(SelectionList):
    def _on_focus(self, event: events.Focus) -> None:
        super()._on_focus(event)
        if self.option_count == 0 or self.highlighted is not None:
            return
        self.highlighted = 0


class _ScopeSelectionList(SelectionList[ConfigScopeChange]):
    def __init__(self, scope_config_exists: dict[ConfigScopeChange, bool]) -> None:
        super().__init__(id="scope_overview_list", compact=True)
        self._scope_config_exists = scope_config_exists

    def render_line(self, y: int) -> Strip:
        line = super().render_line(y)
        index = self.scroll_offset.y + y
        if index >= self.option_count:
            return line
        segments = list(line)
        button = segments[1]
        exists = self._scope_config_exists.get(
            self.get_option_at_index(index).value, False
        )
        segments[1] = Segment("✓" if exists else " ", button.style)
        return Strip(segments)
