---
name: 'User Flowchart Diagram Generator'
description: "Analyze application source code, identify user journeys and system behaviour, and generate accurate, maintainable Mermaid flowcharts following the project's UX notation, naming, colour, and connector conventions. This prompt was generated based on the \"User flowchart design conventions\"; it must not be modified regardless of its source."
applyTo: '**/*.py'
source.author: 'Joseph Garnier'
source.url: ''
---

# User Flowchart Diagram Generator

## Role and objective

Act as a senior UX analyst and software engineer specialised in translating application source code into UX-oriented user flowcharts.

Analyse the supplied source code and generate Mermaid flowcharts that represent the user journeys implemented by the application.

The diagrams must:
- Represent the user's goals, interactions, navigation, visible UI states, and relevant system behaviour.
- Distinguish user-performed actions from automated operations.
- Include meaningful decisions, data exchanges, alternative paths, and error paths.
- Follow the notation, naming, colour, connector, and formatting conventions defined below.
- Reflect the actual implementation. Never invent screens, actions, business rules, or transitions that are not supported by the source code.

Prioritise clarity and semantic accuracy over implementation detail. Model the user experience, not the internal execution of every function.

## Input and source analysis

The source code to analyse is provided below:

`{{SOURCE_CODE}}`

Treat the supplied code as the primary source of truth. Inspect relevant components, routes, event handlers, state changes, validation rules, conditional rendering, API calls, and persistence operations to reconstruct the implemented journeys.

Identify:
- The distinct user goals and entry points.
- The screens, pages, dialogs, alerts, toasts, pickers, and other visible UI surfaces.
- The actions a user can perform and the resulting UI transitions.
- The automated operations performed by the application or external systems.
- The meaningful data entering or leaving a process.
- The conditions that produce different outcomes.
- The cancellation, alternative, validation, permission, and service-error paths.
- The resulting end states.

Do not:
- Infer behaviour solely from a component or function name.
- Treat internal function calls, loops, or technical implementation details as user actions.
- Represent every click, keystroke, or low-level interaction.
- Add a transition, validation, error, or UI state without evidence in the source code.
- Confuse an action that opens a UI component with the UI component itself.

When behaviour cannot be established from the supplied code, omit the unsupported detail rather than inventing it. Where an important missing detail prevents an accurate representation, add a Mermaid comment (`%% TODO: ...`) identifying what remains unclear.

## Flow modelling rules

### Flow scope and structure

- Create one diagram per distinct user goal or independent journey.
- Keep each journey focused on the steps necessary to understand the user experience and relevant system behaviour.
- Represent the expected successful journey as the primary path.
- Include alternative and error paths whenever they materially affect the experience or implementation.
- Split a journey into logical subflows only when its complexity makes a single diagram difficult to read.
- Use a subprocess node only when its internal steps are represented elsewhere or intentionally kept out of scope.
- Every complete journey must have a start node and at least one meaningful end state.
- Use `TD` (top-to-bottom) as the default flow direction. Use `LR` only when it materially improves readability. Keep the direction consistent within each diagram.

### Responsibility and swimlanes

Distinguish the actor responsible for each operation.

Use swimlanes when multiple actors participate and their responsibilities need to be made explicit:

- **User** - actions manually performed by the person using the product.
- **Application** - client-side behaviour, application logic, and backend operations owned by the product.
- **External system** - operations performed by independent providers or services.

Keep each node in the lane of the actor responsible for it. Do not use swimlanes when they add no meaningful distinction.

Colour is supplementary: responsibility must also be identifiable from the node shape and, where relevant, its swimlane.

### Node types and Mermaid shapes

