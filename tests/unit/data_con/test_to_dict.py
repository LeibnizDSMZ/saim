from typing import Final

import pytest
from saim.shared.data_con.designation import CCNoId, CCNoIdM, ccno_id_to_dict
from saim.shared.data_con.deposit import DCDSrc, Deposit, DepositCCNo, DepositStatus
from saim.shared.data_con.plugins.dep_iso import Deposition, Isolation, Registration
from saim.shared.data_con.plugins.location import Location
from saim.shared.data_con.plugins.person import PersonInfo
from saim.shared.data_con.plugins.sample import Sample
from saim.shared.data_con.strain import StrainCCNo
from saim.shared.data_con.taxon import DomainE

ORCID: Final[str] = "0000-0000-0000-0000"


def _person(name: str = "Jane Doe") -> PersonInfo:
    return PersonInfo(name=name, orcid=ORCID)


def _registration() -> Registration:
    return Registration(submitter=_person(), supervisor=_person("John Doe"))


def _deposit() -> Deposit:
    return Deposit(
        depositId=5,
        designation="DSM 123",
        domain=DomainE.bac,
        registration=_registration(),
        sample=Sample(source="soil sample", date="2020-01-02"),
    )


def _deposit_ccno() -> DepositCCNo:
    return DepositCCNo(
        typeStrain=True,
        acronym="DSM",
        collectionId=1,
        ccno="DSM 123",
        id=CCNoIdM(full="123", core="123"),
        source=DCDSrc.db_e,
        domain=DomainE.bac,
        status=DepositStatus.ava,
    )


class TestDepositDict:
    def test_to_dict_main_keeps_aliased_fields(self) -> None:
        # regression: include must use field names, aliases dumped empty dict
        res = _deposit().to_dict(None, False)
        assert res["depositId"] == 5
        assert "taxonName" in res

    def test_to_dict_trimmed(self) -> None:
        res = _deposit().to_dict(None, True)
        assert res["depositId"] == 5
        assert res["designation"] == "DSM 123"
        assert res["domain"] == DomainE.bac.value
        assert "taxonName" not in res
        assert res["registration"]["submitter"]["name"] == "Jane Doe"

    def test_to_json(self) -> None:
        res = _deposit().to_json()
        assert '"depositId": 5' in res
        assert '"designation": "DSM 123"' in res

    def test_to_dict_min(self) -> None:
        res = _deposit_ccno().to_dict_min()
        assert res["acronym"] == "DSM"
        assert res["collectionId"] == 1
        assert res["ccno"] == "DSM 123"
        assert res["typeStrain"] is True
        assert res["source"] == DCDSrc.db_e
        assert res["status"] == DepositStatus.ava
        assert res["id"] == {"full": "123", "core": "123"}

    def test_to_dict_full(self) -> None:
        res = _deposit_ccno().to_dict(None, None, False)
        assert res["acronym"] == "DSM"
        assert res["ccno"] == "DSM 123"
        assert res["typeStrain"] is True
        assert res["domain"] == DomainE.bac
        assert res["id"] == {"full": "123", "core": "123", "pre": None, "suf": None}
        assert "url" in res


class TestStrainCCNoDict:
    def test_to_dict_dedup_and_alias(self) -> None:
        strain = StrainCCNo(
            relation=["DSM 123", "DSM 123", "ATCC 1"],
            strainId=5,
        )
        assert strain.to_dict() == {
            "strainId": 5,
            "relation": ["DSM 123", "ATCC 1"],
        }

    def test_to_dict_no_strain_id(self) -> None:
        strain = StrainCCNo(relation=["DSM 123"])
        assert strain.to_dict() == {"relation": ["DSM 123"]}


class TestSampleDict:
    def test_to_dict(self) -> None:
        sample = Sample(source="soil sample", date="2020-01-02")
        assert sample.to_dict() == {
            "source": "Soil sample",
            "date": "2020-01-02",
        }

    def test_to_dict_location_kept_untrimmed(self) -> None:
        sample = Sample(source="soil sample", date="2020-01-02")
        assert set(sample.to_dict(False)["location"]) == {
            "code",
            "country",
            "longitude",
            "latitude",
            "place",
        }


class TestLocationDict:
    def test_to_dict_aliases_and_place_cleanup(self) -> None:
        loc = Location(
            code="CH",
            country="Switzerland",
            place=["Zurich", "Zurich, Bern"],
            longitude="8.5",
            latitude="47.3",
        )
        assert loc.to_dict() == {
            "code": "CH",
            "country": "Switzerland",
            "longitude": "8.5",
            "latitude": "47.3",
            "place": ["Zurich", "Bern"],
        }


class TestPersonInfoDict:
    def test_to_dict_trims_empty(self) -> None:
        assert _person().to_dict() == {"name": "Jane Doe", "orcid": ORCID}

    def test_to_dict_people_dedup(self) -> None:
        people = [_person(), _person(), _person("John Doe")]
        res = PersonInfo.to_dict_people(people)
        assert res == [
            {"name": "Jane Doe", "orcid": ORCID},
            {"name": "John Doe", "orcid": ORCID},
        ]


class TestDepIsoDict:
    def test_isolation(self) -> None:
        iso = Isolation(isolator=[_person()], year=1999)
        assert iso.to_dict() == {
            "year": 1999,
            "isolator": [{"name": "Jane Doe", "orcid": ORCID}],
        }

    def test_deposition(self) -> None:
        dep = Deposition(depositor=[_person()], year=1999)
        assert dep.to_dict() == {
            "year": 1999,
            "depositor": [{"name": "Jane Doe", "orcid": ORCID}],
        }

    def test_registration(self) -> None:
        res = _registration().to_dict()
        assert res == {
            "submitter": {"name": "Jane Doe", "orcid": ORCID},
            "supervisor": {"name": "John Doe", "orcid": ORCID},
        }


class TestCCNoIdMDict:
    def test_to_dict_trim(self) -> None:
        ccno = CCNoIdM(full="DSM 123", core="123", pre="DSM")
        assert ccno_id_to_dict(ccno) == {"full": "DSM 123", "core": "123", "pre": "DSM"}

    def test_to_dict_untrimmed_keeps_none(self) -> None:
        ccno = CCNoIdM(full="DSM 123", core="123", pre="DSM")
        assert ccno_id_to_dict(ccno, False)["suf"] is None

    def test_to_dict_empty(self) -> None:
        assert ccno_id_to_dict(CCNoId()) == {}


@pytest.mark.parametrize(
    "model",
    [
        _deposit(),
        _deposit_ccno(),
        StrainCCNo(relation=["DSM 123"]),
        Sample(source="soil sample", date="2020-01-02"),
        Location(country="Switzerland", place=["Zurich"]),
        _person(),
        CCNoIdM(full="DSM 123", core="123"),
        Isolation(year=1999),
        Deposition(year=1999),
        _registration(),
    ],
    ids=[
        "deposit",
        "deposit-ccno",
        "strain",
        "sample",
        "location",
        "person",
        "ccno-id",
        "isolation",
        "deposition",
        "registration",
    ],
)
def test_to_dict_returns_dict(
    model: Deposit
    | DepositCCNo
    | StrainCCNo
    | Sample
    | Location
    | PersonInfo
    | CCNoIdM
    | Isolation
    | Deposition
    | Registration,
) -> None:
    assert isinstance(model.to_dict(), dict)
