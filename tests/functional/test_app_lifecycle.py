"""Functional tests for App lifecycle.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from tests.functional.state_builders import (
    capture_app_state,
    capture_archiver_config_panel_state,
    capture_batch_workspace_state,
    capture_main_window_state,
    expected_app_state_when_shutdown,
    expected_app_state_when_started,
    expected_archiver_config_panel_state_when_batch_is_open,
    expected_archiver_config_panel_state_when_no_batch_is_open,
    expected_batch_state,
    expected_batch_workspace_state_when_batch_is_open,
    expected_batch_workspace_state_when_no_batch_is_open,
    expected_main_window_state_when_batch_is_open,
    expected_main_window_state_when_no_batch_is_open,
)

# Third-party
import pytest
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMessageBox

# Standard library
from typing import TYPE_CHECKING
from unittest.mock import ANY

if TYPE_CHECKING:
    # Local application
    from packy.core.app import App
    from packy.ui.main_window import MainWindow
    from tests.functional.conftest import LaunchedAppContext

    # Third-party
    from pytest_mock import MockerFixture


###############################################################################
### Tests
###############################################################################
###############################################################################
class TestAppStartup:
    """Test application startup scenarios.

    See :doc:`docs/functional_test_case_scenarios` for a description of the
    scenarios.
    """

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_startup_when_no_previous_session_exists(
        self,
        launched_app: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify startup when no previous session exists."""
        # Arrange
        app = launched_app.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open()
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Act/Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            max_recent_batches=config.max_recent_batches,
        )
        assert expected_main_window_state == actual_main_window_state

        # Act/Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Act/Assert - Execution trace
        execution_tracer = launched_app.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.app.initialize(app, config),
            mocker.call.app.run(app),
            mocker.call.main_window.restore_last_batch(main_window),
            mocker.call.batch_workspace.open_last_batch(batch_workspace),
        ]
        assert execution_tracer.batch_workspace.open_last_batch.spy_return is False

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_startup_when_previous_batch_is_found(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify startup restores an available previous batch."""
        # Arrange
        previous_session = launched_app_with_session.previous_session
        assert previous_session is not None
        recent_batches = previous_session.recent_batches
        previous_batch_path = previous_session.previous_batch

        app = launched_app_with_session.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        current_batch = batch_workspace.current_batch
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App state
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch state
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=previous_batch_path,
        )

        # Act/Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Act/Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=tuple(recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        # Act/Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_batch_is_open(
                current_batch=expected_current_batch_state,
            )
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Act/Assert - Execution trace
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.app.initialize(app, config),
            mocker.call.app.run(app),
            mocker.call.main_window.restore_last_batch(main_window),
            mocker.call.batch_workspace.open_last_batch(batch_workspace),
            mocker.call.batch.load(previous_batch_path),
            mocker.call.batch.construct(current_batch, previous_batch_path),
            mocker.call.batch_workspace.activate_batch(batch_workspace, current_batch),
            mocker.call.batch_workspace_dialogs.show_last_batch_opened(
                previous_batch_path.name,
            ),
        ]
        assert execution_tracer.batch_workspace.open_last_batch.spy_return is True
        assert execution_tracer.batch.load.spy_return == (current_batch, "")
        assert execution_tracer.batch_workspace.activate_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_startup_when_previous_batch_is_missing(
        self,
        launched_app_with_broken_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify startup reports a missing previous batch without opening it."""
        # Arrange
        broken_previous_session = launched_app_with_broken_session.previous_session
        assert broken_previous_session is not None
        recent_batches = broken_previous_session.recent_batches
        previous_batch_path = broken_previous_session.previous_batch

        app = launched_app_with_broken_session.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App state
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Act/Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            recent_batches=tuple(recent_batches),
            max_recent_batches=config.max_recent_batches,
        )
        assert expected_main_window_state == actual_main_window_state

        # Act/Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Act/Assert - Execution trace
        execution_tracer = launched_app_with_broken_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.app.initialize(app, config),
            mocker.call.app.run(app),
            mocker.call.main_window.restore_last_batch(main_window),
            mocker.call.batch_workspace.open_last_batch(batch_workspace),
            mocker.call.batch.load(previous_batch_path),
            mocker.call.batch_workspace_dialogs.show_last_batch_open_error(
                previous_batch_path.name,
                ANY,
            ),
        ]
        assert execution_tracer.batch_workspace.open_last_batch.spy_return is False
        batch_load_result = execution_tracer.batch.load.spy_return
        assert batch_load_result[0] is None
        assert str(previous_batch_path) in batch_load_result[1]


