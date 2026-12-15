from saim.designation.manager import AcronymManager

from cafi.constants.versions import CURRENT_VER


def test_singleton_not_reinitialized() -> None:
    first = AcronymManager(CURRENT_VER)
    first._ca_req["probe"] = ("a", "b", "c", "d", "e", "f")
    second = AcronymManager(CURRENT_VER)
    assert first is second
    assert "probe" in second._ca_req
