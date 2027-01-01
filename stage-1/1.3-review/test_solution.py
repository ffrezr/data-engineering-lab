from solution import public_row


def test_nobody_goes_missing():
    row = public_row("Mumbai First Light 10K", 35, "Lena Kato", None)
    assert row == ["Mumbai First Light 10K", 35, "Lena Kato", "not finished", ""]


def test_the_pace_uses_the_distance_of_each_race():
    assert public_row("Berlin Linden Half", 118, "Kenji Morales", 4367)[-1] == "0:03:27"
    assert public_row("Mumbai First Light 10K", 11, "Priya Weber", 2352)[-1] == "0:03:55"
