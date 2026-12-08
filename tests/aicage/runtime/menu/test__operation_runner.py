from unittest import TestCase, mock

from aicage.runtime.menu._execution_scope import _operation_runner_scope


class OperationRunnerTests(TestCase):
    @staticmethod
    def test_run_passes_the_scope_reporter_to_the_operation() -> None:
        reporter = mock.Mock()
        operation = mock.Mock()

        with _operation_runner_scope(reporter) as runner:
            runner.run(operation)

        operation.assert_called_once_with(reporter)

    @staticmethod
    def test_run_uses_a_distinct_reporter_for_each_scope() -> None:
        first_reporter = mock.Mock()
        second_reporter = mock.Mock()
        first_operation = mock.Mock()
        second_operation = mock.Mock()

        with _operation_runner_scope(first_reporter) as runner:
            runner.run(first_operation)
        with _operation_runner_scope(second_reporter) as runner:
            runner.run(second_operation)

        first_operation.assert_called_once_with(first_reporter)
        second_operation.assert_called_once_with(second_reporter)
