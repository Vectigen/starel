"""Keep selection, error and calibration paired on the underlying states."""

from collections import defaultdict
from statistics import fmean

from .experiment import ARMS, DRAWS, Decision


def metrics(rows: list[Decision]) -> dict:
    if not rows:
        raise ValueError("No decisions")
    n = len(rows)
    eligible = [x for x in rows if x.accepted]
    a = len(eligible)
    good = sum(x.covered for x in eligible)
    errors = [abs(x.estimate - x.temperature) for x in rows]
    return dict(
        n=n,
        accepted=a,
        accepted_covered=good,
        acceptance=a / n,
        conditional_coverage=good / a if a else None,
        joint_yield=good / n,
        accepted_miss_rate=(a - good) / n,
        mean_absolute_error_k=fmean(errors),
        average_width_k=fmean(x.upper - x.lower for x in rows),
        passes=bool(a / n >= 0.70 and good / a >= 0.85),
    )


def _group_by_state(rows):
    states = defaultdict(list)
    for x in rows:
        states[x.temperature, x.metallicity].append(x)
    return states


def paired(reference: list[Decision], trial: list[Decision]) -> list[dict]:
    def keys(xs):
        ids = {(x.temperature, x.metallicity, x.panel, x.draw) for x in xs}
        if len(ids) != len(xs):
            raise ValueError("Duplicate decision")
        return ids

    if keys(reference) != keys(trial):
        raise ValueError("Mismatched arm coordinates")
    left, right = map(_group_by_state, (reference, trial))
    result = []
    for t, z in sorted(left):
        a, b = metrics(left[t, z]), metrics(right[t, z])
        result.append(
            dict(
                temperature=t,
                metallicity=z,
                yield_change=b["joint_yield"] - a["joint_yield"],
                error_change_k=b["mean_absolute_error_k"] - a["mean_absolute_error_k"],
            )
        )
    return result


def summarize(rows: list[Decision]) -> tuple[dict, list[dict]]:
    buckets = defaultdict(list)
    for x in rows:
        buckets[x.panel, x.arm].append(x)
        if x.panel.startswith("cloud_"):
            buckets["cloudy", x.arm].append(x)
    panels = {}
    changes = []
    clear = {}
    for arm in ARMS:
        clear[arm] = [
            metrics([x for x in buckets["clear", arm] if x.draw == i])["passes"]
            for i in range(DRAWS)
        ]
    for name in sorted({name for name, _ in buckets}):
        report = {}
        for arm in ARMS:
            subset = buckets[name, arm]
            by_draw = defaultdict(list)
            for x in subset:
                by_draw[x.draw].append(x)
            passes = [metrics(by_draw[i])["passes"] for i in range(DRAWS)]
            report[arm] = dict(
                **metrics(subset),
                draws_passing=sum(passes),
                draws_also_passing_clear=sum(
                    a and b for a, b in zip(passes, clear[arm], strict=True)
                ),
            )
        delta = paired(*(buckets[name, arm] for arm in ARMS))
        for row in delta:
            changes.append(dict(panel=name, **row))
        base, other = [report[arm] for arm in ARMS]
        report["paired"] = dict(
            coordinates=len(delta),
            higher_yield=sum(d["yield_change"] > 0 for d in delta),
            lower_yield=sum(d["yield_change"] < 0 for d in delta),
            yield_change=other["joint_yield"] - base["joint_yield"],
            error_change_k=other["mean_absolute_error_k"] - base["mean_absolute_error_k"],
        )
        panels[name] = report
    return panels, changes
