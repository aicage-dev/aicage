from collections.abc import Iterator
from contextlib import contextmanager
from typing import cast

from dependency_injector import containers, providers

from aicage.reporting import OperationReporter

from . import _operation_runner


class _ExecutionContainer(containers.DeclarativeContainer):
    reporter: providers.Dependency[OperationReporter] = cast(
        providers.Dependency[OperationReporter],
        providers.Dependency(),
    )
    operation_runner = providers.Factory(_operation_runner.OperationRunner)


@contextmanager
def _operation_runner_scope(reporter: OperationReporter) -> Iterator[_operation_runner.OperationRunner]:
    container = _ExecutionContainer(reporter=reporter)
    container.wire(modules=[_operation_runner], warn_unresolved=True)
    try:
        yield container.operation_runner()
    finally:
        container.unwire()
