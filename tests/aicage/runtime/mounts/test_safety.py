from pathlib import Path
from unittest import TestCase

from aicage.errors import AicageError
from aicage.runtime.mounts.safety import validate_home_mount


class HomeMountSafetyTests(TestCase):
    def test_validate_home_mount(self) -> None:
        home = Path("/test-tmp/home/user")
        for path in (home, home.parent):
            with self.subTest(path=path):
                with self.assertRaisesRegex(AicageError, "expose your home"):
                    validate_home_mount(path, home)
        validate_home_mount(home / "project", home)
