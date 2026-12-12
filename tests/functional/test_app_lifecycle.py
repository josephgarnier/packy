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

if TYPE_CHECKING:
    # Local application
    from packy.core.app import App
    from packy.ui.main_window import MainWindow
    from tests.conftest import QtMessageBoxMocks
    from tests.functional.conftest import SessionContext, Spies


###############################################################################
### Fixtures
###############################################################################
# -----------------------------------------------------------------------------
@pytest.fixture
def broken_previous_session(previous_session: SessionContext) -> SessionContext:
    """Remove the saved batch associated with a previous session.

    Args:
        previous_session (SessionContext): Existing simulated session to break.

    Returns:
        SessionContext: Session whose previous batch path no longer exists.
    """
    previous_batch = previous_session.previous_batch
    previous_batch.unlink()
    assert previous_batch.exists() is False

    return previous_session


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
        qt_message_box_mocks: QtMessageBoxMocks,
        spies: Spies,
        launched_app: App,
    ) -> None:
        """Verify startup when no previous session exists."""
        # Arrange
        message_box_quit_prompt_mock = qt_message_box_mocks.question
        message_box_quit_prompt_mock.return_value = QMessageBox.StandardButton.Yes

        restore_last_batch_spy = spies.main_window.restore_last_batch_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy

        main_window = launched_app.main_window
        config = launched_app._config  # pyright: ignore[reportPrivateUsage]
        settings = launched_app.settings
        assert main_window is not None
        assert config is not None
        assert settings is not None

        batch_workspace = main_window.batch_workspace
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App
        actual_application_state = capture_app_state(launched_app)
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
        qt_message_box_mocks: QtMessageBoxMocks,
        previous_session: SessionContext,
        spies: Spies,
        launched_app: App,
    ) -> None:
        """Verify startup restores an available previous batch."""
        message_box_quit_prompt_mock = qt_message_box_mocks.question
        message_box_quit_prompt_mock.return_value = QMessageBox.StandardButton.Yes
        message_box_open_last_success_mock = qt_message_box_mocks.information

        recent_batches = previous_session.recent_batches
        previous_batch_path = previous_session.previous_batch

        restore_last_batch_spy = spies.main_window.restore_last_batch_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        activate_batch_spy = spies.batch_workspace.activate_batch_spy
        load_batch_spy = spies.batch.load_spy

        main_window = launched_app.main_window
        config = launched_app._config  # pyright: ignore[reportPrivateUsage]
        settings = launched_app.settings
        assert main_window is not None
        assert config is not None
        assert settings is not None

        batch_workspace = main_window.batch_workspace
        current_batch = batch_workspace.current_batch
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App
        actual_application_state = capture_app_state(launched_app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch
        assert current_batch is not None
        assert current_batch.file_path == previous_batch_path

        load_batch_spy.assert_called_once_with(previous_batch_path)
        assert load_batch_spy.spy_return == (current_batch, "")

        # Act/Assert - Batch Workspace
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(file_path=previous_batch_path),
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        open_last_batch_spy.assert_called_once_with(batch_workspace)
        assert open_last_batch_spy.spy_return is True
        close_current_batch_spy.assert_not_called()
        activate_batch_spy.assert_called_once_with(batch_workspace, current_batch)
        assert activate_batch_spy.spy_return is True

        message_box_open_last_success_mock.assert_called_once()
        args = message_box_open_last_success_mock.call_args.args
        assert args[0] == main_window
        assert current_batch.display_name in args[2]

        # Act/Assert - Main Window
        assert expected_batch_workspace_state.current_batch is not None
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=tuple(recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_batch_workspace_state.current_batch,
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
                current_batch=expected_batch_workspace_state.current_batch,
            )
        )
        assert actual_archiver_config_panel_state == expected_archiver_config_panel_state

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_startup_when_previous_batch_is_missing(
        self,
        qt_message_box_mocks: QtMessageBoxMocks,
        broken_previous_session: SessionContext,
        spies: Spies,
        launched_app: App,
    ) -> None:
        """Verify startup reports a missing previous batch without opening it."""
        message_box_quit_prompt_mock = qt_message_box_mocks.question
        message_box_quit_prompt_mock.return_value = QMessageBox.StandardButton.Yes
        message_box_open_failed_mock = qt_message_box_mocks.warning

        recent_batches = broken_previous_session.recent_batches
        previous_batch = broken_previous_session.previous_batch

        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        activate_batch_spy = spies.batch_workspace.activate_batch_spy
        load_batch_spy = spies.batch.load_spy

        main_window = launched_app.main_window
        config = launched_app._config  # pyright: ignore[reportPrivateUsage]
        settings = launched_app.settings
        assert main_window is not None
        assert config is not None
        assert settings is not None

        batch_workspace = main_window.batch_workspace
        archiver_config_panel = main_window.archiver_config_panel

        # Act/Assert - App
        actual_application_state = capture_app_state(launched_app)
        expected_application_state = expected_app_state_when_started(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        # Act/Assert - Batch
        load_batch_spy.assert_called_once_with(previous_batch)
        load_result = load_batch_spy.spy_return
        assert load_result[0] is None
        assert str(previous_batch) in load_result[1]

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

        message_box_open_failed_mock.assert_called_once()
        args = message_box_open_failed_mock.call_args.args
        assert args[0] == main_window
        assert previous_batch.name in args[2]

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
        launched_app: App,
        main_window: MainWindow,
    ) -> None:
        """Trigger the Exit action and emit the application quit signal.

        Args:
            launched_app (App): Running application to shut down.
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
        launched_app.aboutToQuit.emit()  # This call is needed to simulate an exit because exec() is mocked.  # noqa: E501

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_shutdown_without_batch_loaded(
        self,
        qt_message_box_mocks: QtMessageBoxMocks,
        spies: Spies,
        launched_app: App,
    ) -> None:
        """Verify shutdown when no batch is loaded."""
        # Arrange
        message_box_quit_prompt_mock = qt_message_box_mocks.question
        message_box_quit_prompt_mock.return_value = QMessageBox.StandardButton.Yes

        close_event_spy = spies.main_window.close_event_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        post_run_spy = spies.app.post_run_spy
        dispose_spy = spies.app.dispose_spy

        main_window = launched_app.main_window
        config = launched_app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert batch_workspace.current_batch is None
        assert batch_workspace.batch_history == ()

        # Act
        self._act_shutdown_app(launched_app, main_window)

        # Assert - App
        actual_application_state = capture_app_state(launched_app)
        expected_application_state = expected_app_state_when_shutdown(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        post_run_spy.assert_called_once_with(launched_app)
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
        message_box_quit_prompt_mock.assert_called_once()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_shutdown_with_batch_loaded(
        self,
        qt_message_box_mocks: QtMessageBoxMocks,
        previous_session: SessionContext,
        spies: Spies,
        launched_app: App,
    ) -> None:
        """Verify shutdown closes the active batch and finishes the application."""
        # Arrange
        message_box_quit_prompt_mock = qt_message_box_mocks.question
        message_box_quit_prompt_mock.return_value = QMessageBox.StandardButton.Yes

        recent_batches = previous_session.recent_batches

        close_event_spy = spies.main_window.close_event_spy
        open_last_batch_spy = spies.batch_workspace.open_last_batch_spy
        close_current_batch_spy = spies.batch_workspace.close_current_batch_spy
        post_run_spy = spies.app.post_run_spy
        dispose_spy = spies.app.dispose_spy

        main_window = launched_app.main_window
        config = launched_app._config  # pyright: ignore[reportPrivateUsage]
        assert main_window is not None
        assert config is not None

        batch_workspace = main_window.batch_workspace
        assert batch_workspace.current_batch is not None
        assert batch_workspace.batch_history == tuple(recent_batches)

        # Act
        self._act_shutdown_app(launched_app, main_window)

        # Assert - App
        actual_application_state = capture_app_state(launched_app)
        expected_application_state = expected_app_state_when_shutdown(
            app_version=config.version,
            default_language_code=config.default_language_code,
        )
        assert actual_application_state == expected_application_state

        post_run_spy.assert_called_once_with(launched_app)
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
        message_box_quit_prompt_mock.assert_called_once()
