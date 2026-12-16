import numpy as np
import pytest

from examples.cloud_audit.panels import BANDS, CLOUDS, COORDS, GRAVITIES, Library


def mock_library():
    coordinates = tuple(
        reversed([(t, g, z, c) for g in GRAVITIES for c in CLOUDS for t, z in COORDS])
    )
    data = np.zeros((len(coordinates), len(BANDS)))
    data[:, :4] = coordinates
    return Library(data, coordinates, {})


def test_join_survives_scrambling_and_holds_out_gravity():
    lib = mock_library()
    assert lib.panel(1000, 2)[1, :4].tolist() == [900, 1000, 0, 2]
    assert lib.panel(100, 0)[-1, :4].tolist() == [2400, 100, 0.5, 0]
    for clouds, n in ((False, 9), (True, 54)):
        bank = lib.support(clouds)
        assert bank.shape == (16, n, 14)
        assert set(bank[:, :, 1].ravel()) == {31.6, 316, 3160}
        assert set(bank[5, :, 0]) == {1400}
    with pytest.raises(ValueError, match="duplicated"):
        Library(lib.magnitudes, lib.coordinates[1:] + lib.coordinates[-1:], {})
