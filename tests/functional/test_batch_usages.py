"""Functional tests for Batch usages.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from PySide6.QtWidgets import QMessageBox

from packy.core.archiver import Archiver
from packy.core.archiver_settings import ArchiverSettings
from packy.core.batch_workspace_dialogs import SaveDecision
from tests.functional.state_builders import (
    capture_archiver_config_panel_state,
    capture_batch_workspace_state,
    capture_main_window_state,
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
from unittest.mock import ANY

if TYPE_CHECKING:
    # Local application
    from packy.core.app import MainWindow
    from packy.core.batch import Batch
    from tests.functional.conftest import LaunchedAppContext

    # Third-party
    from pytest_mock import MockerFixture

    # Standard library
    from pathlib import Path


###############################################################################
### Helpers
###############################################################################
# -------------------------------------------------------------------------
def modify_batch_from_ui(main_window: MainWindow, batch_to_modify: Batch) -> None:
    """Modify a batch from the UI in changing its compression level to maximum and checking its modified status."""  # noqa: E501
    assert batch_to_modify.archiver_compression_level != Archiver.CompressionLevel.MAXIMUM
    assert batch_to_modify.is_modified is False
    main_window._ui.compression_level.setCurrentIndex(Archiver.CompressionLevel.MAXIMUM.value)  # pyright: ignore[reportPrivateUsage]
    assert batch_to_modify.archiver_compression_level == Archiver.CompressionLevel.MAXIMUM
    assert batch_to_modify.is_modified is True


###############################################################################
### Tests
###############################################################################
###############################################################################
class TestNewBatch:
    """Test the scenario of the creation of a new batch.

    See :doc:`docs/functional_test_case_scenarios` for a description of the
    scenarios.
    """

    # -------------------------------------------------------------------------
    def _act_new_batch(
        self,
        main_window: MainWindow,
    ) -> None:
        """Trigger the New batch action.

        Args:
            main_window (MainWindow): Main window containing the New batch action
        """
        # Arrange
        action_new_batch = main_window.findChild(
            QAction,
            "action_new_batch",
        )
        assert action_new_batch is not None

        # Act
        action_new_batch.trigger()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_new_batch_when_workspace_is_empty(
        self,
        launched_app: LaunchedAppContext,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """Test creating a new batch when the workspace is empty."""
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

        batch_workspace_dialogs_mocks = launched_app.batch_workspace_dialogs_mocks.instance
        selected_file_path = (tmp_path / "new_batch.json").resolve()
        batch_workspace_dialogs_mocks.choose_new_batch_path.return_value = selected_file_path
        launched_app.main_window_dialogs_mocks.confirm_open_new_batch.return_value = (
            QMessageBox.StandardButton.Yes
        )

        launched_app.execution_tracer.mock_calls.clear()

        # Act
        self._act_new_batch(main_window)

        # Assert - Batch state
        current_batch = batch_workspace.current_batch
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=selected_file_path,
            display_name="new_batch.json",
            is_modified=False,
        )

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=(selected_file_path,),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=(selected_file_path,),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        # Assert - Archiver Config Panel state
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

        # Assert - Execution trace
        execution_tracer = launched_app.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.new_batch(main_window),
            mocker.call.batch_workspace.create_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.choose_new_batch_path(
                ANY,
            ),
            mocker.call.batch.construct(current_batch, selected_file_path),
            mocker.call.batch.save(current_batch),
            mocker.call.main_window_dialogs.confirm_open_new_batch(main_window),
            mocker.call.batch_workspace.activate_batch(batch_workspace, current_batch),
        ]
        assert (
            execution_tracer.batch_workspace_dialogs.choose_new_batch_path.return_value
            == selected_file_path
        )
        assert execution_tracer.batch.save.spy_return == (True, "")
        assert (
            execution_tracer.main_window_dialogs.confirm_open_new_batch.return_value
            == QMessageBox.StandardButton.Yes
        )
        assert execution_tracer.batch_workspace.activate_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_new_batch_when_workspace_contains_previous_saved_batch(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """Test creating a new batch when the workspace contains a saved batch coming from the previous session."""  # noqa: E501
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
                is_modified=False,
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        batch_workspace_dialogs_mock = (
            launched_app_with_session.batch_workspace_dialogs_mocks.instance
        )
        selected_file_path = (tmp_path / "new_batch.json").resolve()
        batch_workspace_dialogs_mock.choose_new_batch_path.return_value = selected_file_path
        launched_app_with_session.main_window_dialogs_mocks.confirm_open_new_batch.return_value = (
            QMessageBox.StandardButton.Yes
        )

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_new_batch(main_window)

        # Assert - Batch state
        current_batch = batch_workspace.current_batch
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=selected_file_path,
            display_name="new_batch.json",
            is_modified=False,
        )

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=(selected_file_path, *recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=(selected_file_path, *recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        # Assert - Archiver Config Panel state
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

        # Assert - Execution trace
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.new_batch(main_window),
            mocker.call.batch_workspace.create_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.choose_new_batch_path(
                ANY,
            ),
            mocker.call.batch.construct(current_batch, selected_file_path),
            mocker.call.batch.save(current_batch),
            mocker.call.main_window_dialogs.confirm_open_new_batch(main_window),
            mocker.call.batch_workspace.activate_batch(batch_workspace, current_batch),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
        ]
        assert (
            execution_tracer.batch_workspace_dialogs.choose_new_batch_path.return_value
            == selected_file_path
        )
        assert execution_tracer.batch.save.spy_return == (True, "")
        assert (
            execution_tracer.main_window_dialogs.confirm_open_new_batch.return_value
            == QMessageBox.StandardButton.Yes
        )
        assert execution_tracer.batch_workspace.activate_batch.spy_return is True
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_new_batch_when_save_previous_changes_is_accepted(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """_summary_"""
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
        previous_batch = batch_workspace.current_batch
        assert previous_batch is not None
        modify_batch_from_ui(main_window, previous_batch)
        assert capture_batch_workspace_state(
            batch_workspace,
        ) == expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(
                file_path=previous_batch_path,
                is_modified=True,
                archiver_settings=ArchiverSettings(
                    compression_level=Archiver.CompressionLevel.MAXIMUM,
                ),
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        batch_workspace_dialogs_mock = (
            launched_app_with_session.batch_workspace_dialogs_mocks.instance
        )
        selected_file_path = (tmp_path / "new_batch.json").resolve()
        batch_workspace_dialogs_mock.choose_new_batch_path.return_value = selected_file_path
        batch_workspace_dialogs_mock.ask_save_changes.return_value = SaveDecision.SAVE
        launched_app_with_session.main_window_dialogs_mocks.confirm_open_new_batch.return_value = (
            QMessageBox.StandardButton.Yes
        )

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_new_batch(main_window)

        # Assert - Batch state
        current_batch = batch_workspace.current_batch
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=selected_file_path,
            display_name="new_batch.json",
            is_modified=False,
        )

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=(selected_file_path, *recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=(selected_file_path, *recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        # Assert - Archiver Config Panel state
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

        # Assert - Execution trace
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.new_batch(main_window),
            mocker.call.batch_workspace.create_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.choose_new_batch_path(
                ANY,
            ),
            mocker.call.batch.construct(current_batch, selected_file_path),
            mocker.call.batch.save(current_batch),
            mocker.call.main_window_dialogs.confirm_open_new_batch(main_window),
            mocker.call.batch_workspace.activate_batch(batch_workspace, current_batch),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.ask_save_changes(),
            mocker.call.batch_workspace.save_current_batch(batch_workspace),
            mocker.call.batch.save(previous_batch),
        ]
        assert (
            execution_tracer.batch_workspace_dialogs.choose_new_batch_path.return_value
            == selected_file_path
        )
        assert execution_tracer.batch.save.spy_return_list == [
            (True, ""),
            (True, ""),
        ]
        assert (
            execution_tracer.main_window_dialogs.confirm_open_new_batch.return_value
            == QMessageBox.StandardButton.Yes
        )
        assert execution_tracer.batch_workspace.activate_batch.spy_return is True
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True
        assert (
            execution_tracer.batch_workspace_dialogs.ask_save_changes.return_value
            == SaveDecision.SAVE
        )
        assert execution_tracer.batch_workspace.save_current_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_new_batch_when_save_previous_changes_is_declined(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        """_summary_"""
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
        previous_batch = batch_workspace.current_batch
        assert previous_batch is not None
        modify_batch_from_ui(main_window, previous_batch)
        assert capture_batch_workspace_state(
            batch_workspace,
        ) == expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(
                file_path=previous_batch_path,
                is_modified=True,
                archiver_settings=ArchiverSettings(
                    compression_level=Archiver.CompressionLevel.MAXIMUM,
                ),
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        batch_workspace_dialogs_mock = (
            launched_app_with_session.batch_workspace_dialogs_mocks.instance
        )
        selected_file_path = (tmp_path / "new_batch.json").resolve()
        batch_workspace_dialogs_mock.choose_new_batch_path.return_value = selected_file_path
        batch_workspace_dialogs_mock.ask_save_changes.return_value = SaveDecision.DISCARD
        launched_app_with_session.main_window_dialogs_mocks.confirm_open_new_batch.return_value = (
            QMessageBox.StandardButton.Yes
        )

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_new_batch(main_window)

        # Assert - Batch state
        current_batch = batch_workspace.current_batch
        assert current_batch is not None
        expected_current_batch_state = expected_batch_state(
            file_path=selected_file_path,
            display_name="new_batch.json",
            is_modified=False,
        )

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_current_batch_state,
            batch_history=(selected_file_path, *recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_batch_is_open(
            recent_batches=(selected_file_path, *recent_batches),
            max_recent_batches=config.max_recent_batches,
            current_batch=expected_current_batch_state,
        )
        assert expected_main_window_state == actual_main_window_state

        # Assert - Archiver Config Panel state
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

        # Assert - Execution trace
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.new_batch(main_window),
            mocker.call.batch_workspace.create_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.choose_new_batch_path(
                ANY,
            ),
            mocker.call.batch.construct(current_batch, selected_file_path),
            mocker.call.batch.save(current_batch),
            mocker.call.main_window_dialogs.confirm_open_new_batch(main_window),
            mocker.call.batch_workspace.activate_batch(batch_workspace, current_batch),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.ask_save_changes(),
        ]
        assert (
            execution_tracer.batch_workspace_dialogs.choose_new_batch_path.return_value
            == selected_file_path
        )
        assert execution_tracer.batch.save.spy_return == (True, "")
        assert (
            execution_tracer.main_window_dialogs.confirm_open_new_batch.return_value
            == QMessageBox.StandardButton.Yes
        )
        assert execution_tracer.batch_workspace.activate_batch.spy_return is True
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True
        assert (
            execution_tracer.batch_workspace_dialogs.ask_save_changes.return_value
            == SaveDecision.DISCARD
        )




###############################################################################
class TestCloseBatch:
    """_summary_

    See :doc:`docs/functional_test_case_scenarios` for a description of the
    scenarios.
    """

    # -------------------------------------------------------------------------
    def _act_close_batch(
        self,
        main_window: MainWindow,
    ) -> None:
        """Trigger the Close batch action.

        Args:
            main_window (MainWindow): Main window containing the Close batch action
        """
        # Arrange
        action_close_batch = main_window.findChild(
            QAction,
            "action_close_batch",
        )
        assert action_close_batch is not None

        # Act
        action_close_batch.trigger()

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_close_batch_when_workspace_contains_previous_saved_batch(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """_summary_"""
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
                is_modified=False,
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_close_batch(main_window)

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            recent_batches=tuple(recent_batches),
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
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_batch(main_window),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
        ]
        assert execution_tracer.main_window.close_batch.spy_return is True
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_happy_path
    def test_close_batch_when_save_previous_changes_is_accepted(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """_summary_"""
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
        previous_batch = batch_workspace.current_batch
        assert previous_batch is not None
        modify_batch_from_ui(main_window, previous_batch)
        assert capture_batch_workspace_state(
            batch_workspace,
        ) == expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(
                file_path=previous_batch_path,
                is_modified=True,
                archiver_settings=ArchiverSettings(
                    compression_level=Archiver.CompressionLevel.MAXIMUM,
                ),
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        batch_workspace_dialogs_mock = (
            launched_app_with_session.batch_workspace_dialogs_mocks.instance
        )
        batch_workspace_dialogs_mock.ask_save_changes.return_value = SaveDecision.SAVE

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_close_batch(main_window)

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            recent_batches=tuple(recent_batches),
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
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_batch(main_window),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.ask_save_changes(),
            mocker.call.batch_workspace.save_current_batch(batch_workspace),
            mocker.call.batch.save(previous_batch),
        ]
        assert execution_tracer.main_window.close_batch.spy_return is True
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True
        assert (
            execution_tracer.batch_workspace_dialogs.ask_save_changes.return_value
            == SaveDecision.SAVE
        )
        assert execution_tracer.batch_workspace.save_current_batch.spy_return is True
        assert execution_tracer.batch.save.spy_return == (True, "")

    # -------------------------------------------------------------------------
    @pytest.mark.scenario_alternate_path
    def test_close_batch_when_save_previous_changes_is_declined(
        self,
        launched_app_with_session: LaunchedAppContext,
        mocker: MockerFixture,
    ) -> None:
        """_summary_"""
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
        previous_batch = batch_workspace.current_batch
        assert previous_batch is not None
        modify_batch_from_ui(main_window, previous_batch)
        assert capture_batch_workspace_state(
            batch_workspace,
        ) == expected_batch_workspace_state_when_batch_is_open(
            current_batch=expected_batch_state(
                file_path=previous_batch_path,
                is_modified=True,
                archiver_settings=ArchiverSettings(
                    compression_level=Archiver.CompressionLevel.MAXIMUM,
                ),
            ),
            batch_history=tuple(recent_batches),
        )
        archiver_config_panel = main_window.archiver_config_panel

        batch_workspace_dialogs_mock = (
            launched_app_with_session.batch_workspace_dialogs_mocks.instance
        )
        batch_workspace_dialogs_mock.ask_save_changes.return_value = SaveDecision.DISCARD

        launched_app_with_session.execution_tracer.mock_calls.clear()

        # Act
        self._act_close_batch(main_window)

        # Assert - Batch Workspace state
        actual_batch_workspace_state = capture_batch_workspace_state(batch_workspace)
        expected_batch_workspace_state = expected_batch_workspace_state_when_no_batch_is_open(
            batch_history=tuple(recent_batches),
        )
        assert actual_batch_workspace_state == expected_batch_workspace_state

        # Assert - Main Window state
        actual_main_window_state = capture_main_window_state(main_window)
        expected_main_window_state = expected_main_window_state_when_no_batch_is_open(
            recent_batches=tuple(recent_batches),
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
        execution_tracer = launched_app_with_session.execution_tracer
        assert execution_tracer.mock_calls == [
            mocker.call.main_window.close_batch(main_window),
            mocker.call.batch_workspace.close_current_batch(batch_workspace),
            mocker.call.batch_workspace_dialogs.ask_save_changes(),
        ]
        assert execution_tracer.main_window.close_batch.spy_return is True
        assert execution_tracer.batch_workspace.close_current_batch.spy_return is True
        assert (
            execution_tracer.batch_workspace_dialogs.ask_save_changes.return_value
            == SaveDecision.DISCARD
        )
