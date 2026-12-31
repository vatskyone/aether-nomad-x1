from concept import tough as t, upgrades as u


def test_harder_landing_without_metal_on_metal():
    now, new = t.drop(5.5, t.FULL, dt=1e-4, **t.GEAR_NEW), t.drop(5.5, u.NEW_FULL, dt=1e-4, **u.GEAR)
    assert now["bottoms"] and not new["bottoms"] and new["peak"] < 5.0


def test_large_flap_angles_brake_but_do_not_lift():
    a = {d: u.flap(d) for d in u.FLAP_CL}
    assert a[80]["stall"] > a[40]["stall"] and a[80]["climb"] < 0.6 * a[40]["climb"] and a[60]["slope"] > a[40]["slope"] + 2


def test_package_is_better_where_it_should_be():
    old, new = u.row(t.BASE, t.BASE_EMPTY), u.row(u.AIRCRAFT, u.EMPTY)
    assert new["stall"] < old["stall"] - 1.5 and new["run"] < old["run"] and new["ceiling"] > old["ceiling"] + 400 and new["nm"] > 500
    assert u.NEW_G * 940 / u.NEW_FULL > 1.2 * t.FULL_G
