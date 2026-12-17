"""Set of functional tests for components shared by the various specific functional tests.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Local application
from packy.core.app_lifecycle import AppState
from packy.core.archiver_config_model import (
    CompressionLevelLabel,
    CompressionMethodLabel,
    FormatLabel,
)
from packy.core.archiver_settings import ArchiverSettings
from tests.functional.qobject_state_inspector import (
    capture_qobjects_state,
)
from tests.functional.state_definitions.component_state_schemas import (
    ApplicationState,
    ArchiverConfigModelState,
    ArchiverConfigPanelState,
    BatchState,
    BatchWorkspaceState,
    MainWindowState,
)
from tests.functional.state_definitions.ui_element_state_schemas import (
    QActionState,
    QComboBoxState,
    QMenuState,
    QPushButtonState,
    QTableViewState,
    RadioGroupWidgetState,
)
from tests.functional.state_definitions.ui_section_state_schemas import (
    ArchiverConfigGroupState,
    FileSelectionGroupState,
    JobQueueGroupState,
    MenuFileGroupState,
    OutputGroupState,
    StatisticsGroupState,
)

# Standard library
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Local application
    from packy.core.app import App, MainWindow
    from packy.core.archiver_config_panel import ArchiverConfigPanel
    from packy.core.batch import Batch
    from packy.core.batch_workspace import BatchWorkspace

    # Third-party
    from PySide6.QtWidgets import QMainWindow

    # Standard library
    from pathlib import Path


###############################################################################
### App state
###############################################################################
# -----------------------------------------------------------------------------
def capture_app_state(app: App) -> ApplicationState:
    """Capture application lifecycle, metadata, and localization state.

    Args:
        app (App): Running application to inspect.

    Returns:
        ApplicationState: Snapshot of the current application state.
    """
    config = app._config  # pyright: ignore[reportPrivateUsage]
    settings = app.settings
    localization = app.localization
    assert config is not None
    assert settings is not None
    assert localization is not None

    return ApplicationState(
        state=app.state,
        metadata=ApplicationState.MetadataState(
            organization_name=app.organizationName(),
            organization_domain=app.organizationDomain(),
            application_name=app.applicationName(),
            application_display_name=app.applicationDisplayName(),
            application_version=app.applicationVersion(),
        ),
        localization_current_language=localization.current_language,
    )


# -------------------------------------------------------------------------
def expected_app_state_when_started(
    *,
    app_version: str,
    default_language_code: str,
) -> ApplicationState:
    """Build the expected state of a running application.

    Args:
        app_version (str): Expected application version.
        default_language_code (str): Expected current localization language.

    Returns:
        ApplicationState: Expected application state after startup.
    """
    return ApplicationState(
        state=AppState.RUNNING,
        metadata=ApplicationState.MetadataState(
            organization_name="PackY",
            organization_domain="packy.com",
            application_name="PackY",
            application_display_name="PackY",
            application_version=app_version,
        ),
        localization_current_language=default_language_code,
    )


# -------------------------------------------------------------------------
def expected_app_state_when_shutdown(
    *,
    app_version: str,
    default_language_code: str,
) -> ApplicationState:
    """Build the expected state of a finished application.

    Args:
        app_version (str): Expected application version.
        default_language_code (str): Expected current localization language.

    Returns:
        ApplicationState: Expected application state after shutdown.
    """
    return ApplicationState(
        state=AppState.FINISHED,
        metadata=ApplicationState.MetadataState(
            organization_name="PackY",
            organization_domain="packy.com",
            application_name="PackY",
            application_display_name="PackY",
            application_version=app_version,
        ),
        localization_current_language=default_language_code,
    )


###############################################################################
### Batch Workspace state
###############################################################################
# -------------------------------------------------------------------------
def capture_batch_workspace_state(
    batch_workspace: BatchWorkspace,
) -> BatchWorkspaceState:
    """Capture the current state of a batch workspace.

    Args:
        batch_workspace (BatchWorkspace): Workspace to inspect.

    Returns:
        BatchWorkspaceState: Snapshot of the active batch and batch history.
    """
    captured_current_batch = (
        capture_batch_state(batch_workspace.current_batch)
        if batch_workspace.current_batch is not None
        else None
    )
    return BatchWorkspaceState(
        current_batch=captured_current_batch,
        batch_history=tuple(batch_workspace.batch_history),
    )


# -------------------------------------------------------------------------
def expected_batch_workspace_state_when_no_batch_is_open(
    *,
    batch_history: tuple[Path, ...] = (),
) -> BatchWorkspaceState:
    """Build the expected workspace state when no batch is open.

    Args:
        batch_history (tuple[Path, ...]): Expected batch history in display order.

    Returns:
        BatchWorkspaceState: Expected workspace state without an active batch.
    """
    return BatchWorkspaceState(
        current_batch=None,
        batch_history=batch_history,
    )


# -------------------------------------------------------------------------
def expected_batch_workspace_state_when_batch_is_open(
    *,
    current_batch: BatchState,
    batch_history: tuple[Path, ...] = (),
) -> BatchWorkspaceState:
    """Build the expected workspace state when a batch is open.

    Args:
        current_batch (BatchState): Expected state of the active batch.
        batch_history (tuple[Path, ...]): Expected batch history in display order.

    Returns:
        BatchWorkspaceState: Expected workspace state with an active batch.
    """
    return BatchWorkspaceState(
        current_batch=current_batch,
        batch_history=batch_history,
    )


###############################################################################
### Batch state
###############################################################################
# -------------------------------------------------------------------------
def capture_batch_state(batch: Batch) -> BatchState:
    """Capture the path, name, and archiver settings of a batch.

    Args:
        batch (Batch): Batch to inspect.

    Returns:
        BatchState: Snapshot of the batch state.
    """
    return BatchState(
        file_path=batch.file_path,
        display_name=batch.display_name,
        is_modified=batch.is_modified,
        archiver_format=batch.archiver_format,
        archiver_compression_method=batch.archiver_compression_method,
        archiver_compression_level=batch.archiver_compression_level,
    )


# -----------------------------------------------------------------------------
def expected_batch_state(
    *,
    file_path: Path,
    display_name: str = "default-batch.json",
    is_modified: bool = False,
    archiver_settings: ArchiverSettings | None = None,
) -> BatchState:
    """Build the expected state of a default batch.

    Args:
        file_path (Path): Expected batch file path.
        display_name (str): Expected display name for the batch.
        is_modified (bool): Expected modification status for the batch.
        archiver_settings (ArchiverSettings | None): Expected archiver settings.
          If omitted, default settings are used.

    Returns:
        BatchState: Expected state with the default batch display name.
    """
    if archiver_settings is None:
        archiver_settings = ArchiverSettings()
    return BatchState(
        file_path=file_path,
        display_name=display_name,
        is_modified=is_modified,
        archiver_format=archiver_settings.format,
        archiver_compression_method=archiver_settings.compression_method,
        archiver_compression_level=archiver_settings.compression_level,
    )


###############################################################################
### Archiver Config Panel state
###############################################################################
# -----------------------------------------------------------------------------
def capture_archiver_config_panel_state(
    archiver_config_panel: ArchiverConfigPanel,
    main_window: MainWindow,
) -> ArchiverConfigPanelState:
    """Capture the model and widget state of an archiver configuration panel.

    Args:
        archiver_config_panel (ArchiverConfigPanel): Panel whose model to inspect.
        main_window (MainWindow): Main window containing the panel widgets.

    Returns:
        ArchiverConfigPanelState: Snapshot of the panel model and widgets.

    Raises:
        StateSchemaError: The widget state schema is invalid.
        StateCaptureError: A required panel widget or value cannot be captured.
    """
    model = archiver_config_panel.model
    captured_widgets = capture_qobjects_state(
        main_window._ui.archiver_config_group,  # pyright: ignore[reportPrivateUsage]
        ArchiverConfigGroupState,
    )
    captured_current_batch = (
        capture_batch_state(model.current_batch) if model.current_batch is not None else None
    )
    return ArchiverConfigPanelState(
        model=ArchiverConfigModelState(
            current_batch=captured_current_batch,
            format_label=model.format_label,
            compression_method_label=model.compression_method_label,
            compression_level_label=model.compression_level_label,
        ),
        widgets=captured_widgets,
    )


# -----------------------------------------------------------------------------
def expected_archiver_config_panel_state_when_no_batch_is_open() -> ArchiverConfigPanelState:
    """Build the expected archiver panel state when no batch is open.

    Returns:
        ArchiverConfigPanelState: Expected default model state with disabled
          configuration widgets.
    """
    archiver_settings = ArchiverSettings()
    model_state = ArchiverConfigModelState(
        current_batch=None,
        format_label=FormatLabel(archiver_settings.format),
        compression_method_label=CompressionMethodLabel(archiver_settings.compression_method),
        compression_level_label=CompressionLevelLabel(archiver_settings.compression_level),
    )
    return ArchiverConfigPanelState(
        model=model_state,
        widgets=ArchiverConfigGroupState(
            enabled=False,
            format_group_widget=RadioGroupWidgetState(
                selected_button=model_state.format_label.int_value,
            ),
            compression_method=QComboBoxState(
                current_index=model_state.compression_method_label.int_value,
            ),
            compression_level=QComboBoxState(
                current_index=model_state.compression_level_label.int_value,
            ),
        ),
    )


# -----------------------------------------------------------------------------
def expected_archiver_config_panel_state_when_batch_is_open(
    *,
    current_batch: BatchState,
) -> ArchiverConfigPanelState:
    """Build the expected archiver panel state when a batch is open.

    Args:
        current_batch (BatchState): Expected state of the active batch.

    Returns:
        ArchiverConfigPanelState: Expected model state and enabled configuration
          widgets for the batch.
    """
    model_state = ArchiverConfigModelState(
        current_batch=current_batch,
        format_label=FormatLabel(current_batch.archiver_format),
        compression_method_label=CompressionMethodLabel(current_batch.archiver_compression_method),
        compression_level_label=CompressionLevelLabel(current_batch.archiver_compression_level),
    )
    return ArchiverConfigPanelState(
        model=model_state,
        widgets=ArchiverConfigGroupState(
            enabled=True,
            format_group_widget=RadioGroupWidgetState(
                selected_button=model_state.format_label.int_value,
            ),
            compression_method=QComboBoxState(
                current_index=model_state.compression_method_label.int_value,
            ),
            compression_level=QComboBoxState(
                current_index=model_state.compression_level_label.int_value,
            ),
        ),
    )


###############################################################################
### Main Window state
###############################################################################
# -------------------------------------------------------------------------
def capture_main_window_state(main_window: QMainWindow) -> MainWindowState:
    """Capture the properties and UI section states of a main window.

    Args:
        main_window (QMainWindow): Main window to inspect.

    Returns:
        MainWindowState: Snapshot of the main-window state.

    Raises:
        StateSchemaError: The main-window state schema is invalid.
        StateCaptureError: A required object or value cannot be captured.
    """
    return capture_qobjects_state(main_window, MainWindowState)


# -------------------------------------------------------------------------
def expected_main_window_state_when_no_batch_is_open(
    *,
    recent_batches: tuple[Path, ...] = (),
    max_recent_batches: int = 0,
) -> MainWindowState:
    """Build the expected main-window state when no batch is open.

    Args:
        recent_batches (tuple[Path, ...]): Recent batch paths in menu order.
        max_recent_batches (int): Number of recent-batch menu slots.

    Returns:
        MainWindowState: Expected main-window state without an active batch.
    """
    recent_actions = tuple(
        QActionState(
            text=path.name,
            enabled=True,
            visible=True,
        )
        for path in recent_batches[:max_recent_batches]
    )

    placeholder_actions = tuple(
        QActionState(
            enabled=False,
            visible=False,
        )
        for _ in range(max_recent_batches - len(recent_actions))
    )

    open_recent_actions = (
        *recent_actions,
        *placeholder_actions,
        QActionState(
            enabled=True,
            visible=True,
            is_separator=True,
        ),
        QActionState(
            text="Clear List",
            enabled=True,
            visible=True,
        ),
    )

    return MainWindowState(
        visible=True,
        window_title="PackY",
        window_file_path="",
        window_modified=False,
        menu_open_recent=QMenuState(
            enabled=bool(recent_batches),
            actions=open_recent_actions,
        ),
        menu_file=MenuFileGroupState(
            save_batch=QActionState(enabled=False),
            save_batch_as=QActionState(enabled=False),
            close_batch=QActionState(enabled=False),
        ),
        job_queue=JobQueueGroupState(
            table_view=QTableViewState(enabled=False),
            create_job=QPushButtonState(enabled=False),
            remove_job=QPushButtonState(enabled=False),
            save_job=QPushButtonState(enabled=False),
            move_up=QPushButtonState(enabled=False),
            move_down=QPushButtonState(enabled=False),
            run_all=QPushButtonState(enabled=False),
            cancel=QPushButtonState(enabled=False),
        ),
        statistics=StatisticsGroupState(enabled=False),
        file_selection=FileSelectionGroupState(enabled=False),
        output=OutputGroupState(enabled=False),
    )


# -------------------------------------------------------------------------
def expected_main_window_state_when_batch_is_open(
    *,
    recent_batches: tuple[Path, ...] = (),
    max_recent_batches: int,
    current_batch: BatchState,
) -> MainWindowState:
    """Build the expected main-window state when a batch is open.

    Args:
        recent_batches (tuple[Path, ...]): Recent batch paths in menu order.
        max_recent_batches (int): Number of recent-batch menu slots.
        current_batch (BatchState): Expected state of the active batch.

    Returns:
        MainWindowState: Expected main-window state with an active batch.
    """
    recent_actions = tuple(
        QActionState(
            text=path.name,
            enabled=True,
            visible=True,
        )
        for path in recent_batches[:max_recent_batches]
    )

    placeholder_actions = tuple(
        QActionState(
            enabled=False,
            visible=False,
        )
        for _ in range(max_recent_batches - len(recent_actions))
    )

    open_recent_actions = (
        *recent_actions,
        *placeholder_actions,
        QActionState(
            enabled=True,
            visible=True,
            is_separator=True,
        ),
        QActionState(
            text="Clear List",
            enabled=True,
            visible=True,
        ),
    )

    return MainWindowState(
        visible=True,
        window_title=f"{current_batch.display_name}[*] - PackY",
        window_file_path=str(current_batch.file_path),
        window_modified=False,
        menu_open_recent=QMenuState(
            enabled=bool(recent_batches),
            actions=open_recent_actions,
        ),
        menu_file=MenuFileGroupState(
            save_batch=QActionState(enabled=True),
            save_batch_as=QActionState(enabled=True),
            close_batch=QActionState(enabled=True),
        ),
        job_queue=JobQueueGroupState(
            table_view=QTableViewState(enabled=False),
            create_job=QPushButtonState(enabled=True),
            remove_job=QPushButtonState(enabled=False),
            save_job=QPushButtonState(enabled=False),
            move_up=QPushButtonState(enabled=False),
            move_down=QPushButtonState(enabled=False),
            run_all=QPushButtonState(enabled=False),
            cancel=QPushButtonState(enabled=False),
        ),
        statistics=StatisticsGroupState(enabled=False),
        file_selection=FileSelectionGroupState(enabled=False),
        output=OutputGroupState(enabled=False),
    )
