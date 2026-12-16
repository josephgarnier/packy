"""Unit tests for :class:`Logger`.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Future library
from __future__ import annotations

# Local application
import packy.core.logger as logger_module
from packy.core.logger import Logger

# Third-party
import pytest
from PySide6 import QtCore
from PySide6.QtCore import QtMsgType

# Standard library
from io import TextIOBase
from pathlib import Path
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    # Third-party
    from pytest_mock import MockerFixture

    # Standard library
    from collections.abc import Generator
    from unittest.mock import MagicMock, Mock


###############################################################################
### Helpers
###############################################################################
# -----------------------------------------------------------------------------
class HandlerInstallationAbort(BaseException):
    """Represent a non-Exception abort during Qt handler installation."""


###############################################################################
### Fixtures
###############################################################################
# -----------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def qt_install_message_handler_mock(mocker: MockerFixture) -> Generator[MagicMock]:
    """Isolate Qt's process-wide handler and restore clean Logger state."""
    # Setup
    previous_handler = mocker.sentinel.previous_handler
    message_handler_mock: MagicMock = mocker.patch.object(
        logger_module,
        "qInstallMessageHandler",
        autospec=True,
        return_value=previous_handler,
    )

    Logger.stop()
    message_handler_mock.reset_mock()

    yield message_handler_mock

    # Teardown
    message_handler_mock.side_effect = None
    message_handler_mock.return_value = previous_handler
    Logger.stop()


