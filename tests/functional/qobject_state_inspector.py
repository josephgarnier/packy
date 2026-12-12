"""Capture typed dataclass state from Qt object hierarchies.

This module defines field specifiers for mapping Qt properties, getters, child
objects, collections, and nested groups to immutable state dataclasses.

Copyright 2023-present, Marie-Neige Chapel and Joseph Garnier
All rights reserved.

See LICENSE.md file for more information.
"""

# Standard library
from dataclasses import MISSING, Field, dataclass, field, fields, is_dataclass
from inspect import signature
from types import NoneType, UnionType
from typing import (
    TYPE_CHECKING,
    Any,
    Final,
    Literal,
    Union,
    cast,
    get_args,
    get_origin,
    get_type_hints,
)
from unittest.mock import ANY

if TYPE_CHECKING:
    # Third-party
    from PySide6.QtCore import QObject

    # Standard library
    from collections.abc import Iterable


###############################################################################
### Exceptions
###############################################################################
# -----------------------------------------------------------------------------
class StateCaptureError(AssertionError):
    """Raised when a state dataclass defines an invalid capture schema."""


# -----------------------------------------------------------------------------
class StateSchemaError(TypeError):
    """Raised when a valid state schema cannot be captured from Qt objects."""


###############################################################################
### Internal state field specifications
###############################################################################
# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _QtPropertySpec:
    """Represent a state field read from a Qt property."""

    name: str


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _QtGetterSpec:
    """Represent a state field read from a zero-argument Qt getter."""

    name: str


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _QtObjectSpec:
    """Represent state captured from a named child Qt object."""

    object_type: type[QObject]
    object_name: str


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _QtCollectionSpec:
    """Represent states captured from a Qt object collection member."""

    item_type: type[QObject]
    object_name: str


# -----------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _StateGroupSpec:
    """Represent nested state captured from the current Qt object."""


type _StateFieldSpec = (
    _QtPropertySpec | _QtGetterSpec | _QtObjectSpec | _QtCollectionSpec | _StateGroupSpec
)

_STATE_FIELD_SPEC_KEY: Final[str] = "packy.qobject_state.state_field_spec"


###############################################################################
### State field declaration helpers
###############################################################################
# -----------------------------------------------------------------------------
def qt_property(name: str) -> Any:  # noqa: ANN401 this helper act as dataclass field specifiers, similarly to dataclasses.field().
    """Declare a state field captured from a Qt property.

    Args:
        name (str): Name of the readable Qt property.

    Returns:
        Any: Dataclass field configured with the property capture specification.
    """
    return _field_with_state_spec(_QtPropertySpec(name))


# -----------------------------------------------------------------------------
def qt_getter(name: str) -> Any:  # noqa: ANN401 this helper act as dataclass field specifiers, similarly to dataclasses.field().
    """Declare a state field captured from a zero-argument Qt getter.

    Args:
        name (str): Name of the callable getter.

    Returns:
        Any: Dataclass field configured with the getter capture specification.
    """
    return _field_with_state_spec(_QtGetterSpec(name))


# -----------------------------------------------------------------------------
def qt_object(
    object_type: type[QObject],
    object_name: str,
) -> Any:  # noqa: ANN401 this helper act as dataclass field specifiers, similarly to dataclasses.field().
    """Declare nested state captured from a named child Qt object.

    Args:
        object_type (type[QObject]): Required type of the child object.
        object_name (str): Qt object name used to locate the child.

    Returns:
        Any: Dataclass field configured with the child-object specification.
    """
    return _field_with_state_spec(
        _QtObjectSpec(
            object_type=object_type,
            object_name=object_name,
        ),
    )


