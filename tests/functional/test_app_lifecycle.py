"""Functional tests for App lifecycle.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from packy.core.app import App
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

# Standard library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Local application
    from packy.ui.main_window import MainWindow
    from tests.functional.conftest import LaunchedAppContext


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
    ) -> None:
        """Verify startup when no previous session exists."""
        # Arrange
        spies = launched_app.spies
        restore_last_batch_spy = spies.main_window.restore_last_batch_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy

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

        # Act/Assert - Batch Workspace
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open()
        assert actual_batch_workspace_state == expected_batch_workspace_state

        open_last_batch_spy.assert_called_once_with(batch_workspace)
        assert open_last_batch_spy.spy_return is False
        close_current_batch_spy.assert_not_called()

        # Act/Assert - Main Window
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            max_recent_batches=config.max_recent_batches,
        )
        assert expected_main_window_state == actual_main_window_state

        restore_last_batch_spy.assert_called_once_with(main_window)

        # Act/Assert - Archiver Config Panel
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_startup_when_previous_batch_is_found(
        self,
        launched_app_with_session: LaunchedAppContext,
    ) -> None:
        """Verify startup restores an available previous batch."""
        # Arrange
        previous_session = launched_app_with_session.previous_session
        assert previous_session is not None
        recent_batches = previous_session.recent_batches
        previous_batch_path = previous_session.previous_batch

        spies = launched_app_with_session.spies
        restore_last_batch_spy = spies.main_window.restore_last_batch_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        activate_batch_spy = spies.batch_workspace.activate_batch_spy
        load_batch_spy = spies.batch.load_spy

        app = launched_app_with_session.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        current_batch = batch_workspace.current_batch
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=previous_batch_path,
        )

        load_batch_spy.assert_called_once_with(previous_batch_path)
        assert load_batch_spy.spy_return == (current_batch, "")

        # Act/Assert - Batch Workspace
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        open_last_batch_spy.assert_called_once_with(batch_workspace)
        assert open_last_batch_spy.spy_return is True
        close_current_batch_spy.assert_not_called()
        activate_batch_spy.assert_called_once_with(batch_workspace, current_batch)
        assert activate_batch_spy.spy_return is True
        batch_workspace_dialogs_mocks = (
            launched_app_with_session.batch_workspace_dialogs_mocks.instance
        )
        batch_workspace_dialogs_mocks.show_open_last_success.assert_called_once_with(
            current_batch.display_name,
        )

        # Act/Assert - Main Window
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=tuple(recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        restore_last_batch_spy.assert_called_once_with(main_window)

        # Act/Assert - Archiver Config Panel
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

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_startup_when_previous_batch_is_missing(
        self,
        launched_app_with_broken_session: LaunchedAppContext,
    ) -> None:
        """Verify startup reports a missing previous batch without opening it."""
        # Arrange
        broken_previous_session = launched_app_with_broken_session.previous_session
        assert broken_previous_session is not None
        recent_batches = broken_previous_session.recent_batches
        previous_batch = broken_previous_session.previous_batch

        spies = launched_app_with_broken_session.spies
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        activate_batch_spy = spies.batch_workspace.activate_batch_spy
        load_batch_spy = spies.batch.load_spy

        app = launched_app_with_broken_session.app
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

        # Act/Assert - Batch Workspace
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        restore_last_batch_spy = spies.main_window.restore_last_batch_spy
        open_last_batch_spy.assert_called_once_with(batch_workspace)
        assert open_last_batch_spy.spy_return is False
        close_current_batch_spy.assert_not_called()
        activate_batch_spy.assert_not_called()
        batch_workspace_dialogs_mocks = (
            launched_app_with_broken_session.batch_workspace_dialogs_mocks.instance
        )
        batch_workspace_dialogs_mocks.show_open_last_error.assert_called_once()
        args = batch_workspace_dialogs_mocks.show_open_last_error.call_args.args
        assert args[0] == previous_batch.name

        # Act/Assert - Batch
        load_batch_spy.assert_called_once_with(previous_batch)
        load_result = load_batch_spy.spy_return
        assert load_result[0] is None
        assert str(previous_batch) in load_result[1]

        # Act/Assert - Main Window
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            recent_batches=tuple(recent_batches),
            max_recent_batches=config.max_recent_batches,
        )
        assert expected_main_window_state == actual_main_window_state

        restore_last_batch_spy.assert_called_once_with(main_window)

        # Act/Assert - Archiver Config Panel
        actual_archiver_config_panel_state = capture_archiver_config_panel_state(
            archiver_config_panel,
            main_window,
        )
        expected_archiver_config_panel_state = (
            expected_archiver_config_panel_state_when_no_batch_is_open()
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state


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
            App (App): Running application to shut down.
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
        app.aboutToQuit.emit()  # This call is needed to simulate an exit because exec() is mocked.

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_shutdown_when_workspace_is_empty(
        self,
        launched_app: LaunchedAppContext,
    ) -> None:
        """Verify shutdown when no batch is loaded."""
        # Arrange
        spies = launched_app.spies
        close_event_spy = spies.main_window.close_event_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        post_run_spy = spies.app.post_run_spy
        dispose_spy = spies.app.dispose_spy

        app = launched_app.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert batch_workspace.current_batch is None
        assert batch_workspace.batch_history == ()

        # Act
        self._act_shutdown_app(app, main_window)

        # Assert - App
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_shutdown(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        post_run_spy.assert_called_once_with(app)
        dispose_spy.assert_not_called()

        # Assert - Batch Workspace
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open()
        assert actual_batch_workspace_state == expected_batch_workspace_state

        open_last_batch_spy.assert_called_once_with(batch_workspace)
        assert open_last_batch_spy.spy_return is False
        close_current_batch_spy.assert_called_once_with(batch_workspace)
        assert close_current_batch_spy.spy_return is True

        # Assert - Main Window
        actual_main_window_state = capture_main_window_state(main_window)
        assert actual_main_window_state.visible is False

        close_event_spy.assert_called_once()
        launched_app.main_window_dialogs_mocks.confirm_quit_app.assert_called_once()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_shutdown_when_workspace_contains_batch(
        self,
        launched_app_with_session: LaunchedAppContext,
    ) -> None:
        """Verify shutdown closes the active batch and finishes the application."""
        # Arrange
        previous_session = launched_app_with_session.previous_session
        assert previous_session is not None
        recent_batches = previous_session.recent_batches

        spies = launched_app_with_session.spies
        close_event_spy = spies.main_window.close_event_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        post_run_spy = spies.app.post_run_spy
        dispose_spy = spies.app.dispose_spy

        app = launched_app_with_session.app
        main_window = app.main_window
        config = app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert batch_workspace.current_batch is not None
        assert batch_workspace.batch_history == tuple(recent_batches)

        # Act
        self._act_shutdown_app(app, main_window)

        # Assert - App
        actual_application_state = capture_app_state(app)
        expected_application_state = expected_app_state_when_shutdown(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        post_run_spy.assert_called_once_with(app)
        dispose_spy.assert_not_called()

        # Assert - Batch Workspace
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        assert open_last_batch_spy.spy_return is True
        assert close_current_batch_spy.spy_return is True

        # Assert - Main Window
        actual_main_window_state = capture_main_window_state(main_window)
        assert actual_main_window_state.visible is False

        close_event_spy.assert_called_once()
        launched_app_with_session.main_window_dialogs_mocks.confirm_quit_app.assert_called_once()
