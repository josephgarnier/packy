"""Define state schemas for Qt UI elements used by functional tests.

Fields declared with capture helpers default to
:data:`unittest.mock.ANY` when expected states omit their values.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from tests.functional.qobject_state_inspector import (
    qt_collection,
    qt_getter,
    qt_property,
)

# Third-party
from PySide6.QtGui import QAction

# Standard library
from dataclasses import dataclass


###############################################################################
@dataclass(frozen=True, slots=True)
class QActionState:
    """Represent action text, availability, visibility, and separator state."""

    text: str = qt_property("text")
    enabled: bool = qt_property("enabled")
    visible: bool = qt_property("visible")
    is_separator: bool = qt_getter("isSeparator")


###############################################################################
@dataclass(frozen=True, slots=True)
class QMenuState:
    """Represent menu availability and the states of its actions."""

    enabled: bool = qt_property("enabled")
    actions: tuple[QActionState, ...] = qt_collection(
        QAction,
        "actions",
    )


###############################################################################
@dataclass(frozen=True, slots=True)
class QPushButtonState:
    """Represent whether a push button is enabled."""

    enabled: bool = qt_property("enabled")


###############################################################################
@dataclass(frozen=True, slots=True)
class QComboBoxState:
    """Represent the selected index of a combo box."""

    current_index: int = qt_property("currentIndex")


###############################################################################
@dataclass(frozen=True, slots=True)
class QGroupBoxState:
    """Represent whether a group box is enabled."""

    enabled: bool = qt_property("enabled")


###############################################################################
@dataclass(frozen=True, slots=True)
class QTableViewState:
    """Represent whether a table view is enabled."""

    enabled: bool = qt_property("enabled")


###############################################################################
@dataclass(frozen=True, slots=True)
class RadioGroupWidgetState:
    """Represent the selected button in a radio group widget."""

    selected_button: int = qt_property("selected_button")


###############################################################################
@dataclass(frozen=True, slots=True)
class QMainWindowState:
    """Represent the visible state and window metadata of a main window."""

    visible: bool = qt_property("visible")
    window_title: str = qt_property("windowTitle")
    window_file_path: str = qt_property("windowFilePath")
    window_modified: bool = qt_property("windowModified")
