"""Format discovered signal bindings for humans and machines."""

from __future__ import annotations

import json
from collections import defaultdict

from django_signalmap.discovery import ReceiverBinding


def format_bindings(bindings: list[ReceiverBinding], output_format: str = "text") -> str:
    if output_format == "json":
        return json.dumps([binding.as_dict() for binding in bindings], indent=2)
    return format_text(bindings)


def format_text(bindings: list[ReceiverBinding]) -> str:
    if not bindings:
        return "No live signal receivers found."

    grouped: dict[str, dict[str, list[ReceiverBinding]]] = defaultdict(lambda: defaultdict(list))
    for binding in bindings:
        grouped[binding.signal][binding.sender].append(binding)

    lines: list[str] = []
    for signal_name in grouped:
        lines.append(signal_name)
        for sender in grouped[signal_name]:
            lines.append(f"  sender: {sender}")
            for binding in grouped[signal_name][sender]:
                lines.append(f"    {_format_receiver(binding)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _format_receiver(binding: ReceiverBinding) -> str:
    location = binding.module
    if binding.path:
        location = binding.path
        if binding.line is not None:
            location = f"{location}:{binding.line}"
    extras = []
    if binding.is_async:
        extras.append("async")
    if binding.dispatch_uid:
        extras.append(f"dispatch_uid={binding.dispatch_uid}")
    suffix = f" ({', '.join(extras)})" if extras else ""
    return f"{binding.module}.{binding.receiver}  {location}{suffix}"