###############################################################################
class TestAppShutdown:
    """Test application shutdown scenarios.

    See :doc:`docs/functional_test_case_scenarios` for a description of the
    scenarios.
    """

    # -------------------------------------------------------------------------
    def _act_shutdown_app(
        self,
        app: App,
        main_window: MainWindow,
    ) -> None:
        """Trigger the Exit action and emit the application quit signal.

        Args:
            app (App): Running application to shut down.
            main_window (MainWindow): Main window containing the Exit action.
        """
        # Arrange
        action_exit = main_window.findChild(
            QAction,
            "action_exit",
        )
        assert action_exit is not None

        # Act
        action_exit.trigger()

        # Simulate application termination only if the close event was accepted.
        if not main_window.isVisible():
            app.aboutToQuit.emit()  # This is needed to simulate an exit because exec() is mocked.

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_shutdown_when_workspace_is_empty_and_quit_is_accepted(
        self,
        launched_app: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify shutdown when no batch is loaded."""
        # Arrange
        app = launched_app.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert (
            capture_batch_workspace_state(batch_workspace)
            == expected_batch_workspace_state_when_no_batch_is_open()
        )
        archiver_config_panel = main_window.archiver_config_panel

        launched_app.main_window_dialogs_mocks.confirm_quit_app.return_value = (
            QMessageBox.StandardButton.Yes
        )

        launched_app.execution_tracer.mock_calls.clear()

        # Act
        self._act_shutdown_app(app, main_window)

        # Assert - App state
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_shutdown(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open()
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        assert actual_main_window_state.visible is False

        # Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Assert - Execution trace
        execution_tracer = launched_app.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_event(main_window, ANY),
            mocker.call.main_window_dialogs.confirm_quit_app(main_window),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
            mocker.call.app.post_run(app),
        ]
        assert (
            execution_tracer.main_window_dialogs.confirm_quit_app.return_value
            == QMessageBox.StandardButton.Yes
        )
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_shutdown_when_workspace_is_empty_and_quit_is_declined(
        self,
        launched_app: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify shutdown when no batch is loaded."""
        # Arrange
        app = launched_app.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert (
            capture_batch_workspace_state(batch_workspace)
            == expected_batch_workspace_state_when_no_batch_is_open()
        )
        archiver_config_panel = main_window.archiver_config_panel

        launched_app.main_window_dialogs_mocks.confirm_quit_app.return_value = (
            QMessageBox.StandardButton.No
        )

        launched_app.execution_tracer.mock_calls.clear()

        # Act
        self._act_shutdown_app(app, main_window)

        # Assert - App state
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open()
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            max_recent_batches=config.max_recent_batches,
        )
        assert expected_main_window_state == actual_main_window_state

        # Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Assert - Execution trace
        execution_tracer = launched_app.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_event(main_window, ANY),
            mocker.call.main_window_dialogs.confirm_quit_app(main_window),
        ]
        assert (
            execution_tracer.main_window_dialogs.confirm_quit_app.return_value
            == QMessageBox.StandardButton.No
        )

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_shutdown_when_workspace_contains_batch_and_quit_is_accepted(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify shutdown closes the active batch and finishes the application."""
        # Arrange
        previous_session = launched_app_with_session.previous_session
        assert previous_session is not None
        recent_batches = previous_session.recent_batches
        previous_batch_path = previous_session.previous_batch

        app = launched_app_with_session.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert capture_batch_workspace_state(
            batch_workspace,
        ) == expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(
                file_path=previous_batch_path,
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        launched_app_with_session.main_window_dialogs_mocks.confirm_quit_app.return_value = (
            QMessageBox.StandardButton.Yes
        )

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_shutdown_app(app, main_window)

        # Assert - App state
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_shutdown(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        assert actual_main_window_state.visible is False

        # Act/Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Act/Assert - Execution trace
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_event(main_window, ANY),
            mocker.call.main_window_dialogs.confirm_quit_app(main_window),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
            mocker.call.app.post_run(app),
        ]
        assert (
            execution_tracer.main_window_dialogs.confirm_quit_app.return_value
            == QMessageBox.StandardButton.Yes
        )
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_shutdown_when_workspace_contains_batch_and_quit_is_declined(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """Verify shutdown closes the active batch and finishes the application."""
        # Arrange
        previous_session = launched_app_with_session.previous_session
        assert previous_session is not None
        recent_batches = previous_session.recent_batches
        previous_batch_path = previous_session.previous_batch

        app = launched_app_with_session.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert capture_batch_workspace_state(
            batch_workspace,
        ) == expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(
                file_path=previous_batch_path,
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        launched_app_with_session.main_window_dialogs_mocks.confirm_quit_app.return_value = (
            QMessageBox.StandardButton.No
        )

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_shutdown_app(app, main_window)

        # Assert - App state
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch state
        current_batch = batch_workspace.current_batch
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=previous_batch_path,
        )

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=tuple(recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        # Act/Assert - Archiver Config Panel state
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_batch_is_open(
                current_batch=expected_current_batch_state,
            )
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

        # Act/Assert - Execution trace
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_event(main_window, ANY),
            mocker.call.main_window_dialogs.confirm_quit_app(main_window),
        ]
        assert (
            execution_tracer.main_window_dialogs.confirm_quit_app.return_value
            == QMessageBox.StandardButton.No
        )
