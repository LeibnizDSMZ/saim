from saim.taxon_name.private.container import LpsnOrgC
from saim.taxon_name.private.lpsn import _filter_candidates


def _org(
    lpsn_id: int,
    correct_id: int | None,
    legitimate: bool | None = None,
    name: str = "Gordonia amarae",
) -> LpsnOrgC:
    return LpsnOrgC(
        id=lpsn_id,
        full_name=name,
        category="species",
        lpsn_correct_name_id=correct_id,
        is_legitimate=legitimate,
    )


def test_filter_candidates_prefers_legitimate_name() -> None:
    result = _filter_candidates([_org(7149, 776579, False), _org(776579, 776579, True)])
    assert [con.id for con in result] == [776579]


def test_filter_candidates_keeps_legitimate_name_if_seen_first() -> None:
    result = _filter_candidates([_org(776579, 776579, True), _org(7149, 776579, False)])
    assert [con.id for con in result] == [776579]


def test_filter_candidates_dedupes_synonyms_with_same_correct_name() -> None:
    result = _filter_candidates([_org(1, 10, False), _org(2, 10, False)])
    assert [con.id for con in result] == [1]


def test_filter_candidates_does_not_use_correct_id_as_result() -> None:
    result = _filter_candidates([_org(1, 99, True), _org(2, 99, False)])
    assert [con.id for con in result] == [1]


def test_filter_candidates_keeps_different_correct_names() -> None:
    result = _filter_candidates([_org(1, 10), _org(2, 20)])
    assert [con.id for con in result] == [1, 2]


def test_filter_candidates_keeps_exact_different_names() -> None:
    result = _filter_candidates(
        [_org(1, 10, name="Gordonia amarae"), _org(2, 10, name="Gordonia terrae")]
    )
    assert [con.id for con in result] == [1, 2]