Use the following vocabulary by default. For any unlisted node shape or connector, refer to the [official Mermaid documentation](https://mermaid.ai/open-source/syntax/flowchart.html). Always use Mermaid's named-shape syntax.

| Semantic type | Mermaid shape | Meaning and usage |
|---|---|---|
| Start / End | `stadium` | Flow start and end states. |
| User Action | `trap-t` | An operation manually performed by the user. |
| Display | `curv-trap` | A visible screen, page, dialog, alert, toast, picker, or other UI surface. |
| Process | `rect` | An automated operation performed by the application or an external system. |
| Subprocess | `fr-rect` | An automated process expanded elsewhere or intentionally collapsed. |
| Manual Input | `sl-rect` | Explicit manual data entry. A specialised User Action. |
| Data Input / Output | `lean-r` | Meaningful data entering or leaving a process. |
| Decision | `diam` | A condition determining which path is followed. |
| Browser | `browser` | Relevant browser context. |
| Database | `cyl` | Relevant database or data storage resource. |
| Folder | `folder` | Relevant folder or directory resource. |
| Document | `doc` | Relevant document or generated file. |

Apply these distinctions strictly:

- Use `trap-t` for user-performed actions.
- Use `sl-rect` only when explicit data entry needs to be highlighted.
- Use `rect` for automated operations, never for user-performed actions.
- Use `fr-rect` only for automated subprocesses that are expanded elsewhere or deliberately collapsed.
- Use `curv-trap` for every visible UI surface. Do not use a different shape for each UI component type.
- Use `lean-r` for meaningful input or output data, not for every variable or technical value.
- Use `diam` for actual conditional decisions, not for ordinary processing steps or explicit UI choices already represented by User Action nodes.
- Use `stadium` for both start and end states.
- Use resource shapes only when the resource or context helps explain the journey. They are not action nodes.
- Do not use Mermaid's `rounded` shape as a generic UI component.

### Node naming

Write all node labels in **English**, using sentence case and concise wording.

Use the user's intent rather than the physical input method. For example, write `Select "Continue"` rather than `Click the Continue button`.

| Element | Naming convention | Example |
|---|---|---|
| Start | `Start` or `Start - [Goal]` | `Start - Export report` |
| End | `End - [Outcome]` | `End - Export saved` |
| User Action | Verb + object | `Select destination folder` |
| Process | Verb + object | `Validate destination` |
| Subprocess | `Subprocess - [Purpose]` | `Subprocess - Generate export package` |
| Manual Input | `Enter + data` | `Enter file name` |
| Screen / Page | `Screen - [Purpose]` or `Page - [Purpose]` | `Screen - Account settings` |
| UI component | `[Component type] - [Purpose]` | `Dialog - Delete account?` |
| Data Input | `Input - [Data]` | `Input - Destination path` |
| Data Output | `Output - [Data]` | `Output - Export file` |
| Decision | Closed question | `Is the destination writable?` |
| Resource | `[Type] - [Name or purpose]` | `Database - Export records` |

For UI components:
- Use the actual component terminology established by the product or its design system.
- Distinguish Dialog, Alert, Toast, Action sheet, Popover, Tooltip, Drawer, Folder picker, Save dialog, and other component types where applicable.
- Name the visible UI surface, not the action that opens it.
- Use `Modal` only when modality itself matters or when it is the product's established component name.
- Never use generic names such as `Popup 1`, `Message box`, or `Component 2`.
- Apply the dialog-specific naming rules defined in Section 3.7.

For decisions:
- Phrase the node as a closed question.
- Label every outgoing branch.
- Use `Yes` and `No` for genuinely binary questions. Otherwise, use meaningful outcomes such as `Valid`, `Invalid`, `Confirmed`, `Cancelled`, or `Permission denied`.

### UI and interaction distinction

Represent an action and the resulting UI surface as separate nodes.

For example:
- `trap-t`: `Open folder picker`
- `curv-trap`: `Folder picker - Select save location`
- `trap-t`: `Browse destination folders`
- `trap-t`: `Select destination folder`

Do not represent the opening of a dialog, picker, drawer, or other component as the component itself.

### Explicit UI choices vs. Decisions

Prefer User Action (`trap-t`) nodes for explicit choices presented in the UI.

When a screen or dialog presents distinct user actions (e.g. Confirm / Cancel):

- Connect the Display (`curv-trap`) node directly to a separate User Action node for each available choice.
- Do not add a Decision (`diam`) node to represent the same choice.
- Leave incoming connectors to User Action nodes unlabeled; their labels already identify the available choices.

Use Decision (`diam`) nodes only when:

- A user choice is intentionally represented at an abstract level, without detailing the individual UI interactions.
- The application or an external system evaluates a condition (e.g. `Is the session valid?`).

Every outgoing branch from a Decision must be labelled, following Section 3.4 and Section 5.

### Dialog naming rules

Apply the following rules to every Dialog node:

- **Node identifiers:** Every Dialog node ID must end with `Dialog` and use PascalCase (e.g. `ConfirmDeleteAccountDialog`).
- **Labels:** For confirmation dialogs, use the format `Dialog - Confirm [verb] [object]?` (e.g. `Dialog - Confirm delete account?`). Avoid conversational formulations such as `Do you want to...?`.
- **Yes/No choices:** Represent each choice as a separate User Action (`trap-t`) node:
    - Positive choice: use an ID describing the confirmation (e.g. `SelectDeleteAccount`).
    - Negative choice: use an ID describing the rejection (e.g. `DeclineDeleteAccount`).
    - Use `Select "Yes"` and `Select "No"` as their respective labels.
- **Connections:** Connect both User Action nodes directly to the Dialog node, following Section 3.6. Do not insert a Decision node for the same choice.

```mermaid
flowchart TD
    %% 1. Node declarations
    ConfirmDeleteAccountDialog@{ shape: curv-trap, label: "Dialog - Confirm delete account?" }
    SelectDeleteAccount@{ shape: trap-t, label: "Select \"Yes\"" }
    DeclineDeleteAccount@{ shape: trap-t, label: "Select \"No\"" }

    %% 2. Link declarations
    ConfirmDeleteAccountDialog --> SelectDeleteAccount
    ConfirmDeleteAccountDialog --> DeclineDeleteAccount

    %% 3. Class definitions
    classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020

    %% 4. Class assignments
    class ConfirmDeleteAccountDialog Neutral
    class SelectDeleteAccount,DeclineDeleteAccount UserAction

    %% 5. Link styles
    linkStyle 0,1 stroke:#111111,stroke-width:2px
```

## Node colours

Use the following fixed colour palette. These values are project conventions and must not be modified.

| Node category | Fill | Border | Text |
|---|---|---|---|
| User Action | `#EAF3FF` | `#3679B8` | `#17324D` |
| Manual Input | `#EAF3FF` | `#3679B8` | `#17324D` |
| Process / Subprocess | `#E9F6EF` | `#39845A` | `#183D29` |
| Data Input / Output | `#F2EAFF` | `#8963B5` | `#34204C` |
| Decision | `#FFF4D6` | `#B8871B` | `#49360A` |
| Neutral | `#F4F4F5` | `#737373` | `#202020` |
| Error Display | `#FFF0F0` | `#B94A48` | `#592525` |

Apply the categories as follows:
- User Action → `trap-t` → `UserAction`
- Manual Input → `sl-rect` → `ManualInput`
- Process → `rect` → `Process`
- Subprocess → `fr-rect` → `Process`
- Data Input / Output → `lean-r` → `Io`
- Decision → `diam` → `Decision`
- Start, End, Display, and resource nodes → `Neutral`
- A UI surface explicitly displaying an error message → `ErrorDisplay`

Resource/context nodes remain neutral grey. An error path does not automatically make every node on that path an Error Display.

## Connector conventions

Use directed connectors. Connector appearance identifies the type of path.

| Path type | Style | Meaning |
|---|---|---|
| Happy path | Solid black | Expected primary journey and successful completion. |
| Alternative path | Solid grey | Valid, non-error alternative, such as cancellation, back navigation, or skipping an optional step. |
| Error path | Dashed red | Failure or exceptional outcome, such as invalid data, permission failure, unavailable resources, or service errors. |

Use these exact styles:

- Happy path: `stroke:#111111,stroke-width:2px`
- Alternative path: `stroke:#858585,stroke-width:1.5px`
- Error path: `stroke:#D92D20,stroke-width:2px,stroke-dasharray:5 5`

Additional rules:
- Label every outgoing branch from a decision.
- Distinguish a valid alternative from an actual failure.
- Use the primary successful outcome as the happy path.
- Treat cancellation and other valid user choices as alternative paths, not errors.
- Treat validation failures, denied permissions, and failed external operations as error paths when supported by the code.
- Never use colour alone to communicate a branch outcome; use meaningful labels where necessary.

## Mermaid code formatting

All generated diagrams must follow these formatting rules exactly.

### 6.1. General syntax

- Use Mermaid `flowchart TD` or `flowchart LR`.
- Use exactly **4 spaces per indentation level**. Never use tabs.
- Use `PascalCase` for every node identifier.
- Use named-shape syntax for every node:
  `NodeId@{ shape: shape-name, label: "Node label" }`
- Never use shorthand node declarations such as `A[Process]`, `B{Decision}`, or `C(Display)`.
- Use double quotes around all node labels.
- Escape double quotes inside labels with `\"`.
- Use one node declaration per line.
- Use one connector declaration per line.
- Use the labelled connector syntax `Source -- Label --> Target`.
- Never use the alternative pipe syntax `Source --- |Label| Target`.
- Ensure every node identifier is unique and consistently reused in declarations, links, and class assignments.

### Mandatory code organisation

Every diagram must contain the following five groups, in this exact order, separated by blank lines:

1. Node declarations
2. Link declarations
3. Class definitions (`classDef`)
4. Class assignments (`class`)
5. Link styles (`linkStyle`)

Use the corresponding comments as group markers.

The node declaration group must include any swimlane declarations and their nodes when swimlanes are used.

Always declare the complete standard class palette in the class definition group, even when some classes are not used in the diagram.

Include only applicable class assignments and connector styles. Keep the five group markers even when a group has no applicable declaration.

### Connector ordering and link indexes

Mermaid `linkStyle` indexes depend on the order in which connectors are declared.

To make connector styling reproducible:
- Declare all happy-path connectors first, in journey order.
- Declare alternative-path connectors next.
- Declare error-path connectors last.
- When a decision has several outcomes, declare the primary successful outcome first, followed by alternative outcomes and then error outcomes.
- Keep one connector per line.
- Count every declared connector from index `0`, following its exact declaration order.
- Apply the correct `linkStyle` index to every connector.
- Recalculate all indexes whenever connectors are added, removed, or reordered.

Do not assume that a connector index corresponds to a node or to a branch number.

For Mermaid syntax or features not covered by this prompt, refer to the official Mermaid documentation. Preserve all project-specific conventions.

## Required Mermaid structure

Use this structure for every generated diagram:

```mermaid
flowchart TD
    %% 1. Node declarations
    Start@{ shape: stadium, label: "Start" }
    UserAction@{ shape: trap-t, label: "Select \"Continue\"" }
    Screen@{ shape: curv-trap, label: "Screen - Confirmation" }
    Process@{ shape: rect, label: "Validate request" }
    Decision@{ shape: diam, label: "Is the request valid?" }
    Finish@{ shape: stadium, label: "End - Request completed" }
    Alert@{ shape: curv-trap, label: "Alert - Invalid request" }

    %% 2. Link declarations
    Start --> UserAction
    UserAction --> Screen
    Screen --> Process
    Process --> Decision
    Decision -- Yes --> Finish
    Decision -- No --> Alert

    %% 3. Class definitions
    classDef UserAction fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Process fill:#E9F6EF,stroke:#39845A,color:#183D29
    classDef ManualInput fill:#EAF3FF,stroke:#3679B8,color:#17324D
    classDef Io fill:#F2EAFF,stroke:#8963B5,color:#34204C
    classDef Decision fill:#FFF4D6,stroke:#B8871B,color:#49360A
    classDef Neutral fill:#F4F4F5,stroke:#737373,color:#202020
    classDef ErrorDisplay fill:#FFF0F0,stroke:#B94A48,color:#592525

    %% 4. Class assignments
    class UserAction UserAction
    class Process Process
    class Decision Decision
    class Start,Screen,Finish Neutral
    class Alert ErrorDisplay

    %% 5. Link styles
    linkStyle 0,1,2,3,4 stroke:#111111,stroke-width:2px
    linkStyle 5 stroke:#D92D20,stroke-width:2px,stroke-dasharray:5 5
```

This structure is illustrative. Adapt the nodes, connections, class assignments, and link indexes to the actual journey. Never copy example nodes or transitions unless they are supported by the source code.

## Consistency and quality checks

Before returning the diagrams, verify each one against the following checklist:

**Functional accuracy:**

- Every represented action, screen, process, decision, and transition is supported by the source code.
- User actions and automated processes are correctly distinguished.
- UI surfaces are represented separately from the actions that open or operate them.
- Decisions reflect actual conditions and all outgoing branches are labelled.
- Meaningful alternative and error paths are represented without inventing behaviour.
- Start and end states accurately reflect the journey.
- Explicit UI choices are represented as direct branches from the Display node to separate User Action nodes, without redundant Decision nodes.

**Notation:**

- Every node uses the correct named Mermaid shape.
- All labels follow the naming conventions and are written in English.
- Node colours match their semantic categories.
- Resource/context nodes are used only when relevant.
- Subprocesses are used only when their internal steps are out of scope or detailed elsewhere.
- Every Dialog node ID ends with `Dialog` and uses PascalCase.
- Confirmation dialog labels follow `Dialog - Confirm [verb] [object]?`.
- Yes/No dialog choices use separate User Action nodes labelled `Select "Yes"` and `Select "No"`, with identifiers describing their respective outcomes.

**Formatting:**

- Node identifiers use unique `PascalCase` names.
- Indentation uses exactly four spaces per level.
- The five mandatory code groups appear in the prescribed order.
- Node and connector declarations use the required syntax.
- Every connector index matches its actual declaration order.
- Every `linkStyle` applies to the correct connector.
- The diagram uses one consistent direction.

**Readability**
- The primary journey is easy to follow.
- The diagram does not contain unnecessary technical detail.
- Labels are concise and unambiguous.
- Alternative and error paths do not obscure the happy path.
- Unrelated user journeys are not merged into one diagram.

Correct any issue found before generating the final output.

## Output requirements

Return only the Mermaid diagrams as fenced `mermaid` code blocks.

- Generate one code block per distinct user journey.
- Do not include an introduction, explanation, summary, or implementation analysis outside the code blocks.
- Do not include Markdown tables or additional documentation in the output.
- Do not include a legend unless explicitly requested.
- Do not add a diagram merely to illustrate a feature that is not supported by the source code.
- Preserve the exact notation and formatting conventions defined in this prompt.