# -----------------------------------------------------------------------------
@pytest.fixture
def message_context_mock(mocker: MockerFixture) -> Mock:
    """Provide stable Qt source metadata consumed only as message data."""
    return mocker.Mock(
        name="message_context",
        spec=QtCore.QMessageLogContext,
        file="worker.py",
        line=24,
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def fixed_runtime(mocker: MockerFixture) -> str:
    """Provide deterministic timestamp, process, and Qt thread log metadata."""
    timestamp = "2026-08-05T12:34:56.789+02:00"
    process_id = 731
    thread = mocker.sentinel.qt_thread

    date_time_cls_mock: MagicMock = mocker.patch.object(
        logger_module,
        "QDateTime",
        autospec=True,
        spec_set=True,
    )
    date_time_cls_mock.currentDateTime.return_value.toString.return_value = timestamp
    mocker.patch.object(
        logger_module.os,
        "getpid",
        autospec=True,
        return_value=process_id,
    )
    qt_thread_cls_mock: MagicMock = mocker.patch.object(
        logger_module,
        "QThread",
        autospec=True,
        spec_set=True,
    )
    qt_thread_cls_mock.currentThread.return_value = thread

    return f"[{timestamp}][{process_id},0x{id(thread):x}]"


###############################################################################
### Tests
###############################################################################
###############################################################################
class TestLoggerConstruction:
    """Cover Logger construction and its effect on logging state."""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_construction_does_not_activate_logging(
        self,
        qt_install_message_handler_mock: MagicMock,
    ) -> None:
        """Constructing Logger leaves process-wide logging inactive."""
        # Act
        logger = Logger()

        # Assert
        assert isinstance(logger, Logger)
        assert Logger.is_active() is False
        qt_install_message_handler_mock.assert_not_called()


###############################################################################
class TestLoggerStart:
    """Cover Logger startup, filtering modes, and failure cleanup."""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    @pytest.mark.technique_state_transition
    def test_activates_file_logging_and_installs_handler(
        self,
        qt_install_message_handler_mock: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Default startup creates the log file and installs the Qt handler."""
        # Arrange
        log_path = tmp_path / "application.log"

        # Act
        started = Logger.start(log_path)

        # Assert
        assert started is True
        assert Logger.is_active() is True
        assert log_path.exists() is True
        qt_install_message_handler_mock.assert_called_once_with(Logger.q_message_handler)

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_equivalence_partitioning
    def test_preserves_existing_log_content(
        self,
        tmp_path: Path,
    ) -> None:
        """Starting with an existing file preserves its UTF-8 content."""
        # Arrange
        log_path = tmp_path / "application.log"
        existing_content = "existing café entry\n"
        log_path.write_text(existing_content, encoding="utf-8")

        # Act
        started = Logger.start(log_path)
        stopped = Logger.stop()

        # Assert
        assert started is True
        assert stopped is True
        assert log_path.read_text(encoding="utf-8") == existing_content

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_equivalence_partitioning
    @pytest.mark.technique_state_transition
    def test_none_level_installs_handler_without_opening_file(
        self,
        qt_install_message_handler_mock: MagicMock,
        tmp_path: Path,
    ) -> None:
        """A None threshold installs a discard handler without file activity."""
        # Arrange
        log_path = tmp_path / "disabled.log"

        # Act
        started = Logger.start(
            log_path,
            min_log_level=None,
        )

        # Assert
        assert started is True
        assert Logger.is_active() is False
        assert log_path.exists() is False
        qt_install_message_handler_mock.assert_called_once_with(Logger.q_message_handler)

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_state_transition
    def test_when_file_logging_is_active_returns_false_without_reinstalling_handler(
        self,
        qt_install_message_handler_mock: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Repeated startup preserves the active file and handler."""
        # Arrange
        first_path = tmp_path / "first.log"
        second_path = tmp_path / "second.log"
        assert Logger.start(first_path) is True

        # Act
        started = Logger.start(second_path)

        # Assert
        assert started is False
        assert Logger.is_active() is True
        assert second_path.exists() is False
        qt_install_message_handler_mock.assert_called_once_with(Logger.q_message_handler)

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_state_transition
    def test_when_discarding_handler_is_installed_returns_false_without_opening_file(
        self,
        qt_install_message_handler_mock: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Repeated startup is rejected even when no log file is active."""
        # Arrange
        disabled_path = tmp_path / "disabled.log"
        second_path = tmp_path / "second.log"
        assert Logger.start(disabled_path, min_log_level=None) is True
        assert Logger.is_active() is False

        # Act
        started = Logger.start(second_path)

        # Assert
        assert started is False
        assert Logger.is_active() is False
        assert disabled_path.exists() is False
        assert second_path.exists() is False
        qt_install_message_handler_mock.assert_called_once_with(Logger.q_message_handler)

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_invalid_input
    @pytest.mark.technique_equivalence_partitioning
    def test_with_invalid_minimum_level_raises_value_error(
        self,
        qt_install_message_handler_mock: MagicMock,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """An unsupported minimum level is rejected without side effects."""
        # Arrange
        log_path = tmp_path / "application.log"
        invalid_log_level = cast(
            "QtMsgType",
            mocker.sentinel.invalid_log_level,
        )

        # Act / Assert
        with pytest.raises(ValueError, match=r"^Invalid log level:"):
            Logger.start(
                log_path,
                min_log_level=invalid_log_level,
            )

        assert Logger.is_active() is False
        assert log_path.exists() is False
        qt_install_message_handler_mock.assert_not_called()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_failure_error_path
    @pytest.mark.technique_equivalence_partitioning
    def test_with_unopenable_path_raises_oserror(
        self,
        qt_install_message_handler_mock: MagicMock,
        tmp_path: Path,
    ) -> None:
        """An unopenable path raises without activating or installing logging."""
        # Arrange
        log_path = tmp_path / "missing" / "application.log"

        # Act / Assert
        with pytest.raises(FileNotFoundError):
            Logger.start(log_path)

        assert Logger.is_active() is False
        qt_install_message_handler_mock.assert_not_called()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_failure_error_path
    @pytest.mark.technique_branch
    def test_closes_file_before_propagating_handler_installation_abort(
        self,
        qt_install_message_handler_mock: MagicMock,
        mocker: MockerFixture,
    ) -> None:
        """A handler-install abort closes the opened file and resets state."""
        # Arrange
        log_path_mock = mocker.create_autospec(
            Path,
            instance=True,
            spec_set=True,
        )
        log_file_mock = mocker.create_autospec(
            TextIOBase,
            instance=True,
            spec_set=True,
        )
        log_path_mock.open.return_value = log_file_mock

        interruption = HandlerInstallationAbort()
        qt_install_message_handler_mock.side_effect = interruption

        # Act / Assert
        with pytest.raises(HandlerInstallationAbort) as exc_info:
            Logger.start(log_path_mock)

        assert exc_info.value is interruption
        assert Logger.is_active() is False
        assert Logger.stop() is False
        log_path_mock.open.assert_called_once_with(
            mode="a",
            buffering=1,
            encoding="utf-8",
        )
        log_file_mock.close.assert_called_once_with()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_failure_error_path
    @pytest.mark.technique_branch
    def test_without_file_resets_state_before_propagating_handler_installation_abort(
        self,
        qt_install_message_handler_mock: MagicMock,
        tmp_path: Path,
    ) -> None:
        """A discard-handler installation abort leaves no installed state."""
        # Arrange
        log_path = tmp_path / "disabled.log"
        interruption = HandlerInstallationAbort()
        qt_install_message_handler_mock.side_effect = interruption

        # Act / Assert
        with pytest.raises(HandlerInstallationAbort) as exc_info:
            Logger.start(
                log_path,
                min_log_level=None,
            )

        assert exc_info.value is interruption
        assert Logger.is_active() is False
        assert Logger.stop() is False
        assert log_path.exists() is False


###############################################################################
class TestLoggerStop:
    """Cover handler restoration and cleanup across installed states."""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    @pytest.mark.technique_state_transition
    def test_restores_previous_handler_and_closes_file(
        self,
        qt_install_message_handler_mock: MagicMock,
        mocker: MockerFixture,
    ) -> None:
        """Stopping file logging restores the prior handler and closes the file."""
        # Arrange
        log_path_mock = mocker.create_autospec(
            Path,
            instance=True,
            spec_set=True,
        )
        log_file_mock = mocker.create_autospec(
            TextIOBase,
            instance=True,
            spec_set=True,
        )
        previous_handler = mocker.sentinel.previous_handler

        log_path_mock.open.return_value = log_file_mock
        qt_install_message_handler_mock.return_value = previous_handler
        assert Logger.start(log_path_mock) is True

        execution_trace_mock = mocker.Mock(name="logger_stop_execution_trace")
        execution_trace_mock.attach_mock(qt_install_message_handler_mock, "install")
        execution_trace_mock.attach_mock(log_file_mock, "log_file")

        # Act
        stopped = Logger.stop()

        # Assert
        assert stopped is True
        assert Logger.is_active() is False
        assert execution_trace_mock.mock_calls == [
            mocker.call.install(previous_handler),
            mocker.call.log_file.close(),
        ]

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_state_transition
    @pytest.mark.technique_branch
    def test_discarding_handler_restores_previous_handler_without_file(
        self,
        qt_install_message_handler_mock: MagicMock,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """Stopping discard mode restores the handler despite no active file."""
        # Arrange
        log_path = tmp_path / "disabled.log"
        previous_handler = mocker.sentinel.previous_handler

        qt_install_message_handler_mock.return_value = previous_handler
        assert Logger.start(log_path, min_log_level=None) is True
        assert Logger.is_active() is False

        qt_install_message_handler_mock.reset_mock()

        # Act
        stopped = Logger.stop()

        # Assert
        assert stopped is True
        assert Logger.is_active() is False
        assert log_path.exists() is False
        qt_install_message_handler_mock.assert_called_once_with(previous_handler)

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_state_transition
    def test_when_inactive_returns_false_without_restoring_handler(
        self,
        qt_install_message_handler_mock: MagicMock,
    ) -> None:
        """Stopping while inactive is a side-effect-free no-op."""
        # Arrange
        assert Logger.is_active() is False

        # Act
        stopped = Logger.stop()

        # Assert
        assert stopped is False
        assert Logger.is_active() is False
        qt_install_message_handler_mock.assert_not_called()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_failure_error_path
    @pytest.mark.technique_state_transition
    @pytest.mark.technique_branch
    def test_with_file_cleans_up_before_propagating_restoration_abort(
        self,
        qt_install_message_handler_mock: MagicMock,
        mocker: MockerFixture,
    ) -> None:
        """A restoration abort closes the file and clears installed state."""
        # Arrange
        log_path_mock = mocker.create_autospec(
            Path,
            instance=True,
            spec_set=True,
        )
        log_file_mock = mocker.create_autospec(
            TextIOBase,
            instance=True,
            spec_set=True,
        )
        previous_handler = mocker.sentinel.previous_handler
        log_path_mock.open.return_value = log_file_mock

        qt_install_message_handler_mock.return_value = previous_handler
        assert Logger.start(log_path_mock) is True

        qt_install_message_handler_mock.reset_mock()
        interruption = HandlerInstallationAbort()
        qt_install_message_handler_mock.side_effect = interruption

        # Act / Assert
        with pytest.raises(HandlerInstallationAbort) as exc_info:
            Logger.stop()

        assert exc_info.value is interruption
        assert Logger.is_active() is False
        assert Logger.stop() is False
        log_file_mock.close.assert_called_once_with()
        qt_install_message_handler_mock.assert_called_once_with(previous_handler)

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_failure_error_path
    @pytest.mark.technique_state_transition
    @pytest.mark.technique_branch
    def test_without_file_cleans_up_before_propagating_restoration_abort(
        self,
        qt_install_message_handler_mock: MagicMock,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """A discard-handler restoration abort still clears installed state."""
        # Arrange
        log_path = tmp_path / "disabled.log"
        previous_handler = mocker.sentinel.previous_handler

        qt_install_message_handler_mock.return_value = previous_handler
        assert Logger.start(log_path, min_log_level=None) is True
        assert Logger.is_active() is False

        qt_install_message_handler_mock.reset_mock()
        interruption = HandlerInstallationAbort()
        qt_install_message_handler_mock.side_effect = interruption

        # Act / Assert
        with pytest.raises(HandlerInstallationAbort) as exc_info:
            Logger.stop()

        assert exc_info.value is interruption
        assert Logger.is_active() is False
        assert Logger.stop() is False
        assert log_path.exists() is False
        qt_install_message_handler_mock.assert_called_once_with(
            previous_handler,
        )


###############################################################################
class TestLoggerMessageHandler:
    """Cover filtering, formatting, output routing, and fatal flushing."""

    # -------------------------------------------------------------------------
    @pytest.mark.parametrize(
        ("msg_type", "expected_level"),
        [
            pytest.param(
                QtMsgType.QtDebugMsg,
                "DEBUG",
                id="debug",
                marks=[
                    pytest.mark.scenario_happy_path,
                    pytest.mark.technique_boundary_value_analysis,
                    pytest.mark.technique_branch,
                ],
            ),
            pytest.param(
                QtMsgType.QtInfoMsg,
                "INFO",
                id="info",
                marks=[
                    pytest.mark.scenario_alternate_path,
                    pytest.mark.technique_boundary_value_analysis,
                    pytest.mark.technique_branch,
                ],
            ),
            pytest.param(
                QtMsgType.QtWarningMsg,
                "WARNING",
                id="warning",
                marks=[
                    pytest.mark.scenario_alternate_path,
                    pytest.mark.technique_boundary_value_analysis,
                    pytest.mark.technique_branch,
                ],
            ),
            pytest.param(
                QtMsgType.QtCriticalMsg,
                "CRITICAL",
                id="critical",
                marks=[
                    pytest.mark.scenario_alternate_path,
                    pytest.mark.technique_boundary_value_analysis,
                    pytest.mark.technique_branch,
                ],
            ),
        ],
    )
    def test_writes_exact_file_and_console_entry(
        self,
        message_context_mock: Mock,
        fixed_runtime: str,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
        msg_type: QtMsgType,
        expected_level: str,
    ) -> None:
        """Each non-fatal severity at its threshold produces an exact entry."""
        # Arrange
        log_path = tmp_path / "application.log"
        message = "test ready"

        log_path.write_text("existing entry\n", encoding="utf-8")
        monkeypatch.delattr(
            logger_module.sys,
            "frozen",
            raising=False,
        )  # force development mode for _log_message

        assert Logger.start(log_path, min_log_level=msg_type) is True

        expected = (
            f"{fixed_runtime}"
            f"[{message_context_mock.file}:{message_context_mock.line}]"
            f"[{expected_level}]: {message}"
        )

        # Act
        Logger.q_message_handler(
            msg_type,
            message_context_mock,
            message,
        )
        stopped = Logger.stop()
        captured = capsys.readouterr()

        # Assert
        assert stopped is True
        assert log_path.read_text(encoding="utf-8") == f"existing entry\n{expected}\n"
        assert captured.out == f"{expected}\n"
        assert captured.err == ""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_boundary_value_analysis
    @pytest.mark.technique_branch
    def test_fatal_message_above_threshold_is_written_and_flushed(
        self,
        message_context_mock: Mock,
        fixed_runtime: str,
        mocker: MockerFixture,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A fatal message above the threshold is written and flushed."""
        # Arrange
        log_path_mock = mocker.create_autospec(
            Path,
            instance=True,
            spec_set=True,
        )
        log_file_mock = mocker.create_autospec(
            TextIOBase,
            instance=True,
            spec_set=True,
        )
        log_path_mock.open.return_value = log_file_mock

        monkeypatch.delattr(
            logger_module.sys,
            "frozen",
            raising=False,
        )  # force development mode for _log_message

        assert Logger.start(log_path_mock, min_log_level=QtMsgType.QtWarningMsg) is True

        expected = (
            f"{fixed_runtime}"
            f"[{message_context_mock.file}:{message_context_mock.line}]"
            "[FATAL]: unrecoverable"
        )

        # Act
        Logger.q_message_handler(
            QtMsgType.QtFatalMsg,
            message_context_mock,
            "unrecoverable",
        )
        stopped = Logger.stop()
        captured = capsys.readouterr()

        # Assert
        assert stopped is True
        log_file_mock.write.assert_called_once_with(f"{expected}\n")
        log_file_mock.flush.assert_called_once_with()
        assert captured.out == f"{expected}\n"
        assert captured.err == ""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_boundary_value_analysis
    @pytest.mark.technique_branch
    def test_below_minimum_level_emits_no_output(
        self,
        message_context_mock: Mock,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A message below the configured minimum produces no output."""
        # Arrange
        log_path = tmp_path / "application.log"
        monkeypatch.delattr(
            logger_module.sys,
            "frozen",
            raising=False,
        )
        assert (
            Logger.start(
                log_path,
                min_log_level=QtMsgType.QtWarningMsg,
            )
            is True
        )

        # Act
        Logger.q_message_handler(
            QtMsgType.QtInfoMsg,
            message_context_mock,
            "filtered",
        )
        stopped = Logger.stop()
        captured = capsys.readouterr()

        # Assert
        assert stopped is True
        assert log_path.read_text(encoding="utf-8") == ""
        assert captured.out == ""
        assert captured.err == ""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_equivalence_partitioning
    @pytest.mark.technique_branch
    def test_when_logging_is_disabled_discards_message(
        self,
        message_context_mock: Mock,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A None minimum level discards messages without opening a file."""
        # Arrange
        log_path = tmp_path / "disabled.log"
        assert (
            Logger.start(
                log_path,
                min_log_level=None,
            )
            is True
        )

        # Act
        Logger.q_message_handler(
            QtMsgType.QtFatalMsg,
            message_context_mock,
            "discarded",
        )
        stopped = Logger.stop()
        captured = capsys.readouterr()

        # Assert
        assert stopped is True
        assert Logger.is_active() is False
        assert log_path.exists() is False
        assert captured.out == ""
        assert captured.err == ""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_state_transition
    @pytest.mark.technique_branch
    @pytest.mark.usefixtures("fixed_runtime")
    def test_while_inactive_emits_no_output(
        self,
        qt_install_message_handler_mock: MagicMock,
        message_context_mock: Mock,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A message received before startup produces no logging output."""
        # Act
        Logger.q_message_handler(
            QtMsgType.QtInfoMsg,
            message_context_mock,
            "ignored",
        )
        captured = capsys.readouterr()

        # Assert
        assert Logger.is_active() is False
        assert captured.out == ""
        assert captured.err == ""
        qt_install_message_handler_mock.assert_not_called()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    @pytest.mark.technique_branch
    def test_in_non_dev_mode_writes_only_to_file(
        self,
        message_context_mock: Mock,
        fixed_runtime: str,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """Frozen mode preserves file output while suppressing stdout."""
        # Arrange
        log_path = tmp_path / "application.log"

        monkeypatch.setattr(
            logger_module.sys,
            "frozen",
            True,
            raising=False,
        )  # force non-development mode for _log_message

        assert Logger.start(log_path, min_log_level=QtMsgType.QtInfoMsg) is True

        expected = (
            f"{fixed_runtime}"
            f"[{message_context_mock.file}:{message_context_mock.line}]"
            "[INFO]: packaged"
        )

        # Act
        Logger.q_message_handler(
            QtMsgType.QtInfoMsg,
            message_context_mock,
            "packaged",
        )
        stopped = Logger.stop()
        captured = capsys.readouterr()

        # Assert
        assert stopped is True
        assert log_path.read_text(encoding="utf-8") == f"{expected}\n"
        assert captured.out == ""
        assert captured.err == ""

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_invalid_input
    @pytest.mark.technique_equivalence_partitioning
    @pytest.mark.technique_branch
    def test_with_unrecognized_message_type_raises_key_error(
        self,
        message_context_mock: Mock,
        mocker: MockerFixture,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """An unknown enabled message type raises KeyError without output."""
        # Arrange
        log_path = tmp_path / "application.log"
        invalid_msg_type = cast(
            "QtMsgType",
            mocker.sentinel.invalid_message_type,
        )
        assert Logger.start(log_path) is True

        # Act
        with pytest.raises(KeyError) as exc_info:
            Logger.q_message_handler(
                invalid_msg_type,
                message_context_mock,
                "unsupported",
            )

        stopped = Logger.stop()
        captured = capsys.readouterr()

        # Assert
        assert exc_info.value.args == (invalid_msg_type,)
        assert stopped is True
        assert log_path.read_text(encoding="utf-8") == ""
        assert captured.out == ""
        assert captured.err == ""
