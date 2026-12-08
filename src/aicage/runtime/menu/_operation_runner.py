from collections.abc import Callable

from dependency_injector.wiring import Provide, inject

from aicage.reporting import OperationReporter


class OperationRunner:
    @inject
    def __init__(
        self,
        reporter: OperationReporter = Provide["reporter"],
    ) -> None:
        self._reporter = reporter

    def run(self, operation: Callable[[OperationReporter], None]) -> None:
        operation(self._reporter)
