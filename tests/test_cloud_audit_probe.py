from examples.cloud_audit.probe import ARCHIVE, N, comparison, load_trials


def test_probe_inputs_share_physical_states_and_noise_draws():
    rows = load_trials(ARCHIVE)
    left = rows["single_star", "single"]
    right = rows["blend", "mixture"]
    assert len(left) == len(right) == N
    for a, b in zip(left, right, strict=True):
        assert (a.temperature, a.metallicity, a.draw) == (b.temperature, b.metallicity, b.draw)
    assert comparison(left, left)["absolute_shift_k"] == 0
