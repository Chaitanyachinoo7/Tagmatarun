from api.utils.range import parse_range_header


def test_parse_range_start_end() -> None:
    r = parse_range_header("bytes=0-9", 100)
    assert r.start == 0
    assert r.end == 9
    assert r.length == 10


def test_parse_range_open_end() -> None:
    r = parse_range_header("bytes=10-", 100)
    assert r.start == 10
    assert r.end == 99


def test_parse_range_suffix() -> None:
    r = parse_range_header("bytes=-10", 100)
    assert r.start == 90
    assert r.end == 99


def test_parse_range_clamp_end() -> None:
    r = parse_range_header("bytes=95-200", 100)
    assert r.start == 95
    assert r.end == 99

