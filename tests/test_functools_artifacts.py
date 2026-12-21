from functools import partial

import pytest

from ancientlibrary.functools_artifacts import (
    enchantment,
    memoized_fibonacci,
    partial_enchanter,
    spell_dispatcher,
    spell_reducer,
)

# spell_reducer


@pytest.mark.parametrize(
    ("operation", "expected"),
    [("add", 10), ("multiply", 24), ("max", 4), ("min", 1)],
)
def test_spell_reducer_supported_operations(operation: str, expected: int) -> None:
    assert spell_reducer([3, 1, 4, 2], operation) == expected


def test_spell_reducer_empty_list_returns_zero() -> None:
    assert spell_reducer([], "add") == 0


def test_spell_reducer_empty_list_with_unknown_operation_returns_zero() -> None:
    assert spell_reducer([], "pow") == 0


def test_spell_reducer_single_spell_returns_it() -> None:
    assert spell_reducer([7], "multiply") == 7


def test_spell_reducer_unknown_operation_raises() -> None:
    with pytest.raises(ValueError) as exc_info:
        spell_reducer([1, 2], "pow")
    assert str(exc_info.value) == "Unknown operation: 'pow'"


# partial_enchanter


def test_partial_enchanter_returns_three_versions() -> None:
    enchanters = partial_enchanter(enchantment)

    assert set(enchanters) == {"fire_enchant", "ice_enchant", "lightning_enchant"}


def test_partial_enchanter_versions_are_partials() -> None:
    for enchanter in partial_enchanter(enchantment).values():
        assert isinstance(enchanter, partial)


@pytest.mark.parametrize(
    ("name", "element"),
    [
        ("fire_enchant", "fire"),
        ("ice_enchant", "ice"),
        ("lightning_enchant", "lightning"),
    ],
)
def test_partial_enchanter_prefills_power_and_element(name: str, element: str) -> None:
    enchanter = partial_enchanter(enchantment)[name]

    assert enchanter(target="Dragon") == (
        f"Casting {element} enchantment (power 50) on Dragon."
    )


def test_partial_enchanter_uses_given_base_function() -> None:
    def custom(power: int, element: str, target: str) -> str:
        return f"{power}-{element}-{target}"

    assert partial_enchanter(custom)["ice_enchant"](target="Orc") == "50-ice-Orc"


# memoized_fibonacci


@pytest.mark.parametrize(
    ("n", "expected"),
    [(0, 0), (1, 1), (2, 1), (10, 55), (50, 12586269025)],
)
def test_memoized_fibonacci_values(n: int, expected: int) -> None:
    assert memoized_fibonacci(n) == expected


def test_memoized_fibonacci_uses_cache() -> None:
    memoized_fibonacci.cache_clear()
    memoized_fibonacci(30)
    hits_before = memoized_fibonacci.cache_info().hits

    memoized_fibonacci(30)

    assert memoized_fibonacci.cache_info().hits == hits_before + 1


# spell_dispatcher


def test_spell_dispatcher_returns_callable() -> None:
    assert callable(spell_dispatcher())


def test_spell_dispatcher_int_is_damage_spell() -> None:
    assert spell_dispatcher()(42) == "Damage spell cast! Deals 42 damage."


def test_spell_dispatcher_str_is_enchantment() -> None:
    assert spell_dispatcher()("shield") == "Enchantment 'shield' applied!"


def test_spell_dispatcher_list_is_multi_cast() -> None:
    assert spell_dispatcher()([1, "x"]) == (
        "Multi-cast triggered:\n"
        "- Damage spell cast! Deals 1 damage.\n"
        "- Enchantment 'x' applied!"
    )


def test_spell_dispatcher_empty_list() -> None:
    assert spell_dispatcher()([]) == "Multi-cast failed: empty spell list."


def test_spell_dispatcher_unknown_type() -> None:
    assert spell_dispatcher()(3.5) == "Unknown spell type (float): fizzles out."


def test_spell_dispatcher_unknown_type_inside_list() -> None:
    result = spell_dispatcher()([None])

    assert "Unknown spell type (NoneType): fizzles out." in result
