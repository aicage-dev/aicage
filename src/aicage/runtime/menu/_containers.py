from typing import cast

from dependency_injector import containers, providers

from aicage.reporting import ConsoleOperationReporter, OperationReporter

from .textual.services.execution_reporting import ExecutionReporter


class ExecutionContainer(containers.DeclarativeContainer):
    reporter: providers.Dependency[OperationReporter] = cast(
        providers.Dependency[OperationReporter],
        providers.Dependency(),
    )


class ApplicationContainer(containers.DeclarativeContainer):
    console_reporter = providers.Factory(ConsoleOperationReporter)
    textual_reporter = providers.Factory(ExecutionReporter)
    execution_container = providers.Factory(ExecutionContainer)
