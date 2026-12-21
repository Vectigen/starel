"""Print-friendly reports with no external resources, scripts or file paths."""

from __future__ import annotations

from html import escape
from importlib.resources import files
from typing import Any

_TITLES = {
    "positions": "Does the offset follow the sky?",
    "timing": "Which event came first?",
    "transfer": "Which predictions still work?",
}
_POSITION = {
    "sky": "Only the sky frame passes. Check for background sources and sky-aligned artifacts.",
    "detector": "Only the detector frame passes. Compare with an isolated reference star.",
    "both": "Both frames pass. Try a larger change in orientation.",
    "neither": "Neither frame passes. Check motion, calibration and the image model.",
    "unstable": "The preference depends on one block. Repeat at a different orientation.",
    "insufficient": "Fewer than three usable blocks. Repeated visits cannot replace a block.",
}
_TIMING = {
    "fade_first": "The fade preceded the pointing drift.",
    "drift_first": "The pointing drift preceded the fade.",
    "overlap": "The windows overlap or touch. The order is unresolved.",
    "unknown": "A timing bracket is incomplete. Preserve the gap.",
}


def _positions(case: dict[str, Any]) -> str:
    n = len(case["excluded_visits"])
    body = (
        f'<p class="result">{_POSITION[case["decision"]]}</p>'
        f'<p>Blocks {case["blocks"]} · Visits used {case["used_visits"]} · '
        f'Visits excluded {n} · Repeated rows {case["repeated_rows"]}</p>'
    )
    if case["blocks"] < 3:
        return body
    errors = case["held_out_mas"]
    body += (
        "<table><caption>Largest prediction errors in mas</caption><thead><tr>"
        "<th>Block</th><th>Sky</th><th>Detector</th><th>After deletion</th>"
        "</tr></thead><tbody>"
    )
    for block, row in case["without_block"].items():
        body += (
            f"<tr><th>{escape(block)}</th>"
            f'<td>{errors["sky"][block]:.5g}</td><td>{errors["detector"][block]:.5g}</td>'
            f'<td>{row["outcome"]}</td></tr>'
        )
    return body + "</tbody></table>"


def _timing(case: dict[str, Any]) -> str:
    body = f'<p class="result">{_TIMING[case["decision"]]}</p>'
    lag = case["drift_minus_fade_ms"]
    if lag is None:
        return (
            body + "<p>Missing or incomplete · " + ", ".join(case["missing_or_incomplete"]) + "</p>"
        )
    lo, hi = lag
    body += f"<p>Drift minus fade &nbsp; <b>[{lo:.15g}, {hi:.15g}] ms</b></p>"
    windows = case["window_ms"]
    origin = min(t[0] for t in windows.values())
    span = max(t[1] for t in windows.values()) - origin
    for name in ("fade", "drift"):
        left, right = windows[name]
        start, width = 100 * (left - origin) / span, 100 * (right - left) / span
        body += (
            f'<div class="window">{name.capitalize()}'
            f'<span aria-hidden="true"><i style="margin-left:{start:.10g}%;'
            f'width:{width:.10g}%"></i></span>'
            f"<b>[{left:.15g}, {right:.15g}] ms</b></div>"
        )
    return body


def _transfer(case: dict[str, Any]) -> str:
    totals = case["transitions"]
    order = ("covered", "missed", "rejected")
    body = (
        f'<p class="result">{case["retained"]:,} retained &nbsp; {case["lost"]:,} lost'
        f' &nbsp; {case["gained"]:,} gained</p>'
        f'<p>Successes changed from {case["first_successes"]:,} to '
        f'{case["second_successes"]:,} across {case["pairs"]:,} matched pairs. '
        f'Losses affected {case["states_with_loss"]:,} of {case["states"]:,} states.</p>'
        "<table><caption>Reference rows × destination columns</caption>"
        "<thead><tr><th>Outcome</th><th>Covered</th><th>Missed</th><th>Rejected</th>"
        "</tr></thead><tbody>"
    )
    for row in order:
        body += f"<tr><th>{row.capitalize()}</th>"
        for col in order:
            style = ' class="lost"' if row == "covered" and col != row else ""
            body += f"<td{style}>{totals[row][col]:,}</td>"
        body += "</tr>"
    return body + "</tbody></table>"


def render(result: dict[str, Any]) -> str:
    """Render a report built in this process. Only labels come from CSV text."""
    track = result["track"]
    settings = result["settings"]
    title = _TITLES[track]
    if track == "positions":
        limit = settings["tolerance_mas"]
        intro = (
            f"Hold out one block at a time. Every radial error must be ≤ {limit} mas. "
            "Tables show rounded errors. "
            "The last column repeats the entire comparison without that block. "
            "A frame preference alone cannot identify a companion."
        )
    elif track == "timing":
        intro = (
            "Positive lag means the fade came first. Bounds include integration time, "
            "sample gaps and clock uncertainty. Order alone cannot explain a fade."
        )
    else:
        intro = (
            f'{escape(settings["first"])} → {escape(settings["second"])}. '
            "A success requires an accepted interval containing the known value. "
            "Count rejection separately from an accepted interval that missed."
        )
    style = files(__package__).joinpath("report.css").read_text(encoding="utf-8")
    draw = {"positions": _positions, "timing": _timing, "transfer": _transfer}[track]
    sections = "".join(
        f"<section><h2>{escape(key)}</h2>{draw(case)}</section>"
        for key, case in result["cases"].items()
    )
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | STAREL</title><style>{style}</style>
<main>
<header><strong>STAREL &nbsp; / &nbsp; Second Look</strong><span>{result["kind"]}</span></header>
<h1>{title}</h1><p class="intro">{intro}</p>
{sections}
<footer>STAREL {result["starel_version"]} · {result["schema"]} · Input SHA-256
<code>{result["input_sha256"]}</code>
Keep this report with the input and settings. Review permissions before sharing.</footer>
</main></html>"""
