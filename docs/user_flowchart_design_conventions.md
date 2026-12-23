---
title: "User Flowchart Design Conventions"
author:
  - Joseph Garnier
---

# User flowchart design conventions

## Purpose

This convention defines a compact, shared notation for UX-oriented user flows and wireflows. It uses [Mermaid's named flowchart shapes](https://mermaid.ai/open-source/syntax/flowchart.html#complete-list-of-new-shapes), together with project-specific rules for naming, responsibility, colours, and connector styles.

It is **not a claim of full ISO 5807 or UML compliance**. Mermaid is a diagramming syntax and shape catalogue, not an international modelling standard. Several Mermaid shapes correspond to established flowchart symbols; others are additional semantic shapes for software and information diagrams.

For quick use:

- choose nodes from the [required shape vocabulary](#required-mermaid-shape-vocabulary);
- apply the [naming rules](#naming-rules);
- distinguish user, application, and external-system responsibility as defined in [Responsibility and branching](#responsibility-and-branching);
- apply the standard colours and path styles from [Visual styling](#visual-styling);
- copy the structure of the [complete example](#complete-example---export-a-file) when starting a new flowchart.

## Required Mermaid shape vocabulary

Use the shapes below according to their defined semantics. This is the project's mandatory default vocabulary: shapes must not be selected decoratively or used with a different meaning.

### Shape key

The label inside each node describes its intended use, not a product-specific situation.

**Core flow shapes:**

```mermaid
flowchart LR
    Start@{ shape: stadium, label: "Start / End - Flow boundary" }
    UserAction@{ shape: trap-t, label: "User Action - User-performed operation" }
    Display@{ shape: curv-trap, label: "Display - Screen or visible UI surface" }
    Process@{ shape: rect, label: "Process - Automated operation" }
    SubProcess@{ shape: fr-rect, label: "Subprocess - Collapsed automated subprocess" }
    Manual@{ shape: sl-rect, label: "Manual Input - Explicit manual data entry" }
    DataIo@{ shape: lean-r, label: "Data Input/Output - Data entering or leaving a process"" }
    Decision@{ shape: diam, label: "Decision - Conditional branch" }
```

**Context and resource shapes:**

```mermaid
flowchart LR
    Browser@{ shape: browser, label: "Browser - Browser context" }
    Database@{ shape: cyl, label: "Database - Database storage" }
    Folder@{ shape: folder, label: "Folder - Folder or directory resource" }
    Document@{ shape: doc, label: "Document - Document or generated file" }
```

**Mandatory shape reference:**

| Mermaid shape | Semantic name | Shape Name | Required use | Label pattern |
|---|---|---|---|---|
| `stadium` | Terminal Point | Stadium | Start or end of a flow. Use it consistently for both boundaries unless the project documents another notation. | `Start`; `Start - Export report`; `End - Export saved` |
| `curv-trap` | Display | Curved Trapezoid | Every visible UI surface, including screens, pages, dialogs, alerts, toasts, and pickers. Do not use `rounded` as a generic UI shape. | `Screen - Account settings`; `Dialog - Confirm delete account?` |
| `trap-t` | Manual Operation | Trapezoid Base Top | An operation performed by the user, except explicit manual data entry represented with `sl-rect`. | `Select destination folder`; `Select "Export"` |
| `sl-rect` | Manual Input | Sloped Rectangle | Explicit manual data entry when entering the data is relevant to the flow. | `Enter file name` |
| `rect` | Process | Rectangle | An automated operation performed by the application or an external system. Never use it for a user action. | `Validate destination`; `Save file` |
| `fr-rect` | Subprocess | Framed Rectangle | An automated process whose details are intentionally collapsed or documented in another flowchart. Link it with a `click` directive when the referenced flowchart is available. | `Subprocess - Generate export package` |
| `lean-r` | Data Input/Output | Lean Right | Meaningful data entering or leaving a process. `lean-l` may be used as a mirrored layout variant but has the same semantics. | `Input - Destination path`; `Output - Export file` |
| `diam` | Decision | Diamond | An abstract or automated condition. Phrase it as a closed question and label every outgoing branch. | `Is the destination writable?` |
| `browser` | Browser | Browser | A browser window or browser context when it is relevant to understanding the flow. It is not an action node. | `Browser - Reporting application` |
| `cyl` | Database | Cylinder | Database storage when the storage interaction is relevant. It is not an action node. | `Database - Export records` |
| `folder` | Folder | Folder | A folder or directory resource when it is relevant. It is not an action node. | `Folder - Reports` |
| `doc` | Document | Document | A document or generated file when it is relevant. It is not an action node. | `Document - report.pdf` |

Shapes are semantic, not decorative. Do not introduce another shape unless none of the required shapes expresses the modelling need. Any additional shape must be documented and remain consistent with the project's naming, responsibility, colour, and connector conventions. Refer to the [official Mermaid documentation](https://mermaid.ai/open-source/syntax/flowchart.html#complete-list-of-new-shapes) for syntax not covered here.

### Explicit UI choices vs. decisions

When a screen or component presents distinct actions, connect the Display node directly to one User Action (`trap-t`) for each available choice.

- Identify each choice in the User Action label.
- Leave the incoming connectors unlabeled when the action labels already identify the choices.
- Do not represent the same choice with both a Decision and User Action nodes.

Use a Decision (`diam`) when the user choice is intentionally represented without its UI interactions, or when the application or an external system evaluates a condition.

The comparison below shows the same confirmation choice represented correctly and redundantly. The **Avoid** flow is intentionally non-conforming: it represents the choice first with a Decision and then repeats it with User Actions.

```mermaid
flowchart TB
    %% 1. Node declarations
    subgraph Recommended["Do - Explicit UI choices"]
        direction LR
        ConfirmDeleteAccountDialog@{ shape: curv-trap, label: "Dialog - Confirm delete account?" }
        SelectDeleteAccount@{ shape: trap-t, label: "Select \"Yes\"" }
        DeclineDeleteAccount@{ shape: trap-t, label: "Select \"No\"" }
    end

    subgraph Avoid["Avoid - Redundant Decision and User Actions"]
        direction LR
        RedundantConfirmDeleteAccountDialog@{ shape: curv-trap, label: "Dialog - Confirm delete account?" }
        DoesUserConfirm@{ shape: diam, label: "Does the user confirm?" }
        RedundantSelectDeleteAccount@{ shape: trap-t, label: "Select \"Yes\"" }
        RedundantDeclineDeleteAccount@{ shape: trap-t, label: "Select \"No\"" }
    end

    %% 2. Link declarations
    ConfirmDeleteAccountDialog --> SelectDeleteAccount
    ConfirmDeleteAccountDialog --> DeclineDeleteAccount

    RedundantConfirmDeleteAccountDialog --> DoesUserConfirm
    DoesUserConfirm -- Yes --> RedundantSelectDeleteAccount
    DoesUserConfirm -- No --> RedundantDeclineDeleteAccount

    %% 3. Class definitions
    classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Decision fill:#FFF4D6,stroke:#B8871B,color:#49360A
    classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020

    %% 4. Class assignments
    class SelectDeleteAccount,DeclineDeleteAccount,RedundantSelectDeleteAccount,RedundantDeclineDeleteAccount UserAction
    class DoesUserConfirm Decision
    class ConfirmDeleteAccountDialog,RedundantConfirmDeleteAccountDialog Neutral

    %% 5. Link styles
    linkStyle 0,2,3 stroke:#111111,stroke-width:2px
    linkStyle 1,4 stroke:#858585,stroke-width:1.5px
```

## Naming rules

### General label patterns

Write labels in English, use sentence case, and keep them short. Describe the user's intent or the operation's outcome rather than the physical input method. For example, write `Select "Continue"`, not `Click the Continue button`.

| Element | Naming pattern | Examples | Avoid |
|---|---|---|---|
| User action (`trap-t`) | **Verb + object** | `Select destination folder`; `Cancel export` | `User clicks`; `Click on button` |
| Process (`rect`) | **Verb + object** | `Validate destination`; `Generate export file`; `Save file` | `System does validation`; `Backend processing` |
| Subprocess (`fr-rect`) | **`Subprocess` - purpose** | `Subprocess - Generate export package` | `Process 2` |
| Manual input (`sl-rect`) | **Enter + data** | `Enter file name`; `Enter email address` | `Input field`; `Type here` |
| Screen / page (`curv-trap`) | **`Screen` or `Page` - purpose and relevant state** | `Screen - Report overview with saved export`; `Page - Account settings` | `Go to settings` |
| UI component (`curv-trap`) | **`[Component type] - [Purpose]`** | `Dialog - Confirm delete account?`; `Toast - Changes saved` | `Popup 1`; `Message box` |
| Data input/output (`lean-r`) | **`Input` or `Output` - data** | `Input - Email address`; `Output - Export file` | `Get data`; `Data` |
| Decision (`diam`) | **Closed question** | `Is the session valid?`; `Does the folder exist?` | `Check session`; `Folder validation` |
| Resource or context | **Type - name or purpose** | `Folder - Reports`; `Database - Export records` | `Data`; `Storage` |
| End state (`stadium`) | **`End` - outcome** | `End - Account deleted`; `End - Export cancelled` | `Done`; `Success` |

Use the label to describe the action, condition, data, surface, or outcome. Do not include the actor in the label: responsibility is represented by the node type and, when needed, its swimlane.

### UI surface naming: screens and components

Use Mermaid's Display shape (`curv-trap`) for every visible UI surface. Name each surface using its component type, purpose, and any state that affects the flow.

#### Screens and pages

- Every Screen node ID must end with `Screen`, including nodes labelled `Page` (e.g. `AccountSettingsScreen`, `ActiveBatchScreen`).
- Prefix labels with `Screen - ` or `Page - `.
- Include the relevant UI state when different states affect the journey or implementation.
- Reuse the same node when multiple paths reach the same screen in the same relevant state.
- Create separate nodes when the screen or its relevant state differs.

For example, `ReportOverviewScreen` may represent `Screen - Report overview with no export in progress`, while `SavedExportScreen` represents `Screen - Report overview with saved export`.

#### UI components

Use the product's established design-system or platform terminology. Component names are not interchangeable. Use `Modal` only when modality matters or when it is the established component name; a dialog may be modal, but `Modal` and `Dialog` do not have exactly the same meaning.

Do not name a surface after the action that opens it. `Open folder picker` is a User Action; `Folder picker - Select save location` is the resulting UI surface.

| Component | Use when | Naming example |
|---|---|---|
| Dialog | A focused surface asks for input or a decision | `Dialog - Confirm delete account?` |
| Alert | Important, interruptive information needs attention | `Alert - Payment declined` |
| Toast / Snackbar | Brief, non-blocking feedback is displayed | `Toast - Changes saved` |
| Sheet / Action sheet | A contextual surface presents content or actions | `Action sheet - File actions` |
| Popover / Tooltip | Contextual content is anchored to an element | `Popover - Filter options` |
| Drawer | A panel slides in from an interface edge | `Drawer - Navigation` |
| File picker / Folder picker | The user chooses a file or directory | `Folder picker - Select save location` |
| Save dialog | The user names and saves an item, often with a destination | `Save dialog - Export settings` |

#### Dialogs

Apply these additional rules to Dialog nodes (`curv-trap`):

- Every Dialog node ID must end with `Dialog`, using PascalCase (e.g. `ConfirmDeleteAccountDialog`).
- Phrase a confirmation label as `Dialog - Confirm [verb] [object]?` (e.g. `Dialog - Confirm delete account?`).
- Keep confirmation questions short and action-oriented. Avoid conversational formulations such as `Do you want to...?`.
- Represent each visible choice as a separate User Action (`trap-t`).
- For a Yes/No confirmation:
  - use `Select[Verb][Object]` for the affirmative node ID (e.g. `SelectDeleteAccount`);
  - use `Decline[Verb][Object]` for the negative node ID (e.g. `DeclineDeleteAccount`);
  - use `Select "Yes"` and `Select "No"` as the respective labels.
- Connect both User Actions directly to the Dialog. Do not insert a Decision node for the same choice.
- Leave the connectors unlabeled when the User Action labels already identify the choices.

#### Examples

**Action and resulting UI surface**

```mermaid
flowchart LR
    %% 1. Node declarations
    ReportOverviewScreen@{ shape: curv-trap, label: "Screen - Report overview" }
    OpenFolderPicker@{ shape: trap-t, label: "Open folder picker" }
    SaveLocationFolderPicker@{ shape: curv-trap, label: "Folder picker - Select save location" }
    BrowseDestinationFolders@{ shape: trap-t, label: "Browse destination folders" }
    SelectDestinationFolder@{ shape: trap-t, label: "Select destination folder" }

    %% 2. Link declarations
    ReportOverviewScreen --> OpenFolderPicker
    OpenFolderPicker --> SaveLocationFolderPicker
    SaveLocationFolderPicker --> BrowseDestinationFolders
    BrowseDestinationFolders --> SelectDestinationFolder

    %% 3. Class definitions
    classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020

    %% 4. Class assignments
    class OpenFolderPicker,BrowseDestinationFolders,SelectDestinationFolder UserAction
    class ReportOverviewScreen,SaveLocationFolderPicker Neutral

    %% 5. Link styles
    linkStyle 0,1,2,3 stroke:#111111,stroke-width:2px
```

**Explicit dialog choices**

```mermaid
flowchart LR
    %% 1. Node declarations
    ConfirmOpenNewBatchDialog@{ shape: curv-trap, label: "Dialog - Confirm open new batch?" }
    SelectOpenNewBatch@{ shape: trap-t, label: "Select \"Yes\"" }
    DeclineOpenNewBatch@{ shape: trap-t, label: "Select \"No\"" }

    %% 2. Link declarations
    ConfirmOpenNewBatchDialog --> SelectOpenNewBatch
    ConfirmOpenNewBatchDialog --> DeclineOpenNewBatch

    %% 3. Class definitions
    classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020
    classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D

    %% 4. Class assignments
    class ConfirmOpenNewBatchDialog Neutral
    class SelectOpenNewBatch,DeclineOpenNewBatch UserAction

    %% 5. Link styles
    linkStyle 0 stroke:#111111,stroke-width:2px
    linkStyle 1 stroke:#858585,stroke-width:1.5px
```

## Responsibility and branching

### Responsibility and swimlanes

Assign each operation to the actor that performs it. Use swimlanes when distinguishing actors helps explain ownership, integration boundaries, or implementation responsibility.

| Swimlane | Contains |
|---|---|
| **User** | User Actions (`trap-t`) and explicit Manual Inputs (`sl-rect`) performed by the person using the product |
| **Application** | Client-side behaviour, application logic, and backend operations owned by the product |
| **External system** | Operations and UI surfaces owned by an independent provider or service, such as an identity provider, payment provider, or cloud-storage service |

Keep each node in the lane of the actor that performs the operation or owns the displayed surface. The actor that triggers an operation is not necessarily responsible for performing it.

For example, `Select "Export"` belongs to the User lane, while the resulting `Validate export settings` operation belongs to the Application lane. Do not place validation in the User lane merely because the user initiated it.

Use shape and lane together to communicate responsibility. Colour is supplementary and must not be the only distinction.

### Decisions and branches

Use a Decision (`diam`) only for an abstract choice or a condition evaluated by the application or an external system. Represent visible UI choices as separate User Actions instead.

Phrase every Decision as a closed question and label every outgoing connector with its outcome. Use `Yes` and `No` for genuinely binary conditions. Otherwise, use meaningful outcomes such as `Valid`, `Invalid`, `Permission denied`, `Confirmed`, or `Cancelled`.

Do not use an operation as a Decision label:

- use `Is the destination writable?`, not `Check destination`;
- use `Does the folder exist?`, not `Folder validation`.

## Visual styling

Visual styling reinforces node semantics and path meaning. It must not replace the distinctions already provided by shapes, labels, and swimlanes.

### Node colours

Node colours reinforce the semantic distinction already expressed by shapes. Apply the *blue* User Action style to `trap-t` and `sl-rect` nodes, and the *green* Process style to `rect` and `fr-rect` nodes. Responsibility must remain identifiable from the shape, label, or swimlane when colour is unavailable.

Apply the following palette consistently throughout the project.

| Node category | Fill | Border | Apply to |
|---|---|---|---|
| User action | Pale blue `#EAF3FF` | Blue `#3679B8` | User-operated `trap-t` nodes |
| Manual input | Pale blue `#EAF3FF` | Blue `#3679B8` | `sl-rect` nodes |
| Process | Pale green `#E9F6EF` | Green `#39845A` | Automated `rect` and `fr-rect` nodes |
| Data input/output | Pale purple `#F2EAFF` | Purple `#8963B5` | `lean-r` and `lean-l` nodes |
| Decision | Pale amber `#FFF4D6` | Amber `#B8871B` | `diam` nodes |
| Neutral | Light grey `#F4F4F5` | Grey `#737373` | Displays, flow boundaries, and context or resource nodes |
| Error display, optional | Pale red `#FFF0F0` | Red `#B94A48` | A `curv-trap` node that displays an error message |

Use these class definitions:

```text
classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D
classDef Process fill:#E9F6EF,stroke:#39845A,color:#183D29
classDef ManualInput fill:#EAF3FF,stroke:#3679B8,color:#17324D
classDef Io fill:#F2EAFF,stroke:#8963B5,color:#34204C
classDef Decision fill:#FFF4D6,stroke:#B8871B,color:#49360A
classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020
classDef ErrorDisplay fill:#FFF0F0,stroke:#B94A48,color:#592525
```

An `fr-rect` subprocess uses the Process class because subprocesses in this convention are automated. Resource and context nodes remain neutral unless the project documents a specific exception.

### Connector styles

Use connector appearance to identify the path type.

| Path type | Appearance | Meaning | Typical cases |
|---|---|---|---|
| Happy path | **Solid black** | Expected primary journey | Successful completion of the task |
| Alternative path | **Solid grey** | Valid, non-error alternative | Cancel, go back, skip, or choose another option |
| Error path | **Dashed red** | Failure or exceptional route | Invalid data, unavailable destination, missing permission, or service error |

Use the following Mermaid styles, replacing the placeholders with the relevant link indexes:

```text
linkStyle <happy-path-indexes> stroke:#111111,stroke-width:2px
linkStyle <alternative-path-indexes> stroke:#858585,stroke-width:1.5px
linkStyle <error-path-indexes> stroke:#D92D20,stroke-width:2px,stroke-dasharray:5 5
```

Keep arrows directed. A branch label describes its outcome; it does not determine its colour. For example, a `No` branch may be a valid alternative or an error depending on the condition.

Link indexes follow the order of the link declarations. Update every affected `linkStyle` declaration whenever links are added, removed, or reordered.

These connector styles are project-specific conventions, not semantic rules prescribed by ISO 5807, UML, or Mermaid.

## Flow scope and composition

A flowchart must describe one coherent user goal at a level of detail that supports product and engineering decisions.

| Concern | Convention |
|---|---|
| Goal | Model one primary user goal per flowchart. Split unrelated goals into separate flows. |
| Boundaries | Include a clear Start node and every meaningful End state. Name each End state by its outcome. |
| UI surfaces | Include each screen or component that changes what the user can see or do. Represent the surface separately from the action performed on it. |
| User actions | Include actions that advance, cancel, redirect, or recover the journey. Do not model individual clicks, keystrokes, pointer movements, or folder expansions unless they affect a requirement. |
| Automated behaviour | Include application or external-system operations when they affect the experience, explain an integration, produce meaningful data, or create a relevant failure condition. |
| Data | Show data nodes only when the data passed into or out of an operation is meaningful to understanding the flow. |
| Branches | Keep the happy path easy to follow. Include alternatives and errors when they affect the experience or implementation, especially cancellation, back navigation, validation failure, missing permissions, retries, and service errors. |
| Direction | Use one direction consistently within a flowchart: `TD` or `LR`. |
| Readability | Avoid crossing connectors and excessively long labels. Split the diagram into linked subflows when it becomes difficult to scan. |
| Subflows | Use `fr-rect` for an intentionally collapsed automated subprocess. Link it to its separate flowchart when that flowchart is available. |

A flowchart should show enough system behaviour to explain the journey, but it should not attempt to reproduce implementation code or every transient UI event. Use a wireframe alongside the flowchart when layout or the exact interaction target matters.

## Mermaid code formatting

All Mermaid diagrams must follow the structure demonstrated in the [complete example](#complete-example---export-a-file).

- **Indentation:** Use exactly 4 spaces. Never use tabs.
- **Node identifiers:** Use PascalCase (e.g. `SelectExport`, `ValidateDestination`). Limit each identifier to a maximum of five semantic words.
- **Node syntax:** Always use the named-shape syntax: `<id>@{ shape: <shape-name>, label: "<label>" }`. Do not use shorthand declarations.
- **Link labels:** Use `<source> -- <label> --> <target>` for labelled links (e.g. `IsWritable -- No --> Alert`). Do not use the pipe syntax `<source> --- |<label>|<target>`.
- **Code organisation:** Divide every diagram into five groups, in this order, separated by blank lines:
  1. Node declarations
  2. Link declarations
  3. Class definitions (`classDef`)
  4. Class assignments (`class`)
  5. Link styles (`linkStyle`)
- **Interactions:** Add a sixth group named `Interactions` after the link styles only when the diagram contains `click` directives.

Use `click` directives to link `fr-rect` subprocesses to separately documented flowcharts:

- use the subprocess node ID as the click target;
- provide the destination URL or anchor;
- include a descriptive tooltip;
- use `_self` to open the referenced flowchart in the current tab.

Use this syntax:

```text
%% 6. Interactions
click GenerateExportSubprocess href "#generate-export-package" "Open the Generate export package workflow" _self
```

Place any other project-specific Mermaid directives after these standard groups and document their purpose.

## Complete example - Export a file

This example includes every core node category in the convention: start/end, screen, UI component, user action, system action, input/output, and decision. It also demonstrates the agreed colours and all three connector styles.

```mermaid
flowchart TD
    %% 1. Node declarations
    Start@{ shape: stadium, label: "Start" }
    Browser@{ shape: browser, label: "Browser - Reporting application" }
    ExportReportScreen@{ shape: curv-trap, label: "Screen - Report overview with no export in progress" }
    SelectExport@{ shape: trap-t, label: "Select \"Export\"" }
    SettingsDialog@{ shape: curv-trap, label: "Dialog - Export settings" }
    ContinueExport@{ shape: trap-t, label: "Select \"Continue\"" }
    CancelExport@{ shape: trap-t, label: "Select \"Cancel\"" }
    EnterFileName@{ shape: sl-rect, label: "Enter file name" }
    FileName@{ shape: lean-r, label: "Input - File name" }
    OpenFolderPicker@{ shape: trap-t, label: "Open folder picker" }
    FolderPicker@{ shape: curv-trap, label: "Folder picker - Select save location" }
    BrowseFolders@{ shape: trap-t, label: "Browse destination folders" }
    SelectFolder@{ shape: trap-t, label: "Select destination folder" }
    DestinationFolder@{ shape: folder, label: "Folder - Reports" }
    DestinationPath@{ shape: lean-r, label: "Input - Destination path" }
    ValidateDestination@{ shape: rect, label: "Validate destination" }
    IsDestinationWritable@{ shape: diam, label: "Is the destination writable?" }
    GenerateExportSubprocess@{ shape: fr-rect, label: "Subprocess - Generate export package" }
    WriteExportFile@{ shape: rect, label: "Write export file" }
    ExportFile@{ shape: lean-r, label: "Output - Export file" }
    ExportDocument@{ shape: doc, label: "Document - report.pdf" }
    RegisterExportMetadata@{ shape: rect, label: "Register export metadata" }
    ExportDatabase@{ shape: cyl, label: "Database - Export records" }
    SavedExportScreen@{ shape: curv-trap, label: "Screen - Report overview with saved export" }
    ExportCompletedToast@{ shape: curv-trap, label: "Toast - Export completed" }
    Finish@{ shape: stadium, label: "End - Export saved" }
    ExportCancelled@{ shape: stadium, label: "End - Export cancelled" }
    DestinationUnavailableAlert@{ shape: curv-trap, label: "Alert - Destination unavailable" }
    RetryDestination@{ shape: trap-t, label: "Choose another destination" }
    ReturnToReport@{ shape: trap-t, label: "Return to report overview" }

    %% 2. Link declarations
    Start --> Browser
    Browser --> ExportReportScreen
    ExportReportScreen --> SelectExport
    SelectExport --> SettingsDialog
    SettingsDialog --> ContinueExport
    ContinueExport --> EnterFileName
    EnterFileName --> FileName
    FileName --> OpenFolderPicker
    OpenFolderPicker --> FolderPicker
    FolderPicker --> BrowseFolders
    BrowseFolders --> SelectFolder
    SelectFolder --> DestinationFolder
    DestinationFolder --> DestinationPath
    DestinationPath --> ValidateDestination
    ValidateDestination --> IsDestinationWritable
    IsDestinationWritable -- Yes --> GenerateExportSubprocess
    GenerateExportSubprocess --> WriteExportFile
    WriteExportFile --> ExportFile
    ExportFile --> ExportDocument
    ExportDocument --> RegisterExportMetadata
    RegisterExportMetadata --> ExportDatabase
    ExportDatabase --> SavedExportScreen
    SavedExportScreen --> ExportCompletedToast
    ExportCompletedToast --> Finish

    SettingsDialog --> CancelExport
    CancelExport --> ExportCancelled

    IsDestinationWritable -- No --> DestinationUnavailableAlert
    DestinationUnavailableAlert --> RetryDestination
    RetryDestination --> FolderPicker
    DestinationUnavailableAlert --> ReturnToReport
    ReturnToReport --> ExportReportScreen

    %% 3. Class definitions
    classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Process fill:#E9F6EF,stroke:#39845A,color:#183D29
    classDef ManualInput fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Io fill:#F2EAFF,stroke:#8963B5,color:#34204C
    classDef Decision fill:#FFF4D6,stroke:#B8871B,color:#49360A
    classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020
    classDef ErrorDisplay fill:#FFF0F0,stroke:#B94A48,color:#592525

    %% 4. Class assignments
    class SelectExport,ContinueExport,CancelExport,OpenFolderPicker,BrowseFolders,SelectFolder,RetryDestination,ReturnToReport UserAction
    class EnterFileName ManualInput
    class ValidateDestination,GenerateExportSubprocess,WriteExportFile,RegisterExportMetadata Process
    class FileName,DestinationPath,ExportFile Io
    class IsDestinationWritable Decision
    class Start,Browser,ExportReportScreen,SettingsDialog,FolderPicker,DestinationFolder,ExportDocument,ExportDatabase,SavedExportScreen,ExportCompletedToast,Finish,ExportCancelled Neutral
    class DestinationUnavailableAlert ErrorDisplay

    %% 5. Link styles
    linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23 stroke:#111111,stroke-width:2px
    linkStyle 24,25,29,30 stroke:#858585,stroke-width:1.5px
    linkStyle 26,27,28 stroke:#D92D20,stroke-width:2px,stroke-dasharray:5 5

    %% 6. Interactions
    click GenerateExportSubprocess href "#generate-export-package" "Open the Generate export package workflow" _self
```

### Example legend

**Shapes and node colours**

| Appearance | Meaning |
|---|---|
| `stadium`, neutral grey | Start or end of the flow |
| `curv-trap`, neutral grey | Display (screen, page, or UI surface) |
| `trap-t`, pale blue | User action |
| `rect`, pale green | Automated process |
| `fr-rect`, pale green | Automated subprocess |
| `sl-rect`, pale blue | Manual input |
| `lean-r`, pale purple | Data input/output |
| `diam`, pale amber | Decision |
| `browser`, `folder`, `doc`, `cyl`, neutral grey | Browser context, directory, document, or database resource |
| `curv-trap`, pale red | Error message displayed to the user |

**Connections**

| Appearance | Meaning |
|---|---|
| Solid black | Happy path - expected primary journey |
| Solid grey | Alternative path - valid non-error route |
| Dashed red | Error path - failure or exceptional route |

## References

- [Mermaid - Flowcharts](https://mermaid.js.org/syntax/flowchart.html). Official shape catalogue, named-shape syntax, and link styling.
- [ISO 5807:1985 - Information processing: Documentation symbols and conventions](https://www.iso.org/standard/11955.html). International standard covering documentation symbols and conventions for information-processing flowcharts.
- [OMG - Unified Modeling Language (UML) 2.5.1](https://www.omg.org/spec/UML/). Formal modelling specification; use UML activity notation when UML conformance is required.
