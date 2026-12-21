"""Shared input and provenance rules for the two Second Look checks."""

from __future__ import annotations

import csv
import io
import re
from typing import Any

from starel import __version__
from starel.provenance import hash_bytes

LIMIT = 2 * 1024**2
SCHEMA = "starel.second-look/1"
KINDS = ("observation", "simulation", "check")


def rows(raw: bytes, columns: str) -> tuple[str, dict[str, list[list[str]]]]:
    if len(raw) > LIMIT:
        raise ValueError("CSV exceeds 2 MiB")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    expected = ("kind,case," + columns).split(",")
    cases: dict[str, list[list[str]]] = {}
    kind = ""
    try:
        if next(reader, []) != expected:
            raise ValueError("Expected header " + ",".join(expected))
        for n, row in enumerate(reader, 2):
            if not row:
                continue
            if n > 10001 or len(row) != len(expected):
                raise ValueError(f"Check field count and 10,000-row limit at row {n}")
            source, case, *values = row
            if source not in KINDS or (kind and kind != source):
                raise ValueError("Use one kind per file: observation, simulation or check")
            kind = source
            identifier(case)
            cases.setdefault(case, []).append(values)
    except csv.Error as error:
        raise ValueError(f"Malformed CSV at line {reader.line_num}") from error
    if not cases:
        raise ValueError("No records")
    return kind, cases


def identifier(value: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value):
        raise ValueError("Use short anonymous IDs, e.g. run-3 or v01")


def report(
    raw: bytes, track: str, kind: str, cases: dict[str, Any], **settings: float | str
) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "starel_version": __version__,
        "track": track,
        "kind": kind,
        "input_sha256": hash_bytes(raw),
        "settings": settings,
        "cases": cases,
    }
