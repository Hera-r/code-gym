from typing import Any

import pytest

from lambdasanctum.lambda_spells import (
    artifact_sorter,
    mage_stats,
    power_filter,
    spell_transformer,
)


@pytest.fixture
def mages() -> list[dict[str, Any]]:
    return [
        {"name": "Alex", "power": 10, "element": "fire"},
        {"name": "Jordan", "power": 25, "element": "ice"},
        {"name": "Riley", "power": 7, "element": "earth"},
    ]


def test_artifact_sorter_orders_by_power_descending() -> None:
    artifacts = [
        {"name": "Crystal Orb", "power": 85},
        {"name": "Fire Staff", "power": 92},
        {"name": "Wind Cloak", "power": 64},
    ]

    result = artifact_sorter(artifacts)

    assert [a["power"] for a in result] == [92, 85, 64]


def test_artifact_sorter_does_not_mutate_input() -> None:
    artifacts = [{"name": "A", "power": 1}, {"name": "B", "power": 2}]
    original = list(artifacts)

    artifact_sorter(artifacts)

    assert artifacts == original


def test_artifact_sorter_empty() -> None:
    assert artifact_sorter([]) == []


def test_power_filter_keeps_mages_at_or_above_threshold(
    mages: list[dict[str, Any]],
) -> None:
    result = power_filter(mages, 10)

    assert [m["name"] for m in result] == ["Alex", "Jordan"]


def test_power_filter_no_match(mages: list[dict[str, Any]]) -> None:
    assert power_filter(mages, 100) == []


def test_spell_transformer_wraps_with_stars() -> None:
    assert spell_transformer(["fireball", "heal"]) == ["*fireball*", "*heal*"]


def test_spell_transformer_empty() -> None:
    assert spell_transformer([]) == []


def test_mage_stats(mages: list[dict[str, Any]]) -> None:
    assert mage_stats(mages) == {
        "max_power": 25,
        "min_power": 7,
        "avg_power": 14.0,
    }


def test_mage_stats_rounds_average_to_two_decimals() -> None:
    mages = [{"power": 1}, {"power": 1}, {"power": 2}]

    assert mage_stats(mages)["avg_power"] == 1.33


def test_mage_stats_single_mage() -> None:
    assert mage_stats([{"power": 42}]) == {
        "max_power": 42,
        "min_power": 42,
        "avg_power": 42,
    }


def test_mage_stats_empty_raises() -> None:
    with pytest.raises(ValueError):
        mage_stats([])
