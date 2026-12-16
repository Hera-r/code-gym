from datetime import datetime, timedelta
from typing import Any

import pytest
from pydantic import ValidationError

from spacestationdata.space_station import SpaceStation

VALID_DATA: dict[str, Any] = {
    "station_id": "ISS01",
    "name": "International Space Station",
    "crew_size": 6,
    "power_level": 85.5,
    "oxygen_level": 92.3,
}


def make_station(**overrides: Any) -> SpaceStation:
    return SpaceStation(**{**VALID_DATA, **overrides})


def test_valid_station_with_defaults() -> None:
    station = make_station()

    assert station.station_id == "ISS01"
    assert station.crew_size == 6
    assert station.last_maintenance is None
    assert station.is_operational is True
    assert station.notes is None


def test_valid_station_with_all_fields() -> None:
    maintenance = datetime.now() - timedelta(days=3)

    station = make_station(
        last_maintenance=maintenance,
        is_operational=False,
        notes="Solar panel check",
    )

    assert station.last_maintenance == maintenance
    assert station.is_operational is False
    assert station.notes == "Solar panel check"


def test_creation_prints_message(capsys: pytest.CaptureFixture[str]) -> None:
    make_station()

    assert capsys.readouterr().out == "Valid station created:\n"


def test_invalid_station_prints_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(ValidationError):
        make_station(crew_size=0)

    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    "field",
    ["station_id", "name", "crew_size", "power_level", "oxygen_level"],
)
def test_required_field_missing(field: str) -> None:
    data = {key: value for key, value in VALID_DATA.items() if key != field}

    with pytest.raises(ValidationError) as exc_info:
        SpaceStation(**data)

    error = exc_info.value.errors()[0]
    assert error["type"] == "missing"
    assert error["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("station_id", "AB"),
        ("station_id", "A" * 11),
        ("name", ""),
        ("name", "N" * 51),
        ("crew_size", 0),
        ("crew_size", 21),
        ("power_level", -0.1),
        ("power_level", 100.1),
        ("oxygen_level", -0.1),
        ("oxygen_level", 100.1),
        ("notes", "x" * 201),
    ],
)
def test_out_of_range_value_rejected(field: str, value: Any) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_station(**{field: value})

    assert exc_info.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("station_id", "ABC"),
        ("station_id", "A" * 10),
        ("name", "N"),
        ("name", "N" * 50),
        ("crew_size", 1),
        ("crew_size", 20),
        ("power_level", 0.0),
        ("power_level", 100.0),
        ("oxygen_level", 0.0),
        ("oxygen_level", 100.0),
        ("notes", "x" * 200),
    ],
)
def test_boundary_value_accepted(field: str, value: Any) -> None:
    station = make_station(**{field: value})

    assert getattr(station, field) == value


def test_future_maintenance_rejected() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_station(last_maintenance=datetime.now() + timedelta(days=1))

    error = exc_info.value.errors()[0]
    assert error["type"] == "datetime_past"
    assert error["loc"] == ("last_maintenance",)


def test_extra_field_forbidden() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_station(crew_sise=4)

    error = exc_info.value.errors()[0]
    assert error["type"] == "extra_forbidden"
    assert error["loc"] == ("crew_sise",)


def test_station_is_frozen() -> None:
    station = make_station()

    with pytest.raises(ValidationError) as exc_info:
        station.crew_size = 3

    assert exc_info.value.errors()[0]["type"] == "frozen_instance"
    assert station.crew_size == 6


def test_frozen_station_is_hashable() -> None:
    assert hash(make_station()) == hash(make_station())
