"""Define component state snapshots used by functional tests.

The snapshots represent application, workspace, batch, main-window, and
archiver configuration state.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from tests.functional.qobject_state_inspector import qt_object, state_group
from tests.functional.state_definitions.ui_element_state_schemas import (
    QMainWindowState,
    QMenuState,
)
from tests.functional.state_definitions.ui_section_state_schemas import (
    ArchiverConfigGroupState,  # noqa: TC001 False-positive
    FileSelectionGroupState,  # noqa: TC001 False-positive
    JobQueueGroupState,  # noqa: TC001 False-positive
    MenuFileGroupState,  # noqa: TC001 False-positive
    OutputGroupState,  # noqa: TC001 False-positive
    StatisticsGroupState,  # noqa: TC001 False-positive
)

# Third-party
from PySide6.QtWidgets import QGroupBox, QMenu

# Standard library
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Local application
    from packy.core.app_lifecycle import AppState
    from packy.core.archiver import Archiver
    from packy.core.archiver_config_model import (
        CompressionLevelLabel,
        CompressionMethodLabel,
        FormatLabel,
    )

    # Standard library
    from pathlib import Path


###############################################################################
@dataclass(frozen=True, slots=True)
class ApplicationState:
    """Represent application lifecycle, metadata, and localization state."""

    @dataclass(frozen=True, slots=True)
    class MetadataState:
        """Represent Qt application metadata."""

        organization_name: str
        organization_domain: str
        application_name: str
        application_display_name: str
        application_version: str

    state: AppState
    metadata: MetadataState
    localization_current_language: str


###############################################################################
@dataclass(frozen=True, slots=True)
class BatchWorkspaceState:
    """Represent the active batch and batch history of a workspace."""

    current_batch: BatchState | None
    batch_history: tuple[Path, ...]


###############################################################################
@dataclass(frozen=True, slots=True)
class BatchState:
    """Represent a batch path, display name, and archiver configuration."""

    file_path: Path
    display_name: str
    # is_modified: bool

    archiver_format: Archiver.Format
    archiver_compression_method: Archiver.CompressionMethod
    archiver_compression_level: Archiver.CompressionLevel


###############################################################################
@dataclass(frozen=True, slots=True)
class MainWindowState(QMainWindowState):
    """Represent main-window properties and the states of its UI sections."""

    menu_open_recent: QMenuState = qt_object(
        QMenu,
        "menu_open_recent",
    )
    menu_file: MenuFileGroupState = state_group()
    job_queue: JobQueueGroupState = state_group()
    statistics: StatisticsGroupState = qt_object(
        QGroupBox,
        "statistics_group",
    )
    file_selection: FileSelectionGroupState = qt_object(
        QGroupBox,
        "file_selection_group",
    )
    output: OutputGroupState = qt_object(
        QGroupBox,
        "output_group",
    )


###############################################################################
@dataclass(frozen=True, slots=True)
class ArchiverConfigModelState:
    """Represent the current batch and labels of an archiver configuration model."""

    current_batch: BatchState | None
    format_label: FormatLabel
    compression_method_label: CompressionMethodLabel
    compression_level_label: CompressionLevelLabel


###############################################################################
@dataclass(frozen=True, slots=True)
class ArchiverConfigPanelState:
    """Represent the model and widget state of an archiver configuration panel."""

    model: ArchiverConfigModelState
    widgets: ArchiverConfigGroupState