# -----------------------------------------------------------------------------
def qt_collection(
    item_type: type[QObject],
    member_name: str,
) -> Any:  # noqa: ANN401 this helper act as dataclass field specifiers, similarly to dataclasses.field().
    """Declare states captured from a Qt object collection member.

    The member may be an iterable attribute or a zero-argument callable that
    returns an iterable.

    Args:
        item_type (type[QObject]): Required type of each collection item.
        member_name (str): Name of the collection attribute or getter.

    Returns:
        Any: Dataclass field configured with the collection specification.
    """
    return _field_with_state_spec(
        _QtCollectionSpec(
            item_type=item_type,
            object_name=member_name,
        ),
    )


# -----------------------------------------------------------------------------
def state_group() -> Any:  # noqa: ANN401 this helper act as dataclass field specifiers, similarly to dataclasses.field().
    """Declare nested state captured from the current Qt object.

    Returns:
        Any: Dataclass field configured with the nested-group specification.
    """
    return _field_with_state_spec(_StateGroupSpec())


# -----------------------------------------------------------------------------
def _field_with_state_spec(spec: _StateFieldSpec) -> Any:  # noqa: ANN401 this helper act as dataclass field specifiers, similarly to dataclasses.field().
    """Create a dataclass field containing a state capture specification.

    The field defaults to :data:`unittest.mock.ANY` when its containing dataclass
    is constructed without a captured value.

    Args:
        spec (_StateFieldSpec): State capture specification to store.

    Returns:
        Any: Configured dataclass field.
    """
    return field(
        default_factory=lambda: ANY,
        metadata={
            _STATE_FIELD_SPEC_KEY: spec,
        },
    )


###############################################################################
### State capture API and orchestration
###############################################################################
# -----------------------------------------------------------------------------
def capture_qobjects_state[StateT](
    state_source_qobject: QObject,
    state_cls: type[StateT],
) -> StateT:
    """Capture a typed state snapshot from a Qt object hierarchy.

    Fields declared with the state field helpers are populated recursively.
    Fields without a capture specification retain their dataclass defaults.

    Args:
        state_source_qobject (QObject): Root Qt object from which to capture state.
        state_cls (type[StateT]): Dataclass type that defines the state schema.

    Returns:
        StateT: State dataclass populated with captured values.

    Raises:
        StateSchemaError: The state type or one of its fields defines an invalid
          or unresolved schema.
        StateCaptureError: A referenced Qt object, property, getter, or collection
          cannot be captured.
    """
    if not _is_state_cls(state_cls):
        msg = f"{state_cls!r} must be a dataclass type, got {_format_type_for_error(state_cls)}"
        raise StateSchemaError(msg)

    return _capture_qobjects_state(
        state_source_qobject=state_source_qobject,
        state_cls=state_cls,
        state_path=state_cls.__qualname__,
    )


# -----------------------------------------------------------------------------
def _capture_qobjects_state[StateT](
    *,
    state_source_qobject: QObject,
    state_cls: type[StateT],
    state_path: str,
) -> StateT:
    """Capture a state dataclass from a Qt object.

    Args:
        state_source_qobject (QObject): Qt object from which to capture state.
        state_cls (type[StateT]): Dataclass type that defines the state schema.
        state_path (str): Diagnostic path identifying the current state object.

    Returns:
        StateT: State dataclass populated with captured values.

    Raises:
        StateSchemaError: Type annotations or field declarations are invalid, or
          the state dataclass cannot be constructed from the captured values.
        StateCaptureError: A referenced Qt object, property, getter, or collection
          cannot be captured.
    """
    try:
        type_hints = get_type_hints(state_cls)
    except (NameError, TypeError) as error:
        msg = f"{state_path}: unable to resolve state type annotations"
        raise StateSchemaError(msg) from error

    values: dict[str, object] = {}
    for state_cls_field in fields(cast("Any", state_cls)):
        field_path = f"{state_path}.{state_cls_field.name}"

        spec = _get_state_field_spec(
            state_cls_field,
            path=field_path,
        )

        if spec is None:
            if (
                state_cls_field.init
                and state_cls_field.default is MISSING
                and state_cls_field.default_factory is MISSING
            ):
                msg = (
                    f"{field_path}: field has no Qt state specification and "
                    "cannot be ignored because it has no default value"
                )
                raise StateSchemaError(msg)
            continue

        if not state_cls_field.init:
            msg = f"{field_path}: field has init=False, but captured fields require init=True"
            raise StateSchemaError(msg)

        try:
            field_annotation: object = type_hints[state_cls_field.name]
        except KeyError as error:
            msg = f"{field_path}: field has no resolvable type annotation"
            raise StateSchemaError(msg) from error

        value = _capture_state_field_value(
            state_source_qobject=state_source_qobject,
            field_annotation=field_annotation,
            field_spec=spec,
            field_path=field_path,
        )
        values[state_cls_field.name] = value

    try:
        signature(state_cls).bind(**values)
    except TypeError as error:
        msg = (
            f"{state_path}: could not construct {state_cls.__qualname__} "
            f"from captured values: {error}"
        )
        raise StateSchemaError(msg) from error

    return state_cls(**values)


