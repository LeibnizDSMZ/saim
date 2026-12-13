from typing import Final

import pytest

from saim.shared.data_con.taxon import DomainE, DomainKnownL, GBIFRanksE
from saim.taxon_name.manager import (
    _cmp_key,
    _create_extra_names_domain,
    _fill_con,
)
from saim.taxon_name.private.container import DomainId, LpsnOrgC, NcbiTaxCon
from saim.taxon_name.private.lpsn import LpsnTaxReq
from saim.taxon_name.private.ncbi import NcbiTaxReq

_SPECIES_ID: Final[int] = 3
_GENUS_ID: Final[int] = 2
_DOMAIN_ID: Final[int] = 1


def _ncbi_con(domain_name: str = "Bacteria", /) -> NcbiTaxCon:
    return NcbiTaxCon(
        name={"Pseudomonas putida": {_SPECIES_ID}},
        id_2_name={
            _DOMAIN_ID: domain_name,
            _GENUS_ID: "Pseudomonas",
            _SPECIES_ID: "Pseudomonas putida",
        },
        eq_name={},
        synonyms={},
        type_str={},
        rank={_SPECIES_ID: GBIFRanksE.spe},
        domain={_SPECIES_ID: _DOMAIN_ID},
        kingdom={_SPECIES_ID: _DOMAIN_ID},
        genus={_SPECIES_ID: _GENUS_ID},
        species={_SPECIES_ID: _SPECIES_ID},
        map_ids={},
        rm_ids=set(),
    )


def _ncbi_req(con: NcbiTaxCon, /) -> NcbiTaxReq:
    req = object.__new__(NcbiTaxReq)
    req._NcbiTaxReq__con = con  # type: ignore[attr-defined]
    return req


def _lpsn_orgs() -> dict[int, list[LpsnOrgC]]:
    return {
        30: [LpsnOrgC(id=30, full_name="Bacteria", category="domain")],
        10: [
            LpsnOrgC(id=10, full_name="Pseudomonas", category="genus", lpsn_parent_id=30)
        ],
        20: [
            LpsnOrgC(
                id=20,
                full_name="Pseudomonas putida",
                category="species",
                lpsn_parent_id=10,
            )
        ],
    }


def _lpsn_req(monkeypatch: pytest.MonkeyPatch, /) -> LpsnTaxReq:
    orgs = _lpsn_orgs()
    monkeypatch.setattr(
        LpsnTaxReq,
        "_LpsnTaxReq__get_org_cache",
        lambda _self, lpsn_id: orgs.get(lpsn_id, []),
    )
    return object.__new__(LpsnTaxReq)


def test_ncbi_species_keeps_case() -> None:
    assert _ncbi_req(_ncbi_con()).get_species(_SPECIES_ID) == "Pseudomonas putida"


def test_ncbi_genus_keeps_case() -> None:
    assert _ncbi_req(_ncbi_con()).get_genus(_SPECIES_ID) == "Pseudomonas"


def test_ncbi_kingdom_keeps_case() -> None:
    assert _ncbi_req(_ncbi_con()).get_kingdom(_SPECIES_ID) == "Bacteria"


def test_ncbi_domain_stays_enum() -> None:
    assert _ncbi_req(_ncbi_con()).get_domain(_SPECIES_ID) == DomainE.bac


def test_ncbi_domain_is_case_insensitive() -> None:
    assert _ncbi_req(_ncbi_con("bAcTeRiA")).get_domain(_SPECIES_ID) == DomainE.bac


def test_ncbi_rank_stays_uppercase_enum() -> None:
    rank = _ncbi_req(_ncbi_con()).get_rank(_SPECIES_ID)
    assert rank == GBIFRanksE.spe
    assert rank.value.isupper()


def test_ncbi_domain_value_is_uppercase() -> None:
    domain = _ncbi_req(_ncbi_con()).get_domain(_SPECIES_ID)
    assert domain.value.isupper()


def test_ncbi_names_are_not_uppercased() -> None:
    req = _ncbi_req(_ncbi_con())
    assert not req.get_species(_SPECIES_ID).isupper()
    assert not req.get_genus(_SPECIES_ID).isupper()
    assert not req.get_kingdom(_SPECIES_ID).isupper()


def test_ncbi_unknown_id_returns_empty() -> None:
    req = _ncbi_req(_ncbi_con())
    assert req.get_species(9999) == ""
    assert req.get_genus(9999) == ""
    assert req.get_kingdom(9999) == ""
    assert req.get_domain(9999) == DomainE.unk


def test_lpsn_species_keeps_case(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _lpsn_req(monkeypatch).get_species(20) == "Pseudomonas putida"


def test_lpsn_genus_keeps_case(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _lpsn_req(monkeypatch).get_genus(20) == "Pseudomonas"


def test_lpsn_domain_stays_enum(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _lpsn_req(monkeypatch).get_domain(20) == DomainE.bac


def test_lpsn_rank_stays_uppercase_enum(monkeypatch: pytest.MonkeyPatch) -> None:
    rank = _lpsn_req(monkeypatch).get_rank(20)
    assert rank == GBIFRanksE.spe
    assert rank.value.isupper()


def test_lpsn_domain_value_is_uppercase(monkeypatch: pytest.MonkeyPatch) -> None:
    domain = _lpsn_req(monkeypatch).get_domain(20)
    assert domain == DomainE.bac
    assert domain.value.isupper()


def test_lpsn_names_are_not_uppercased(monkeypatch: pytest.MonkeyPatch) -> None:
    req = _lpsn_req(monkeypatch)
    assert not req.get_species(20).isupper()
    assert not req.get_genus(20).isupper()


def test_lpsn_unknown_id_returns_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    req = _lpsn_req(monkeypatch)
    assert req.get_species(9999) == ""
    assert req.get_genus(9999) == ""


def test_cmp_key_ignores_case() -> None:
    assert _cmp_key("Pseudomonas") == _cmp_key("PSEUDOMONAS")


def test_fill_con_collapses_mixed_case_keys() -> None:
    con: dict[str, set[str]] = {}
    results = [("Pseudomonas", "n1"), ("PSEUDOMONAS", "n2")]
    _fill_con(con, results, lambda c, v: c.add(v), lambda _k: set(), _cmp_key)
    assert list(con) == [_cmp_key("Pseudomonas")]
    assert con[_cmp_key("Pseudomonas")] == {"n1", "n2"}


def test_fill_con_keeps_first_seen_spelling() -> None:
    seen: list[str] = []
    results = [("Pseudomonas", "n1"), ("PSEUDOMONAS", "n2")]

    def create(key: str) -> str:
        seen.append(key)
        return key

    _fill_con({}, results, lambda _c, _v: None, create, _cmp_key)
    assert seen == ["Pseudomonas"]


def test_fill_con_keeps_enum_keys_exact() -> None:
    con: dict[DomainKnownL, DomainId] = {}
    results: list[tuple[DomainKnownL, int]] = [(DomainE.bac, 1), (DomainE.bac, 2)]
    _fill_con(
        con,
        results,
        lambda c, v: c.ncbi.add(v),
        lambda dom: DomainId(domain=dom),
    )
    assert list(con) == [DomainE.bac]
    assert con[DomainE.bac].ncbi == {1, 2}


def test_extra_domain_names_need_title_case_input() -> None:
    assert _create_extra_names_domain("Pseudomonas putida") == [
        "Pseudomonas putida",
        "Pseudomonas",
    ]
    assert _create_extra_names_domain("PSEUDOMONAS putida") == ["PSEUDOMONAS putida"]
