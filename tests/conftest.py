"""Fixtures shared by the test suite.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from packy.core.app import App
from packy.core.app_config import AppConfig
from packy.core.app_lifecycle import AppLifecycle, AppState

# Third-party
import pytest
from PySide6.QtCore import QSettings, QtMsgType
from PySide6.QtWidgets import QApplication

# Standard library
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Third-party
    from pytest_mock import MockerFixture

    # Standard library
    from collections.abc import Generator
    from pathlib import Path
    from unittest.mock import MagicMock


###############################################################################
### Test Doubles
###############################################################################
# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class QtFileDialogMocks:
    """Expose blocking native file dialogs patched for tests."""

    get_save_file_name: MagicMock
    get_open_file_name: MagicMock


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class QtMessageBoxMocks:
    """Expose blocking message-box operations patched for tests."""

    critical: MagicMock
    information: MagicMock
    question: MagicMock
    warning: MagicMock
    exec: MagicMock


###############################################################################
### Fixtures
###############################################################################
# -----------------------------------------------------------------------------
@pytest.fixture(scope="session")
def qapp_args() -> list[str]:
    """Provide arguments for the unique QApplication instance."""
    return []


# -----------------------------------------------------------------------------
@pytest.fixture(scope="session")
def qapp_cls() -> type[App]:
    """Use PackY's custom QApplication class in pytest-qt."""
    return App


# -----------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def isolate_qsettings(tmp_path: Path) -> None:
    """Use distinct QSettings storage for each test."""
    user_directory: Path = tmp_path / "settings_user"
    system_directory: Path = tmp_path / "settings_system"

    user_directory.mkdir()
    system_directory.mkdir()

    QApplication.setOrganizationName("PackY")
    QApplication.setApplicationName("PackY")

    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    QSettings.setPath(
        QSettings.Format.IniFormat,
        QSettings.Scope.UserScope,
        str(user_directory),
    )
    QSettings.setPath(
        QSettings.Format.IniFormat,
        QSettings.Scope.SystemScope,
        str(system_directory),
    )


# -----------------------------------------------------------------------------
@pytest.fixture
def app(qapp: QApplication) -> Generator[App]:
    """Provide a clean PackY application and restore clean lifecycle state afterward."""
    # Setup
    assert isinstance(qapp, App)
    assert qapp.state is AppState.CREATED

    try:
        yield qapp
    finally:
        # Teardown
        if qapp.state is AppState.RUNNING:
            qapp.post_run()
            assert qapp.state is AppState.FINISHED
        qapp.dispose()
        assert qapp.state is AppState.DISPOSED
        qapp._lifecycle = AppLifecycle()  # pyright: ignore[reportAttributeAccessIssue, reportPrivateUsage] Forces the app to be in the first state to be in a fresh state for the next tests.


# -----------------------------------------------------------------------------
@pytest.fixture
def app_config(mocker: MockerFixture, tmp_path: Path) -> AppConfig:
    """Provide the default application configuration test double."""
    log_path = tmp_path / "app.log"
    mocker.patch.object(
        AppConfig,
        "_determine_log_path",
        autospec=True,
        return_value=log_path,
    )
    return AppConfig(
        default_language_code="en-US",
        max_recent_batches=3,
        version="1.2.3",
        min_log_level=None,
    )