# -----------------------------------------------------------------------------
def _capture_state_field_value(
    *,
    state_source_qobject: QObject,
    field_annotation: object,
    field_spec: _StateFieldSpec,
    field_path: str,
) -> object:
    """Capture the value for one state field.

    Args:
        state_source_qobject (QObject): Qt object used as the capture source.
        field_annotation (object): Resolved annotation of the state field.
        field_spec (_StateFieldSpec): Capture specification for the field.
        field_path (str): Diagnostic path identifying the field.

    Returns:
        object: Captured field value.

    Raises:
        StateSchemaError: The field annotation is incompatible with its capture
          specification or captured value.
        StateCaptureError: The referenced Qt state cannot be read or validated.
    """
    if isinstance(field_spec, _QtPropertySpec):
        value = _read_qt_property_value(
            state_source_qobject,
            property_name=field_spec.name,
            state_field_path=field_path,
        )
        if not _is_value_compatible_with_annotation(value, field_annotation):
            msg = (
                f"{field_path}: Qt property {field_spec.name!r} returns "
                f"{_format_type_for_error(type(value))}, but the field is annotated as "
                f"{_format_type_for_error(field_annotation)}"
            )
            raise StateSchemaError(msg)
        return value

    if isinstance(field_spec, _QtGetterSpec):
        value = _read_qt_getter_value(
            state_source_qobject,
            getter_name=field_spec.name,
            state_field_path=field_path,
        )
        if not _is_value_compatible_with_annotation(value, field_annotation):
            msg = (
                f"{field_path}: Qt getter {field_spec.name!r}() returns "
                f"{_format_type_for_error(type(value))}, but the field is annotated as "
                f"{_format_type_for_error(field_annotation)}"
            )
            raise StateSchemaError(msg)
        return value

    if isinstance(field_spec, _QtObjectSpec):
        child_state_cls = _extract_state_field_cls(
            field_annotation,
            state_field_path=field_path,
            spec_name="qt_object()",
        )
        child_qobject = _find_child_qobject(
            state_source_qobject,
            object_type=field_spec.object_type,
            object_name=field_spec.object_name,
            state_field_path=field_path,
        )
        return _capture_qobjects_state(
            state_source_qobject=child_qobject,
            state_cls=child_state_cls,
            state_path=field_path,
        )

    if isinstance(field_spec, _QtCollectionSpec):
        item_state_cls = _extract_collection_item_state_cls(
            field_annotation,
            state_field_path=field_path,
        )
        collection_qobjects = _read_qobject_collection_member(
            state_source_qobject,
            field_spec,
            state_field_path=field_path,
        )
        return tuple(
            _capture_qobjects_state(
                state_source_qobject=item_qobject,
                state_cls=item_state_cls,
                state_path=f"{field_path}[{index}]",
            )
            for index, item_qobject in enumerate(collection_qobjects)
        )

    assert isinstance(field_spec, _StateGroupSpec)
    state_field_cls = _extract_state_field_cls(
        field_annotation,
        state_field_path=field_path,
        spec_name="state_group()",
    )
    return _capture_qobjects_state(
        state_source_qobject=state_source_qobject,
        state_cls=state_field_cls,
        state_path=field_path,
    )


