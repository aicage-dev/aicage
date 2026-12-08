from collections.abc import Callable
from typing import cast

from dependency_injector import containers, providers
from docker.client import DockerClient

from aicage.docker.execution.client import create_pull_client
from aicage.docker.pull import PullOperation
from aicage.registry.ensure_image import ImageSetupOperation
from aicage.registry.operation_services import (
    create_agent_version_checker,
    create_image_pull_operation,
    create_signature_verification_operation,
    create_utility_image_operation,
)
from aicage.reporting import ConsoleOperationReporter, OperationReporter

from .textual.services.execution_reporting import ExecutionReporter


class ExecutionContainer(containers.DeclarativeContainer):
    reporter: providers.Dependency[OperationReporter] = cast(
        providers.Dependency[OperationReporter],
        providers.Dependency(),
    )
    docker_client_creator: providers.Dependency[Callable[[], DockerClient]] = cast(
        providers.Dependency[Callable[[], DockerClient]],
        providers.Dependency(),
    )
    pull_operation = providers.Factory(
        PullOperation,
        reporter=reporter,
        docker_client_creator=docker_client_creator,
    )
    signature_verification_operation = providers.Factory(
        create_signature_verification_operation,
        reporter=reporter,
        docker_client_creator=docker_client_creator,
    )
    utility_image_operation = providers.Factory(
        create_utility_image_operation,
        reporter=reporter,
        docker_client_creator=docker_client_creator,
    )
    image_pull_operation = providers.Factory(
        create_image_pull_operation,
        reporter=reporter,
        docker_client_creator=docker_client_creator,
    )
    agent_version_checker = providers.Factory(
        create_agent_version_checker,
        reporter=reporter,
        docker_client_creator=docker_client_creator,
    )
    image_setup_operation = providers.Factory(
        ImageSetupOperation,
        reporter=reporter,
        pull_operation=pull_operation,
        agent_version_checker=agent_version_checker,
    )


class ApplicationContainer(containers.DeclarativeContainer):
    docker_client_creator = providers.Object(create_pull_client)
    console_reporter = providers.Factory(ConsoleOperationReporter)
    textual_reporter = providers.Factory(ExecutionReporter)
    execution_container = providers.Factory(
        ExecutionContainer,
        docker_client_creator=docker_client_creator,
    )
