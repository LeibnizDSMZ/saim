import pytest

from saim.shared.parse.geo import ch_lat, ch_long


@pytest.mark.parametrize("lat", ["0", "47.3", "-47.3", "90", "-90", "90.0", " 89.5 "])
def test_ch_lat_accepts_inside_range(lat: str) -> None:
    assert ch_lat(lat) == lat.strip()


@pytest.mark.parametrize("lat", ["90.1", "-90.1", "95.5", "-95.5", "100", "-180"])
def test_ch_lat_rejects_outside_range(lat: str) -> None:
    with pytest.raises(ValueError, match="Latitude malformed"):
        ch_lat(lat)


@pytest.mark.parametrize("long", ["0", "8.5", "-8.5", "180", "-180", "180.0"])
def test_ch_long_accepts_inside_range(long: str) -> None:
    assert ch_long(long) == long.strip()


@pytest.mark.parametrize("long", ["180.1", "-180.1", "200", "-200", "360"])
def test_ch_long_rejects_outside_range(long: str) -> None:
    with pytest.raises(ValueError, match="Longitude malformed"):
        ch_long(long)


@pytest.mark.parametrize("val", ["", "abc", "12,5", "1.2.3", "4e5", "--5", " "])
def test_ch_lat_rejects_malformed(val: str) -> None:
    with pytest.raises(ValueError, match="Latitude malformed"):
        ch_lat(val)
