from datetime import datetime
from typing import Any

import pytest
from pydantic import ValidationError

from spacecrewmanagement.space_crew import CrewMember, Rank, SpaceMission

VALID_MEMBER: dict[str, Any] = {
    "member_id": "CM001",
    "name": "Sarah Connor",
    "rank": Rank.COMMANDER,
    "age": 45,
    "specialization": "Mission Command",
    "years_experience": 20,
}


def make_member(**overrides: Any) -> CrewMember:
    return CrewMember(**{**VALID_MEMBER, **overrides})


def make_rookie(**overrides: Any) -> CrewMember:
    data: dict[str, Any] = {
        "member_id": "CM099",
        "rank": Rank.CADET,
        "age": 22,
        "years_experience": 1,
    }
    return make_member(**{**data, **overrides})


VALID_MISSION: dict[str, Any] = {
    "mission_id": "M2024_MARS",
    "mission_name": "Mars Colony Establishment",
    "destination": "Mars",
    "duration_days": 900,
    "crew": [make_member(), make_rookie()],
    "budget_millions": 2500.0,
}


def make_mission(**overrides: Any) -> SpaceMission:
    return SpaceMission(**{**VALID_MISSION, **overrides})


def assert_value_error(
    exc_info: pytest.ExceptionInfo[ValidationError], msg: str
) -> None:
    error = exc_info.value.errors()[0]
    assert error["type"] == "value_error"
    assert error["msg"] == f"Value error, {msg}"


# Rank


def test_rank_values() -> None:
    assert [rank.value for rank in Rank] == [
        "cadet",
        "officer",
        "lieutenant",
        "captain",
        "commander",
    ]


# CrewMember


def test_valid_member_with_defaults() -> None:
    member = make_member()

    assert member.member_id == "CM001"
    assert member.rank is Rank.COMMANDER
    assert member.is_active is True


def test_inactive_member_accepted() -> None:
    assert make_member(is_active=False).is_active is False


@pytest.mark.parametrize("value", [rank.value for rank in Rank])
def test_member_rank_accepts_string_value(value: str) -> None:
    assert make_member(rank=value).rank is Rank(value)


def test_unknown_rank_rejected() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_member(rank="admiral")

    error = exc_info.value.errors()[0]
    assert error["type"] == "enum"
    assert error["loc"] == ("rank",)


@pytest.mark.parametrize(
    "field",
    ["member_id", "name", "rank", "age", "specialization", "years_experience"],
)
def test_member_required_field_missing(field: str) -> None:
    data = {key: value for key, value in VALID_MEMBER.items() if key != field}

    with pytest.raises(ValidationError) as exc_info:
        CrewMember(**data)

    error = exc_info.value.errors()[0]
    assert error["type"] == "missing"
    assert error["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("member_id", "CM"),
        ("member_id", "C" * 11),
        ("name", "S"),
        ("name", "S" * 51),
        ("age", 17),
        ("age", 51),
        ("specialization", "AB"),
        ("specialization", "S" * 31),
        ("years_experience", -1),
        ("years_experience", 51),
    ],
)
def test_member_out_of_range_value_rejected(field: str, value: Any) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_member(**{field: value})

    assert exc_info.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("member_id", "CM1"),
        ("member_id", "C" * 10),
        ("name", "Al"),
        ("name", "S" * 50),
        ("age", 18),
        ("age", 50),
        ("specialization", "Doc"),
        ("specialization", "S" * 30),
        ("years_experience", 0),
        ("years_experience", 50),
    ],
)
def test_member_boundary_value_accepted(field: str, value: Any) -> None:
    member = make_member(**{field: value})

    assert getattr(member, field) == value


def test_member_extra_field_forbidden() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_member(salary=1000)

    error = exc_info.value.errors()[0]
    assert error["type"] == "extra_forbidden"
    assert error["loc"] == ("salary",)


def test_member_is_frozen() -> None:
    member = make_member()

    with pytest.raises(ValidationError) as exc_info:
        member.age = 30

    assert exc_info.value.errors()[0]["type"] == "frozen_instance"
    assert member.age == 45


def test_frozen_member_is_hashable() -> None:
    assert hash(make_member()) == hash(make_member())


# SpaceMission


def test_valid_mission_with_defaults() -> None:
    before = datetime.now()
    mission = make_mission()
    after = datetime.now()

    assert mission.mission_id == "M2024_MARS"
    assert before <= mission.launch_date <= after
    assert mission.mission_status == "planned"
    assert len(mission.crew) == 2


def test_valid_mission_with_all_fields() -> None:
    launch_date = datetime(2030, 7, 1, 9, 0)

    mission = make_mission(launch_date=launch_date, mission_status="active")

    assert mission.launch_date == launch_date
    assert mission.mission_status == "active"