###############################################################################
### Qt object lookup and value extraction
###############################################################################
# -----------------------------------------------------------------------------
def _read_qt_property_value(
    state_source_qobject: QObject,
    *,
    property_name: str,
    state_field_path: str,
) -> object:
    """Read a declared Qt property from an object.

    Args:
        state_source_qobject (QObject): Qt object that owns the property.
        property_name (str): Name of the property to read.
        state_field_path (str): Diagnostic path identifying the state field.

    Returns:
        object: Current property value.

    Raises:
        StateCaptureError: The property does not exist or is not readable.
    """
    meta_object = state_source_qobject.metaObject()
    property_index = meta_object.indexOfProperty(property_name)
    if property_index < 0:
        msg = (
            f"{state_field_path}: Qt property {property_name!r} was not found on "
            f"{_format_qobject_for_error(state_source_qobject)}"
        )
        raise StateCaptureError(msg)

    meta_property = meta_object.property(property_index)
    if not meta_property.isReadable():
        msg = (
            f"{state_field_path}: Qt property {property_name!r} is not readable on "
            f"{_format_qobject_for_error(state_source_qobject)}"
        )
        raise StateCaptureError(msg)

    return meta_property.read(state_source_qobject)


# -----------------------------------------------------------------------------
def _read_qt_getter_value(
    state_source_qobject: QObject,
    *,
    getter_name: str,
    state_field_path: str,
) -> object:
    """Call a zero-argument Qt getter and return its value.

    Args:
        state_source_qobject (QObject): Qt object that owns the getter.
        getter_name (str): Name of the getter to call.
        state_field_path (str): Diagnostic path identifying the state field.

    Returns:
        object: Value returned by the getter.

    Raises:
        StateCaptureError: The getter is missing, is not callable, or raises an
          exception.
    """
    try:
        getter = getattr(state_source_qobject, getter_name)
    except AttributeError as error:
        msg = (
            f"{state_field_path}: getter {getter_name!r} was not found on "
            f"{_format_qobject_for_error(state_source_qobject)}"
        )
        raise StateCaptureError(msg) from error

    if not callable(getter):
        msg = (
            f"{state_field_path}: member {getter_name!r} is not callable on "
            f"{_format_qobject_for_error(state_source_qobject)}"
        )
        raise StateCaptureError(msg)

    try:
        return getter()
    except Exception as error:
        msg = (
            f"{state_field_path}: calling getter {getter_name!r} failed on "
            f"{_format_qobject_for_error(state_source_qobject)}: {error}"
        )
        raise StateCaptureError(msg) from error


# -----------------------------------------------------------------------------
def _find_child_qobject(
    search_root_qobject: QObject,
    *,
    object_type: type[QObject],
    object_name: str,
    state_field_path: str,
) -> QObject:
    """Find a child Qt object by type and name.

    Args:
        search_root_qobject (QObject): The root Qt object to search under.
        object_type (type[QObject]): The type of the child object to find.
        object_name (str): The name of the child object to find.
        state_field_path (str): The diagnostic path identifying the state field.

    Raises:
        StateCaptureError: If the child object is not found.

    Returns:
        QObject: The found child Qt object.
    """
    child = search_root_qobject.findChild(
        object_type,
        object_name,
    )

    if child is None:
        msg = (
            f"{state_field_path}: child {object_type.__name__}"
            f"(objectName={object_name!r}) was not found under "
            f"{_format_qobject_for_error(search_root_qobject)}"
        )
        raise StateCaptureError(msg)

    return child


