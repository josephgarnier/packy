"""Fixtures shared by the test suite.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from packy.constants.settings_keys import WorkspaceSettings
from packy.core.app import App
from packy.core.app_lifecycle import AppLifecycle, AppState
from packy.core.batch import Batch
from packy.core.batch_workspace import BatchWorkspace
from packy.core.logger import Logger
from packy.ui.main_window import MainWindow
from tests.unit.test_batch_workspace import (
    batch_workspace_dialogs_mocks,  # noqa: F401 Fixture for tests
)

# Third-party
import pytest
from PySide6 import QtCore
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QMessageBox

# Standard library
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, Any
from unittest.mock import MagicMock

if TYPE_CHECKING:
    # Local application
    from packy.core.app_config import AppConfig
    from tests.unit.test_batch_workspace import (
        BatchWorkspaceDialogsMocks,
    )

    # Third-party
    from PySide6.QtWidgets import QApplication
    from pytest_mock import MockerFixture
    from pytestqt.qtbot import QtBot

    # Standard library
    from collections.abc import Callable, Generator
    from pathlib import Path
    from unittest.mock import MagicMock, Mock


###############################################################################
### Test Contexts
###############################################################################
# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class LaunchedAppContext:
    """Expose app, spies on components and the previous session context."""

    spies: Spies
    execution_tracer: Mock
    app: App
    previous_session: SessionContext | None
    main_window_dialogs_mocks: MainWindowDialogsMocks
    batch_workspace_dialogs_mocks: BatchWorkspaceDialogsMocks


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class SessionContext:
    """Store paths associated with a simulated previous session."""

    recent_batches: list[Path]
    previous_batch: Path


###############################################################################
### Test Doubles
###############################################################################
# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class Spies:
    """Group the application spies used by functional tests."""

    app: AppSpies
    main_window: MainWindowSpies
    batch_workspace: BatchWorkspaceSpies
    batch: BatchSpies


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class AppSpies:
    """Group spies for application lifecycle methods."""

    initialize_spy: MagicMock
    run_spy: MagicMock
    post_run_spy: MagicMock
    dispose_spy: MagicMock


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class MainWindowSpies:
    """Group spies for main-window operations."""

    restore_last_batch_spy: MagicMock
    new_batch_spy: MagicMock
    open_batch_spy: MagicMock
    open_recent_batch_spy: MagicMock
    save_batch_spy: MagicMock
    save_as_batch_spy: MagicMock
    close_batch_spy: MagicMock
    close_event_spy: MagicMock


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class BatchWorkspaceSpies:
    """Group spies for batch workspace operations."""

    create_batch_spy: MagicMock
    open_last_batch_spy: MagicMock
    open_recent_batch_spy: MagicMock
    open_batch_spy: MagicMock
    activate_batch_spy: MagicMock
    save_current_batch_spy: MagicMock
    save_current_batch_as_spy: MagicMock
    close_current_batch_spy: MagicMock


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class BatchSpies:
    """Group spies for batch construction, loading, and saving."""

    batch_spy: MagicMock
    save_spy: MagicMock
    load_spy: MagicMock


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class MainWindowDialogsMocks:
    """Expose the dialog collaborator patched at the MainWindow boundary."""

    confirm_open_new_batch: MagicMock
    confirm_quit_app: MagicMock


###############################################################################
### Fixtures
###############################################################################
# -----------------------------------------------------------------------------
@pytest.fixture
def launched_app(
    _spies: Spies,
    _execution_tracer: Mock,
    qapp: QApplication,
    app_config: AppConfig,
    _main_window_dialogs_mocks: MainWindowDialogsMocks,
    batch_workspace_dialogs_mocks: BatchWorkspaceDialogsMocks,  # noqa: F811
    qtbot: QtBot,
    mocker: MockerFixture,
) -> Generator[LaunchedAppContext]:
    """Provide a launched application without a previous session."""
    yield from _launched_app_context(
        mocker=mocker,
        spies=_spies,
        execution_tracer=_execution_tracer,
        qapp=qapp,
        app_config=app_config,
        previous_session=None,
        main_window_dialogs_mocks=_main_window_dialogs_mocks,
        batch_workspace_dialogs_mocks=batch_workspace_dialogs_mocks,
        qtbot=qtbot,
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def launched_app_with_session(
    _spies: Spies,
    _execution_tracer: Mock,
    qapp: QApplication,
    app_config: AppConfig,
    _previous_session: SessionContext,
    _main_window_dialogs_mocks: MainWindowDialogsMocks,
    batch_workspace_dialogs_mocks: BatchWorkspaceDialogsMocks,  # noqa: F811
    qtbot: QtBot,
    mocker: MockerFixture,
) -> Generator[LaunchedAppContext]:
    """Provide a launched application with a previous session."""
    yield from _launched_app_context(
        mocker=mocker,
        spies=_spies,
        execution_tracer=_execution_tracer,
        qapp=qapp,
        app_config=app_config,
        previous_session=_previous_session,
        main_window_dialogs_mocks=_main_window_dialogs_mocks,
        batch_workspace_dialogs_mocks=batch_workspace_dialogs_mocks,
        qtbot=qtbot,
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def launched_app_with_broken_session(
    _spies: Spies,
    _execution_tracer: Mock,
    qapp: QApplication,
    app_config: AppConfig,
    _broken_previous_session: SessionContext,
    _main_window_dialogs_mocks: MainWindowDialogsMocks,
    batch_workspace_dialogs_mocks: BatchWorkspaceDialogsMocks,  # noqa: F811
    qtbot: QtBot,
    mocker: MockerFixture,
) -> Generator[LaunchedAppContext]:
    """Provide a launched application with a broken previous session."""
    yield from _launched_app_context(
        mocker=mocker,
        spies=_spies,
        execution_tracer=_execution_tracer,
        qapp=qapp,
        app_config=app_config,
        previous_session=_broken_previous_session,
        main_window_dialogs_mocks=_main_window_dialogs_mocks,
        batch_workspace_dialogs_mocks=batch_workspace_dialogs_mocks,
        qtbot=qtbot,
    )


# -----------------------------------------------------------------------------
def _launched_app_context(
    spies: Spies,
    execution_tracer: Mock,
    qapp: QApplication,
    app_config: AppConfig,
    previous_session: SessionContext | None,
    main_window_dialogs_mocks: MainWindowDialogsMocks,
    batch_workspace_dialogs_mocks: BatchWorkspaceDialogsMocks,  # noqa: F811
    qtbot: QtBot,
    mocker: MockerFixture,
) -> Generator[LaunchedAppContext]:
    """Run a fully initialized application with a logger and a main window."""
    # Setup
    assert isinstance(qapp, App)
    app_exec_mock: MagicMock = mocker.patch.object(
        qapp,
        "exec",
        autospec=True,
        return_value=0,
    )

    try:
        # Reset traces from session creation
        mocker.resetall()
        execution_tracer.mock_calls.clear()

        # Initialize logging
        logger_started = Logger.start(app_config.log_file_path, app_config.min_log_level)
        if not logger_started:
            QtCore.qWarning("Debug logger cannot be started!")
            pytest.fail("Debug logger cannot be started")

        # Launch application
        assert qapp.state is AppState.CREATED
        qapp.initialize(app_config)
        exit_code = qapp.run()
        assert qapp.state is AppState.RUNNING
        assert exit_code == 0
        app_exec_mock.assert_called_once_with()

        assert qapp.main_window is not None
        qtbot.waitUntil(qapp.main_window.isVisible)

        yield LaunchedAppContext(
            spies=spies,
            execution_tracer=execution_tracer,
            app=qapp,
            previous_session=previous_session,
            main_window_dialogs_mocks=main_window_dialogs_mocks,
            batch_workspace_dialogs_mocks=batch_workspace_dialogs_mocks,
        )
    finally:
        # Teardown
        if qapp.state is AppState.RUNNING:
            assert qapp.main_window is not None
            qapp.main_window.hide() # Force-hide the main window without triggering closeEvent()
            qapp.aboutToQuit.emit()  # It simulates a user pressing the close button to trigger QApplication.exit(), then call app.post_run() and the FINISH transition
            assert qapp.state is AppState.FINISHED
        qapp.dispose()
        logger_stopped = Logger.stop()
        if not logger_stopped:
            QtCore.qWarning("Debug logger cannot be stopped!")
            pytest.fail("Debug logger cannot be stopped")

        assert qapp.state is AppState.DISPOSED
        qapp._lifecycle = AppLifecycle()  # pyright: ignore[reportAttributeAccessIssue, reportPrivateUsage] Forces the app to be in the first state to be in a fresh state for the next tests.


# -----------------------------------------------------------------------------
@pytest.fixture
def _spies(mocker: MockerFixture) -> Spies:
    """Install spies for application and batch interactions.

    Args:
        mocker (MockerFixture): Mocking fixture used to install the spies.

    Returns:
        Spies: Installed spies grouped by their owning components.
    """
    return Spies(
        app=AppSpies(
            initialize_spy=mocker.spy(App, "initialize"),
            run_spy=mocker.spy(App, "run"),
            post_run_spy=mocker.spy(App, "post_run"),
            dispose_spy=mocker.spy(App, "dispose"),
        ),
        main_window=MainWindowSpies(
            restore_last_batch_spy=mocker.spy(MainWindow, "restore_last_batch"),
            new_batch_spy=mocker.spy(MainWindow, "_new_batch"),
            open_batch_spy=mocker.spy(MainWindow, "_open_batch"),
            open_recent_batch_spy=mocker.spy(MainWindow, "_open_recent_batch"),
            save_batch_spy=mocker.spy(MainWindow, "_save_batch"),
            save_as_batch_spy=mocker.spy(MainWindow, "_save_batch_as"),
            close_batch_spy=mocker.spy(MainWindow, "_close_batch"),
            close_event_spy=mocker.spy(MainWindow, "closeEvent"),
        ),
        batch_workspace=BatchWorkspaceSpies(
            create_batch_spy=mocker.spy(BatchWorkspace, "create_batch"),
            open_last_batch_spy=mocker.spy(BatchWorkspace, "open_last_batch"),
            open_recent_batch_spy=mocker.spy(BatchWorkspace, "open_recent_batch"),
            open_batch_spy=mocker.spy(BatchWorkspace, "open_batch"),
            activate_batch_spy=mocker.spy(BatchWorkspace, "activate_batch"),
            save_current_batch_spy=mocker.spy(BatchWorkspace, "save_current_batch"),
            save_current_batch_as_spy=mocker.spy(BatchWorkspace, "save_current_batch_as"),
            close_current_batch_spy=mocker.spy(BatchWorkspace, "close_current_batch"),
        ),
        batch=BatchSpies(
            batch_spy=mocker.spy(Batch, "__init__"),
            save_spy=mocker.spy(Batch, "save"),
            load_spy=mocker.spy(Batch, "load"),
        ),
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def _previous_session(tmp_path: Path) -> SessionContext:
    """Create and register a saved batch as the previous session.

    The fixture writes a batch file under ``tmp_path`` and stores its path in the
    workspace recent-batch settings.

    Args:
        tmp_path (Path): Temporary directory in which to save the batch.

    Returns:
        SessionContext: Paths associated with the simulated previous session.
    """
    # Setup
    batch_path = (tmp_path / "default-batch.json").resolve()
    batch = Batch(batch_path)
    batch.save()
    assert batch_path.exists() is True

    recent_batches: list[Path] = []
    recent_batches.insert(0, batch.file_path)

    settings = QSettings()
    settings.beginGroup(WorkspaceSettings.SETTINGS_GROUP)
    settings.setValue(
        WorkspaceSettings.RECENT_BATCHES,
        recent_batches,
    )
    settings.endGroup()
    settings.sync()

    return SessionContext(
        recent_batches=recent_batches,
        previous_batch=batch.file_path,
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def _broken_previous_session(_previous_session: SessionContext) -> SessionContext:
    """Remove the saved batch associated with a previous session.

    Args:
        previous_session (SessionContext): Existing simulated session to break.

    Returns:
        SessionContext: Session whose previous batch path no longer exists.
    """
    previous_batch = _previous_session.previous_batch
    previous_batch.unlink()
    assert previous_batch.exists() is False

    return _previous_session


# -----------------------------------------------------------------------------
@pytest.fixture
def _main_window_dialogs_mocks(
    mocker: MockerFixture,
) -> MainWindowDialogsMocks:
    """Patch the MainWindow dialog collaborator without testing dialog internals."""
    # Setup
    confirm_open_new_batch: MagicMock = mocker.patch.object(
        MainWindow,
        "_confirm_open_new_batch",
        autospec=True,
        return_value=QMessageBox.StandardButton.Cancel,
    )
    confirm_quit_app: MagicMock = mocker.patch.object(
        MainWindow,
        "_confirm_quit_app",
        autospec=True,
        return_value=QMessageBox.StandardButton.Cancel,
    )

    return MainWindowDialogsMocks(
        confirm_open_new_batch=confirm_open_new_batch,
        confirm_quit_app=confirm_quit_app,
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def _execution_tracer(
    _spies: Spies,
    _main_window_dialogs_mocks: MainWindowDialogsMocks,
    batch_workspace_dialogs_mocks: BatchWorkspaceDialogsMocks,  # noqa: F811
    mocker: MockerFixture,
) -> Mock:
    """Provide a centralized execution trace for all application interactions."""
    # Setup
    execution_trace_mock: Mock = mocker.Mock(name="execution_trace")

    # Attach application spies defined in Spies object
    for group_name in ("app", "main_window", "batch_workspace", "batch"):
        spy_group = getattr(_spies, group_name)

        group_trace: Mock = mocker.Mock(name=f"{group_name}_execution_trace")
        execution_trace_mock.attach_mock(group_trace, group_name)

        for spy_field in fields(spy_group):
            spy_name = spy_field.name
            trace_name = spy_name.removesuffix("_spy")

            if spy_name == "batch_spy":
                trace_name = "construct"

            spy = getattr(spy_group, spy_name)

            # Special handling for Qt close events
            if spy_name == "close_event_spy":
                # Create a dedicated trace mock.
                close_event_trace: Mock = mocker.Mock(name=trace_name)

                # Preserve pytest-mock's original implementation wrapper
                original_side_effect: Callable[..., Any] = spy.side_effect
                assert callable(original_side_effect)

                def traced_close_event_side_effect(
                    *args: object,
                    _original: Callable[..., Any] = original_side_effect,
                    _trace: Mock = close_event_trace,
                    **kwargs: object,
                ) -> object:
                    """Trace a safe representation of the Qt close event."""
                    # Record only stable Python values
                    _trace(
                        (args[0]),
                        type(args[1]).__name__,
                    )

                    # Execute pytest-mock's original spy implementation
                    return _original(*args, **kwargs)

                # Extend the spy's existing side_effect instead of replacing its behavior
                spy.side_effect = traced_close_event_side_effect

                # Attach the safe trace to the centralized execution trace
                group_trace.attach_mock(close_event_trace, trace_name)
            else:
                group_trace.attach_mock(spy, trace_name)

    # Attach dialog mocks - MainWindow
    main_window_dialogs_trace: Mock = mocker.Mock(name="main_window_dialogs")
    execution_trace_mock.attach_mock(main_window_dialogs_trace, "main_window_dialogs")

    main_window_dialogs_trace.attach_mock(
        _main_window_dialogs_mocks.confirm_open_new_batch,
        "confirm_open_new_batch",
    )
    main_window_dialogs_trace.attach_mock(
        _main_window_dialogs_mocks.confirm_quit_app,
        "confirm_quit_app",
    )

    # Attach dialog mocks - BatchWorkspaceDialogs
    execution_trace_mock.attach_mock(
        batch_workspace_dialogs_mocks.instance,
        "batch_workspace_dialogs",
    )

    return execution_trace_mock
