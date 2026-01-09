import pytest
from unittest.mock import MagicMock, patch
from azure.functions import Context
from logging import getLogger
from services.logging import LoggerBuilder, Logger


@pytest.fixture
def mock_context():
    context = MagicMock(spec=Context)
    context.trace_context.Traceparent = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    context.trace_context.Tracestate = "congo=t61rcWkgMzE"
    context.invocation_id = "invocation_id"
    return context


def test_logger_methods(mock_context):
    logger = Logger("test_logger", "invocation_id", "operation_id")

    with patch.object(getLogger("test_logger"), 'info') as mock_info, \
            patch.object(getLogger("test_logger"), 'warning') as mock_warning, \
            patch.object(getLogger("test_logger"), 'error') as mock_error, \
            patch.object(getLogger("test_logger"), 'exception') as mock_exception, \
            patch('services.logging.track_custom_event') as mock_track_event:

        logger.info("info message")
        mock_info.assert_called_once_with(
            "info message", extra={"InvocationId": "invocation_id"})

        logger.warning("warning message")
        mock_warning.assert_called_once_with(
            "warning message", extra={"InvocationId": "invocation_id"})

        logger.error("error message")
        mock_error.assert_called_once_with(
            "error message", extra={"InvocationId": "invocation_id"})

        logger.exception("exception message")
        mock_exception.assert_called_once_with("exception message", extra={
                                               "InvocationId": "invocation_id"})

        logger.track_event("event_name", {"key": "value"})
        mock_track_event.assert_called_once_with(
            "event_name", {"key": "value", "InvocationId": "invocation_id"})
