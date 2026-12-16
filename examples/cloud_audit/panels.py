"""Coordinate joins for the fixed 14-band comparison."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from examples.evaluate_sonora_photometry import DEFAULT_CONFIG, DEFAULT_PREPARATION, load_inputs

from .bobcat import BANDS, COORDS, METALS, TEMPERATURES

Array = NDArray[np.float64]
CLOUDS = (0, 1, 2, 3, 4, 8)
GRAVITIES = (31.6, 100.0, 316.0, 1000.0, 3160.0)
SUPPORT = (31.6, 316.0, 3160.0)
LABELS = np.array([t for t, _ in COORDS], dtype=float)


@dataclass(frozen=True)
class Library:
    magnitudes: Array
    coordinates: tuple[tuple[int, float, float, int], ...]
    provenance: dict[str, str]

    def __post_init__(self):
        expected = {(t, g, z, c) for t, z in COORDS for g in GRAVITIES for c in CLOUDS}
        if len(self.coordinates) != len(expected) or set(self.coordinates) != expected:
            raise ValueError("Incomplete or duplicated atmosphere coordinates")
        if (
            self.magnitudes.shape != (len(expected), len(BANDS))
            or not np.isfinite(self.magnitudes).all()
        ):
            raise ValueError("Invalid 14-band magnitudes")

    def panel(self, g: float, cloud: int) -> Array:
        lookup = {key: i for i, key in enumerate(self.coordinates)}
        return self.magnitudes[[lookup[t, g, z, cloud] for t, z in COORDS]]

    def support(self, include_clouds: bool) -> Array:
        settings = CLOUDS if include_clouds else (0,)
        panels = [
            self.panel(g, c).reshape(len(TEMPERATURES), len(METALS), -1)
            for g in SUPPORT
            for c in settings
        ]
        return np.concatenate(panels, axis=1)


def load_library(dataset: Path) -> Library:
    data, _, hashes = load_inputs(dataset, DEFAULT_CONFIG, DEFAULT_PREPARATION)
    names = data["feature_names"].tolist()
    if any(names.count(b) != 1 for b in BANDS):
        raise ValueError("Missing or repeated photometric band")
    cols = [names.index(b) for b in BANDS]
    coords = tuple(
        (int(t), float(g), float(z), int(c))
        for t, g, z, c in zip(
            data["effective_temperature_k"],
            data["gravity_m_s2"],
            data["metallicity_dex"],
            data["fsed"],
            strict=True,
        )
    )
    return Library(data["magnitudes"][:, cols], coords, hashes)


def blend_magnitudes(primary: Array, secondary: Array, j_fraction: float = 0.25) -> Array:
    """Sum two objects in flux after fixing the secondary's fraction in J."""
    if not 0 < j_fraction < 1:
        raise ValueError("Secondary fraction must be strictly between zero and one")
    if primary.ndim != 2 or primary.shape != secondary.shape or primary.shape[1] != len(BANDS):
        raise ValueError("Expected equal 14-band matrices")
    if not np.isfinite(primary).all() or not np.isfinite(secondary).all():
        raise ValueError("Nonfinite magnitudes")
    idx = BANDS.index("J")
    delta = secondary - primary
    # Form log(F2/F1), then add F1. The grey normalization cancels.
    ratio = np.log(j_fraction / (1 - j_fraction)) - 0.4 * np.log(10) * (delta - delta[:, [idx]])
    return primary - 2.5 / np.log(10) * np.logaddexp(0.0, ratio)


def challenge_panels(lib: Library, bobcat: Array) -> dict[str, tuple[Array, NDArray[np.int64]]]:
    """Attach row indices to share draws across every version of a coordinate."""
    ids = np.arange(len(COORDS), dtype=np.int64)
    clear = lib.panel(1000, 0)
    if bobcat.shape != clear.shape or not np.isfinite(bobcat).all():
        raise ValueError("Invalid Bobcat test panel")
    panels = {"clear": (clear, ids), "bobcat": (bobcat, ids)}
    for setting in CLOUDS[1:]:
        panels[f"cloud_{setting}"] = (lib.panel(1000, setting), ids)
    warm = ids[LABELS >= 1200]
    cool = np.array([COORDS.index((COORDS[i][0] - 300, COORDS[i][1])) for i in warm])
    panels["blend"] = (blend_magnitudes(clear[warm], clear[cool]), warm)
    return panels