# -----------------------------------------------------------------------------
def _read_qobject_collection_member(
    state_source_qobject: QObject,
    spec: _QtCollectionSpec,
    *,
    state_field_path: str,
) -> tuple[QObject, ...]:
    """Read and validate a Qt object collection member.

    The member may be an iterable attribute or a zero-argument callable that
    returns an iterable. Collection order is preserved.

    Args:
        state_source_qobject (QObject): Qt object that owns the member.
        spec (_QtCollectionSpec): Collection member and item type specification.
        state_field_path (str): Diagnostic path identifying the state field.

    Returns:
        tuple[QObject, ...]: Validated Qt objects in collection order.

    Raises:
        StateCaptureError: The member is missing, cannot be read or iterated, or
          contains an object of an unexpected type.
    """
    try:
        member_name = getattr(state_source_qobject, spec.object_name)
    except AttributeError as error:
        msg = (
            f"{state_field_path}: collection member {spec.object_name!r} was not found on "
            f"{_format_qobject_for_error(state_source_qobject)}"
        )
        raise StateCaptureError(msg) from error

    try:
        result: object = member_name() if callable(member_name) else member_name
    except Exception as error:
        msg = (
            f"{state_field_path}: reading collection member {spec.object_name!r} failed on "
            f"{_format_qobject_for_error(state_source_qobject)}: {error}"
        )
        raise StateCaptureError(msg) from error

    try:
        collection_items = tuple(cast("Iterable[object]", result))
    except TypeError as error:
        msg = (
            f"{state_field_path}: collection member {spec.object_name!r} returns "
            f"{_format_type_for_error(type(result))}, but an iterable is required"
        )
        raise StateCaptureError(msg) from error
    except Exception as error:
        msg = (
            f"{state_field_path}: iterating over collection member"
            f"{spec.object_name!r} failed: {error}"
        )
        raise StateCaptureError(msg) from error

    validated_qobjects: list[QObject] = []
    for index, item_qobject in enumerate(collection_items):
        if not isinstance(item_qobject, spec.item_type):
            msg = (
                f"{state_field_path}[{index}]: collection member {spec.object_name!r} returned "
                f"{_format_type_for_error(type(item_qobject))}, but qt_collection() expects "
                f"{_format_type_for_error(spec.item_type)}"
            )
            raise StateCaptureError(msg)
        validated_qobjects.append(item_qobject)

    return tuple(validated_qobjects)


###############################################################################
### State schema validation
###############################################################################
# -----------------------------------------------------------------------------
def _is_state_cls(candidate: object) -> bool:
    """Return whether a value is a dataclass type.

    Args:
        candidate (object): Value to inspect.

    Returns:
        bool: ``True`` if the value is a dataclass type; otherwise, ``False``.
    """
    return isinstance(candidate, type) and is_dataclass(candidate)


# -----------------------------------------------------------------------------
def _get_state_field_spec(
    state_cls_field: Field[Any],
    *,
    path: str,
) -> _StateFieldSpec | None:
    """Return the state capture specification stored on a dataclass field.

    Args:
        state_cls_field (Field[Any]): Dataclass field to inspect.
        path (str): Diagnostic path identifying the field.

    Returns:
        _StateFieldSpec | None: Stored specification, or ``None`` if the field
          has no state capture metadata.

    Raises:
        StateSchemaError: The field contains an unsupported state specification.
    """
    if _STATE_FIELD_SPEC_KEY not in state_cls_field.metadata:
        return None

    spec = state_cls_field.metadata[_STATE_FIELD_SPEC_KEY]

    if not isinstance(
        spec,
        (_QtPropertySpec, _QtGetterSpec, _QtObjectSpec, _QtCollectionSpec, _StateGroupSpec),
    ):
        msg = f"{path}: field has an invalid Qt state specification: {spec!r}"
        raise StateSchemaError(msg)

    return spec