def test_launch_date_default_is_computed_per_instance() -> None:
    first = make_mission()
    second = make_mission()

    assert first.launch_date <= second.launch_date
    assert first.launch_date is not second.launch_date


def test_crew_accepts_dicts() -> None:
    mission = make_mission(crew=[VALID_MEMBER])

    assert mission.crew == [make_member()]


@pytest.mark.parametrize(
    "field",
    [
        "mission_id",
        "mission_name",
        "destination",
        "duration_days",
        "crew",
        "budget_millions",
    ],
)
def test_mission_required_field_missing(field: str) -> None:
    data = {key: value for key, value in VALID_MISSION.items() if key != field}

    with pytest.raises(ValidationError) as exc_info:
        SpaceMission(**data)

    error = exc_info.value.errors()[0]
    assert error["type"] == "missing"
    assert error["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("mission_id", "M123"),
        ("mission_id", "M" * 16),
        ("mission_name", "MC"),
        ("mission_name", "M" * 301),
        ("destination", "Io"),
        ("destination", "D" * 51),
        ("duration_days", 0),
        ("duration_days", 3651),
        ("crew", []),
        ("crew", [make_member()] * 13),
        ("budget_millions", 0.9),
        ("budget_millions", 10000.1),
    ],
)
def test_mission_out_of_range_value_rejected(field: str, value: Any) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_mission(**{field: value})

    assert exc_info.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("mission_id", "M1234"),
        ("mission_id", "M" * 15),
        ("mission_name", "Ares"),
        ("mission_name", "M" * 300),
        ("destination", "Mars"),
        ("destination", "D" * 50),
        ("duration_days", 1),
        ("duration_days", 3650),
        ("crew", [make_member()]),
        ("crew", [make_member()] * 12),
        ("budget_millions", 1.0),
        ("budget_millions", 10000.0),
    ],
)
def test_mission_boundary_value_accepted(field: str, value: Any) -> None:
    mission = make_mission(**{field: value})

    assert getattr(mission, field) == value


@pytest.mark.parametrize("mission_id", ["X2024_MARS", "m2024_mars", "_M2024"])
def test_mission_id_must_start_with_m(mission_id: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_mission(mission_id=mission_id)

    assert_value_error(exc_info, 'Mission ID must start with "M"')


@pytest.mark.parametrize("rank", [Rank.CADET, Rank.OFFICER, Rank.LIEUTENANT])
def test_crew_without_commander_or_captain_rejected(rank: Rank) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_mission(crew=[make_member(rank=rank)])

    assert_value_error(exc_info, "Must have at least one Commander or Captain")


@pytest.mark.parametrize("rank", [Rank.COMMANDER, Rank.CAPTAIN])
def test_crew_with_commander_or_captain_accepted(rank: Rank) -> None:
    mission = make_mission(crew=[make_rookie(), make_member(rank=rank)])

    assert mission.crew[1].rank is rank


def test_long_mission_with_few_experienced_rejected() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_mission(crew=[make_member(), make_rookie(), make_rookie()])

    assert_value_error(
        exc_info, "Long missions (> 365 days) need 50% experienced crew (5+ years)"
    )


def test_long_mission_with_half_experienced_accepted() -> None:
    mission = make_mission(crew=[make_member(), make_rookie()], duration_days=366)

    assert mission.duration_days == 366


def test_five_years_counts_as_experienced() -> None:
    crew = [make_member(), make_rookie(years_experience=5), make_rookie()]

    mission = make_mission(crew=crew)

    assert len(mission.crew) == 3


def test_one_year_mission_needs_no_experienced_crew() -> None:
    crew = [make_member(), make_rookie(), make_rookie()]

    mission = make_mission(crew=crew, duration_days=365)

    assert mission.duration_days == 365


def test_inactive_crew_member_rejected() -> None:
    crew = [make_member(), make_member(member_id="CM002", is_active=False)]

    with pytest.raises(ValidationError) as exc_info:
        make_mission(crew=crew)

    assert_value_error(exc_info, "All crew members must be active")


def test_mission_id_rule_checked_first() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_mission(mission_id="X2024_MARS", crew=[make_rookie(is_active=False)])

    assert_value_error(exc_info, 'Mission ID must start with "M"')


def test_mission_extra_field_forbidden() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_mission(captain_name="Kirk")

    error = exc_info.value.errors()[0]
    assert error["type"] == "extra_forbidden"
    assert error["loc"] == ("captain_name",)


def test_mission_is_frozen() -> None:
    mission = make_mission()

    with pytest.raises(ValidationError) as exc_info:
        mission.mission_status = "completed"

    assert exc_info.value.errors()[0]["type"] == "frozen_instance"
    assert mission.mission_status == "planned"
