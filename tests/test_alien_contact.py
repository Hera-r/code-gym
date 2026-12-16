from datetime import datetime
from typing import Any

import pytest
from pydantic import ValidationError

from aliencontactlogs.alien_contact import AlienContact, ContactType

VALID_DATA: dict[str, Any] = {
    "contact_id": "AC_2024_001",
    "location": "Area 51, Nevada",
    "contact_type": ContactType.RADIO,
    "signal_strength": 5.5,
    "duration_minutes": 45,
    "witness_count": 5,
}


def make_contact(**overrides: Any) -> AlienContact:
    return AlienContact(**{**VALID_DATA, **overrides})


def assert_value_error(
    exc_info: pytest.ExceptionInfo[ValidationError], msg: str
) -> None:
    error = exc_info.value.errors()[0]
    assert error["type"] == "value_error"
    assert error["msg"] == f"Value error, {msg}"


def test_valid_contact_with_defaults() -> None:
    before = datetime.now()
    contact = make_contact()
    after = datetime.now()

    assert contact.contact_id == "AC_2024_001"
    assert contact.contact_type is ContactType.RADIO
    assert before <= contact.timestamp <= after
    assert contact.message_received is None
    assert contact.is_verified is False


def test_valid_contact_with_all_fields() -> None:
    timestamp = datetime(2024, 1, 15, 22, 30)

    contact = make_contact(
        timestamp=timestamp,
        message_received="Greetings from Zeta Reticuli",
        is_verified=True,
    )

    assert contact.timestamp == timestamp
    assert contact.message_received == "Greetings from Zeta Reticuli"
    assert contact.is_verified is True


def test_timestamp_default_is_computed_per_instance() -> None:
    first = make_contact()
    second = make_contact()

    assert first.timestamp <= second.timestamp
    assert first.timestamp is not second.timestamp


@pytest.mark.parametrize("value", ["radio", "visual", "physical", "telepathic"])
def test_contact_type_accepts_string_value(value: str) -> None:
    contact = make_contact(contact_type=value, is_verified=True)

    assert contact.contact_type is ContactType(value)


def test_unknown_contact_type_rejected() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(contact_type="smoke_signal")

    error = exc_info.value.errors()[0]
    assert error["type"] == "enum"
    assert error["loc"] == ("contact_type",)


@pytest.mark.parametrize(
    "field",
    [
        "contact_id",
        "location",
        "contact_type",
        "signal_strength",
        "duration_minutes",
        "witness_count",
    ],
)
def test_required_field_missing(field: str) -> None:
    data = {key: value for key, value in VALID_DATA.items() if key != field}

    with pytest.raises(ValidationError) as exc_info:
        AlienContact(**data)

    error = exc_info.value.errors()[0]
    assert error["type"] == "missing"
    assert error["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("contact_id", "AC_1"),
        ("contact_id", "AC" + "0" * 14),
        ("location", "AB"),
        ("location", "L" * 101),
        ("signal_strength", -0.1),
        ("signal_strength", 10.1),
        ("duration_minutes", 0),
        ("duration_minutes", 1441),
        ("witness_count", 0),
        ("witness_count", 101),
        ("message_received", "m" * 501),
    ],
)
def test_out_of_range_value_rejected(field: str, value: Any) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(**{field: value})

    assert exc_info.value.errors()[0]["loc"] == (field,)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("contact_id", "AC_01"),
        ("contact_id", "AC" + "0" * 13),
        ("location", "Mir"),
        ("location", "L" * 100),
        ("signal_strength", 0.0),
        ("signal_strength", 7.0),
        ("duration_minutes", 1),
        ("duration_minutes", 1440),
        ("witness_count", 1),
        ("witness_count", 100),
        ("message_received", "m" * 500),
    ],
)
def test_boundary_value_accepted(field: str, value: Any) -> None:
    contact = make_contact(**{field: value})

    assert getattr(contact, field) == value


@pytest.mark.parametrize("contact_id", ["XC_2024_001", "ac_2024_001", "_AC_2024"])
def test_contact_id_must_start_with_ac(contact_id: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(contact_id=contact_id)

    assert_value_error(exc_info, 'Contact ID must start with "AC"')


def test_unverified_physical_contact_rejected() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(contact_type=ContactType.PHYSICAL)

    assert_value_error(exc_info, "Physical contact reports must be verified")


def test_verified_physical_contact_accepted() -> None:
    contact = make_contact(contact_type=ContactType.PHYSICAL, is_verified=True)

    assert contact.contact_type is ContactType.PHYSICAL


@pytest.mark.parametrize("witness_count", [1, 2])
def test_telepathic_contact_with_few_witnesses_rejected(witness_count: int) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(contact_type=ContactType.TELEPATHIC, witness_count=witness_count)

    assert_value_error(exc_info, "Telepathic contact requires at least 3 witnesses")


def test_telepathic_contact_with_three_witnesses_accepted() -> None:
    contact = make_contact(contact_type=ContactType.TELEPATHIC, witness_count=3)

    assert contact.witness_count == 3


@pytest.mark.parametrize("message", [None, ""])
def test_strong_signal_without_message_rejected(message: str | None) -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(signal_strength=7.1, message_received=message)

    assert_value_error(
        exc_info, "Strong signals (> 7.0) must include a received message"
    )


def test_strong_signal_with_message_accepted() -> None:
    contact = make_contact(signal_strength=10.0, message_received="Hello Earth")

    assert contact.signal_strength == 10.0


def test_extra_field_forbidden() -> None:
    with pytest.raises(ValidationError) as exc_info:
        make_contact(witnes_count=4)

    error = exc_info.value.errors()[0]
    assert error["type"] == "extra_forbidden"
    assert error["loc"] == ("witnes_count",)


def test_contact_is_frozen() -> None:
    contact = make_contact()

    with pytest.raises(ValidationError) as exc_info:
        contact.witness_count = 3

    assert exc_info.value.errors()[0]["type"] == "frozen_instance"
    assert contact.witness_count == 5


def test_frozen_contact_is_hashable() -> None:
    timestamp = datetime(2024, 1, 15, 22, 30)

    assert hash(make_contact(timestamp=timestamp)) == hash(
        make_contact(timestamp=timestamp)
    )