# -----------------------------------------------------------------------------
def _extract_state_field_cls(
    field_annotation: object,
    *,
    state_field_path: str,
    spec_name: str,
) -> type[Any]:
    """Validate and return a nested state dataclass type.

    Args:
        field_annotation (object): Resolved state field annotation.
        state_field_path (str): Diagnostic path identifying the field.
        spec_name (str): Name of the field helper requiring the dataclass type.

    Returns:
        type[Any]: Validated state dataclass type.

    Raises:
        StateSchemaError: The annotation is not a dataclass type.
    """
    if not _is_state_cls(field_annotation):
        msg = (
            f"{state_field_path}: {spec_name} requires a dataclass type, "
            f"but the field is annotated as {_format_type_for_error(field_annotation)}"
        )
        raise StateSchemaError(msg)

    return cast("type[Any]", field_annotation)


# -----------------------------------------------------------------------------
def _extract_collection_item_state_cls(
    field_annotation: object,
    *,
    state_field_path: str,
) -> type[Any]:
    """Extract the state type from a collection field annotation.

    Args:
        field_annotation (object): Resolved collection field annotation.
        state_field_path (str): Diagnostic path identifying the field.

    Returns:
        type[Any]: Dataclass type used to capture each collection item.

    Raises:
        StateSchemaError: The annotation is not ``tuple[StateType, ...]`` or its
          item type is not a dataclass type.
    """
    if get_origin(field_annotation) is not tuple:
        msg = (
            f"{state_field_path}: qt_collection() requires tuple[StateType, ...]"
            f"but the field is annotated as {_format_type_for_error(field_annotation)}"
        )
        raise StateSchemaError(msg)

    arguments = get_args(field_annotation)

    if not (len(arguments) == 2 and arguments[1] is Ellipsis):
        msg = (
            f"{state_field_path}: qt_collection() requires tuple[StateType, ...]"
            f"but the field is annotated as {_format_type_for_error(field_annotation)}"
        )
        raise StateSchemaError(msg)

    return _extract_state_field_cls(
        arguments[0],
        state_field_path=state_field_path,
        spec_name="qt_collection()",
    )


# -----------------------------------------------------------------------------
def _is_value_compatible_with_annotation(
    runtime_value: object,
    declared_annotation: object,
) -> bool:
    """Check a runtime value against a supported type annotation.

    Built-in scalar annotations require an exact runtime type. Unions, literals,
    and concrete classes are checked according to their runtime semantics.
    Unsupported annotation forms are treated as compatible.

    Args:
        runtime_value (object): Value to check.
        declared_annotation (object): Annotation against which to check the value.

    Returns:
        bool: Whether the value is compatible with the annotation.
    """
    if declared_annotation is Any:
        return True

    origin = get_origin(declared_annotation)
    arguments = get_args(declared_annotation)

    if origin in (Union, UnionType):
        return any(
            _is_value_compatible_with_annotation(runtime_value, argument) for argument in arguments
        )

    if origin is Literal:
        return runtime_value in arguments

    runtime_type = origin or declared_annotation
    if runtime_type in {
        bool,
        int,
        float,
        complex,
        str,
        bytes,
        NoneType,
    }:
        return type(runtime_value) is runtime_type

    if isinstance(runtime_type, type):
        return isinstance(runtime_value, runtime_type)

    return True


###############################################################################
### Diagnostic formatting
###############################################################################
# -----------------------------------------------------------------------------
def _format_qobject_for_error(obj: QObject) -> str:
    """Format a Qt object for a diagnostic message.

    Args:
        obj (QObject): Qt object to describe.

    Returns:
        str: Qt class name and object name.
    """
    return f"{obj.metaObject().className()}(objectName={obj.objectName()!r})"


# -----------------------------------------------------------------------------
def _format_type_for_error(annotation: object) -> str:
    """Format a type or annotation for a diagnostic message.

    Args:
        annotation (object): Type or annotation to format.

    Returns:
        str: Concise representation without the ``typing.`` prefix.
    """
    if isinstance(annotation, type):
        return annotation.__qualname__
    return str(annotation).replace("typing.", "")
