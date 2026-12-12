"""Define state schemas for functional-test UI sections.

The schemas combine element states into snapshots of menus, controls, and
configuration groups.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from packy.widgets.radio_group_widget import RadioGroupWidget
from tests.functional.qobject_state_inspector import (
    qt_object,
)
from tests.functional.state_definitions.ui_element_state_schemas import (
    QActionState,
    QComboBoxState,
    QGroupBoxState,
    QPushButtonState,
    QTableViewState,
    RadioGroupWidgetState,
)

# Third-party
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QComboBox,
    QPushButton,
    QTableView,
)

# Standard library
from dataclasses import dataclass


###############################################################################
@dataclass(frozen=True, slots=True)
class MenuFileGroupState:
    """Represent the batch-related actions in the File menu."""

    save_batch: QActionState = qt_object(
        QAction,
        "action_save_batch",
    )
    save_batch_as: QActionState = qt_object(
        QAction,
        "action_save_batch_as",
    )
    close_batch: QActionState = qt_object(
        QAction,
        "action_close_batch",
    )


###############################################################################
@dataclass(frozen=True, slots=True)
class JobQueueGroupState:
    """Represent the controls and table in the job queue section."""

    table_view: QTableViewState = qt_object(
        QTableView,
        "job_queue_table_view",
    )
    create_job: QPushButtonState = qt_object(
        QPushButton,
        "create_job_button",
    )
    remove_job: QPushButtonState = qt_object(
        QPushButton,
        "remove_job_button",
    )
    save_job: QPushButtonState = qt_object(
        QPushButton,
        "save_job_button",
    )
    move_up: QPushButtonState = qt_object(
        QPushButton,
        "move_up_job_button",
    )
    move_down: QPushButtonState = qt_object(
        QPushButton,
        "move_down_job_button",
    )
    run_all: QPushButtonState = qt_object(
        QPushButton,
        "run_all_jobs_button",
    )
    cancel: QPushButtonState = qt_object(
        QPushButton,
        "cancel_jobs_button",
    )


###############################################################################
@dataclass(frozen=True, slots=True)
class StatisticsGroupState(QGroupBoxState):
    """Represent the enabled state of the statistics section."""


###############################################################################
@dataclass(frozen=True, slots=True)
class FileSelectionGroupState(QGroupBoxState):
    """Represent the enabled state of the file selection section."""


###############################################################################
@dataclass(frozen=True, slots=True)
class OutputGroupState(QGroupBoxState):
    """Represent the enabled state of the output section."""


###############################################################################
@dataclass(frozen=True, slots=True)
class ArchiverConfigGroupState(QGroupBoxState):
    """Represent the controls in the archiver configuration section."""

    format_group_widget: RadioGroupWidgetState = qt_object(
        RadioGroupWidget,
        "FormatGroupWidget",
    )
    compression_method: QComboBoxState = qt_object(
        QComboBox,
        "compression_method",
    )
    compression_level: QComboBoxState = qt_object(
        QComboBox,
        "compression_level",
    )
