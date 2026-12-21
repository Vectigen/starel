"""Bound event order without interpolating station logs or assuming identical clocks."""

from __future__ import annotations

import re
from typing import Any

from ._common import report, rows

_COLUMNS = "event,last_clear_ms,first_changed_ms,stamp,duration_ms,correction_ms,error_ms"
_EVENTS = ("fade", "drift")
# In half milliseconds, a midpoint is one duration after the exposure starts.
_START_SHIFT = {"start": 0, "mid": -1, "end": -2}


def _ms(text: str) -> int | None:
    if text == "":
        return None
    if not re.fullmatch(r"[+-]?[0-9]{1,12}", text):
        raise ValueError("Supply relative integer milliseconds (at most 12 digits)")
    return int(text)


def _window(fields: list[str]) -> tuple[int, int] | None:
    before, after, stamp, length, shift, bound = fields
    clear, changed, duration, correction, error = map(_ms, (before, after, length, shift, bound))
    if stamp and stamp not in _START_SHIFT:
        raise ValueError("Use start, mid or end for stamp")
    if (duration is not None and duration < 0) or (error is not None and error < 0):
        raise ValueError("Duration and timing error must be non-negative")
    if clear is not None and changed is not None and clear >= changed:
        raise ValueError("Last clear stamp must precede first changed stamp")
    if (
        clear is None
        or changed is None
        or not stamp
        or duration is None
        or correction is None
        or error is None
    ):
        return None
    offset = 2 * correction + _START_SHIFT[stamp] * duration
    return (2 * (clear - error) + offset, 2 * (changed + duration + error) + offset)


def _order(records: list[list[str]]) -> dict[str, Any]:
    windows = {}
    for event, *fields in records:
        if event not in _EVENTS or event in windows:
            raise ValueError("Use at most one fade and one drift row per case")
        windows[event] = _window(fields)

    complete = {event: windows.get(event) for event in _EVENTS}
    missing = [event for event, bounds in complete.items() if bounds is None]
    result: dict[str, Any] = {
        "decision": "unknown",
        "missing_or_incomplete": missing,
        "window_ms": {
            event: [x / 2 for x in bounds] if bounds is not None else None
            for event, bounds in complete.items()
        },
        "drift_minus_fade_ms": None,
    }
    fade, drift = windows.get("fade"), windows.get("drift")
    if fade is not None and drift is not None:
        low, high = drift[0] - fade[1], drift[1] - fade[0]
        result["drift_minus_fade_ms"] = [low / 2, high / 2]
        result["decision"] = "fade_first" if low > 0 else "drift_first" if high < 0 else "overlap"
    return result


def check_timing(raw: bytes) -> dict[str, Any]:
    """Bound the time of pointing drift minus the time of a power fade.

    Parameters
    ----------
    raw
        UTF-8 CSV bytes for matched events. Supply integration stamps relative
        to a common origin in integer milliseconds. Add the signed correction
        to convert each stream to the reference clock. A blank field represents
        an unknown quantity.

    Returns
    -------
    dict
        Windows and lag bounds in milliseconds. A zero endpoint leaves order
        unresolved. The bracket assumes the declared transitions correspond
        to the same episode. Time order alone cannot identify the cause.
    """
    kind, records = rows(raw, _COLUMNS)
    cases = {key: _order(value) for key, value in sorted(records.items())}
    return report(raw, "timing", kind, cases)
