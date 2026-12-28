"""Discover live Django signal receivers without patching Django."""

from __future__ import annotations

import gc
import inspect
import sys
import weakref
from dataclasses import asdict, dataclass
from typing import Any, Iterable

from django.apps import apps
from django.dispatch import Signal

DJANGO_SIGNAL_MODULES = (
    "django.core.signals",
    "django.db.models.signals",
    "django.db.backends.signals",
    "django.contrib.auth.signals",
    "django.test.signals",
)

ANY_SENDER = "*"


@dataclass(frozen=True)
class ReceiverBinding:
    signal: str
    sender: str
    receiver: str
    module: str
    path: str | None
    line: int | None
    is_async: bool
    dispatch_uid: str | None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def discover_bindings(
    *,
    signal_filter: str | None = None,
    sender_filter: str | None = None,
    hide_django: bool = False,
) -> list[ReceiverBinding]:
    """Return live signal-to-receiver bindings for the current process."""
    signal_names = _collect_signal_names()
    sender_labels = _collect_sender_labels()
    bindings: list[ReceiverBinding] = []

    for signal in _iter_signals():
        signal_name = _signal_name(signal, signal_names)
        if signal_filter and signal_filter not in signal_name:
            continue

        for entry in list(signal.receivers):
            parsed = _parse_receiver_entry(entry)
            if parsed is None:
                continue
            receiver, sender_id, sender_ref, is_async, dispatch_uid = parsed
            sender_label = _sender_label(sender_id, sender_ref, sender_labels)
            if sender_filter and sender_filter not in sender_label:
                continue

            module, qualname, path, line = _receiver_location(receiver)
            if hide_django and module.startswith("django."):
                continue

            bindings.append(
                ReceiverBinding(
                    signal=signal_name,
                    sender=sender_label,
                    receiver=qualname,
                    module=module,
                    path=path,
                    line=line,
                    is_async=is_async,
                    dispatch_uid=dispatch_uid,
                )
            )

    bindings.sort(key=lambda item: (item.signal, item.sender, item.module, item.receiver))
    return bindings


def _iter_signals() -> Iterable[Signal]:
    seen: set[int] = set()
    for obj in gc.get_objects():
        if isinstance(obj, Signal):
            marker = id(obj)
            if marker not in seen:
                seen.add(marker)
                yield obj


def _collect_signal_names() -> dict[int, str]:
    names: dict[int, str] = {}
    for module_name in DJANGO_SIGNAL_MODULES:
        _collect_module_signals(module_name, names, short_name=True)

    for module_name, module in list(sys.modules.items()):
        if module is None or module_name.startswith("django."):
            continue
        _collect_module_signals(module_name, names, short_name=False, module=module)
    return names


def _collect_module_signals(
    module_name: str,
    names: dict[int, str],
    *,
    short_name: bool,
    module: Any | None = None,
) -> None:
    if module is None:
        module = sys.modules.get(module_name)
        if module is None:
            try:
                module = __import__(module_name, fromlist=["*"])
            except Exception:
                return
    try:
        members = vars(module).items()
    except Exception:
        return

    for attr, value in members:
        if attr.startswith("_") or not isinstance(value, Signal):
            continue
        label = attr if short_name else f"{module_name}.{attr}"
        names.setdefault(id(value), label)


def _signal_name(signal: Signal, names: dict[int, str]) -> str:
    discovered = names.get(id(signal))
    custom = getattr(signal, "name", None)
    if isinstance(custom, str) and custom.strip():
        return custom.strip()
    if discovered:
        return discovered
    return f"{signal.__class__.__name__}@{id(signal)}"


def _collect_sender_labels() -> dict[int, str]:
    labels: dict[int, str] = {id(None): ANY_SENDER}
    if apps.ready:
        for model in apps.get_models(include_auto_created=True, include_swapped=True):
            labels[id(model)] = f"{model.__module__}.{model.__name__}"
    return labels


def _parse_receiver_entry(
    entry: tuple[Any, ...],
) -> tuple[Any, Any, Any, bool, str | None] | None:
    if len(entry) < 2:
        return None

    lookup = entry[0]
    receiver_ref = entry[1]
    sender_ref = None
    is_async = False

    if len(entry) == 3:
        is_async = bool(entry[2])
    elif len(entry) >= 4:
        sender_ref = entry[2]
        is_async = bool(entry[3])

    receiver = _resolve_ref(receiver_ref)
    if receiver is None:
        return None

    sender_id = lookup[1] if isinstance(lookup, tuple) and len(lookup) == 2 else id(None)
    dispatch_uid = None
    if isinstance(lookup, tuple) and lookup and not isinstance(lookup[0], (int, tuple)):
        dispatch_uid = str(lookup[0])

    return receiver, sender_id, sender_ref, is_async, dispatch_uid


def _resolve_ref(value: Any) -> Any:
    if isinstance(value, weakref.ReferenceType):
        return value()
    return value


def _sender_label(sender_id: Any, sender_ref: Any, labels: dict[int, str]) -> str:
    if sender_id == id(None):
        return ANY_SENDER

    sender = _resolve_ref(sender_ref) if sender_ref is not None else None
    if sender is not None:
        return _object_label(sender)

    if isinstance(sender_id, int) and sender_id in labels:
        return labels[sender_id]

    resolved = _find_object_by_id(sender_id)
    if resolved is not None:
        return _object_label(resolved)
    return f"sender@{sender_id}"


def _find_object_by_id(sender_id: Any) -> Any:
    if not isinstance(sender_id, int):
        return None
    for obj in gc.get_objects():
        if id(obj) == sender_id:
            return obj
    return None


def _object_label(obj: Any) -> str:
    if inspect.isclass(obj):
        module = getattr(obj, "__module__", "")
        name = getattr(obj, "__qualname__", getattr(obj, "__name__", repr(obj)))
        return f"{module}.{name}" if module else name
    module = getattr(obj, "__module__", "")
    name = getattr(obj, "__qualname__", getattr(obj, "__name__", obj.__class__.__name__))
    return f"{module}.{name}" if module else str(name)


def _receiver_location(receiver: Any) -> tuple[str, str, str | None, int | None]:
    module = getattr(receiver, "__module__", "") or ""
    qualname = (
        getattr(receiver, "__qualname__", None)
        or getattr(receiver, "__name__", None)
        or repr(receiver)
    )
    path = None
    line = None
    try:
        path = inspect.getsourcefile(receiver) or inspect.getfile(receiver)
    except (TypeError, OSError):
        path = None
    try:
        line = inspect.getsourcelines(receiver)[1]
    except (TypeError, OSError):
        line = None
    return module, str(qualname), path, line
