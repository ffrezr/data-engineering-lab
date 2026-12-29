from solution import public_row


def test_nobody_goes_missing():
    finishers = [("Mumbai First Light 10K", 35, "Lena Kato", None)]
    published = [public_row(*finisher) for finisher in finishers]
    assert len(published) == len(finishers)


def test_the_pace_uses_the_distance_of_each_race():
    assert public_row("Casablanca Lighthouse Half", 118, "Kenji Morales", 4367)[-1] == "0:03:27"
    assert public_row("Mumbai First Light 10K", 11, "Priya Weber", 2352)[-1] == "0:03:55"
