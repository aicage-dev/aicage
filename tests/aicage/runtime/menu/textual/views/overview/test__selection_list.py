from unittest import TestCase, mock

from rich.segment import Segment
from textual.strip import Strip
from textual.widgets import SelectionList

from aicage.cli_types import ConfigScope
from aicage.runtime.menu.scope_change import ConfigScopeChange
from aicage.runtime.menu.textual.views.overview._selection_list import (
    _ScopeSelectionList,
)


class TestScopeSelectionList(TestCase):
    def test_render_line_shows_saved_configuration(self) -> None:
        widget = _ScopeSelectionList({ConfigScopeChange(ConfigScope.GLOBAL): True})
        widget.add_option(("Global", ConfigScopeChange(ConfigScope.GLOBAL)))
        widget.add_option(("Directory tree", ConfigScopeChange(ConfigScope.TREE)))
        line = Strip([Segment("["), Segment("X"), Segment("]")])
        with mock.patch.object(SelectionList, "render_line", return_value=line):
            self.assertEqual("✓", list(widget.render_line(0))[1].text)
            self.assertEqual(" ", list(widget.render_line(1))[1].text)
