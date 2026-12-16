from examples.cloud_audit.transfer import decision


def test_guard_requires_beating_widening_and_protects_singles():
    def row(mae, crps, yield_):
        return dict(mean_absolute_error_k=mae, crps_k=crps, joint_yield=yield_, passes=True)

    s = dict(single=row(20, 15, 0.75), mixture=row(25, 15, 0.73))
    b = dict(single=row(80, 60, 0.5), widen=row(80, 60, 0.74), mixture=row(40, 30, 0.75))
    data = {"single_star": s, "blend": b}
    assert all(decision(data).values())
    b["widen"]["joint_yield"] = 0.75
    assert not decision(data)["blend_beats_both_yields"]
    s["mixture"]["mean_absolute_error_k"] = 25.1
    assert not decision(data)["single_mae_budget"]
