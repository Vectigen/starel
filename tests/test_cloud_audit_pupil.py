import numpy as np
import pytest

from examples.cloud_audit.pupil import response


def test_overlap_against_angular_quadrature():
    u, w = np.polynomial.legendre.leggauss(80)
    u = (u + 1) / 2
    weights = w * u * np.exp(-u * u)
    # Integral of u³ exp(-u²) / integral of u exp(-u²).
    moment = (np.e - 2) / (np.e - 1)
    angles = 2 * np.pi * np.arange(160) / 160
    r = np.linspace(0, 6, 47)
    phase = np.einsum("i,j,k->ijk", r, u, np.cos(angles)) / np.sqrt(moment)
    field = np.cos(phase).mean(axis=-1) @ weights / weights.sum()
    np.testing.assert_allclose(response(r * r), field**2, rtol=1e-10, atol=3e-14)
    assert response(np.array([1e-6]))[0] == pytest.approx(1 - 5e-7, abs=1e-12)
    with pytest.raises(ValueError):
        response(np.array([37.0]))
