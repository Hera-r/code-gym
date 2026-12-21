import operator
from collections.abc import Callable
from functools import lru_cache, partial, reduce, singledispatch
from typing import Any


def spell_reducer(spells: list[int], operation: str) -> int:
    if not spells:
        return 0

    operations: dict[str, Callable[[int, int], int]] = {
        "add": operator.add,
        "multiply": operator.mul,
        "max": max,
        "min": min,
    }

    if operation not in operations:
        raise ValueError(f"Unknown operation: '{operation}'")

    return reduce(operations[operation], spells)


def enchantment(power: int, element: str, target: str) -> str:
    return f"Casting {element} enchantment (power {power}) on {target}."


def partial_enchanter(
    base_enchantment: Callable[..., str],
) -> dict[str, Callable[..., str]]:
    return {
        "fire_enchant": partial(base_enchantment, power=50, element="fire"),
        "ice_enchant": partial(base_enchantment, power=50, element="ice"),
        "lightning_enchant": partial(base_enchantment, power=50, element="lightning"),
    }


@lru_cache(maxsize=128)
def memoized_fibonacci(n: int) -> int:
    if n < 2:
        return n
    return memoized_fibonacci(n - 1) + memoized_fibonacci(n - 2)


def spell_dispatcher() -> Callable[[Any], str]:
    @singledispatch
    def cast_spell(spell: Any) -> str:
        return f"Unknown spell type ({type(spell).__name__}): fizzles out."

    @cast_spell.register
    def _(spell: int) -> str:
        return f"Damage spell cast! Deals {spell} damage."

    @cast_spell.register
    def _(spell: str) -> str:
        return f"Enchantment '{spell}' applied!"

    @cast_spell.register(list)
    def _(spell: list[Any]) -> str:
        if not spell:
            return "Multi-cast failed: empty spell list."
        results = [cast_spell(s) for s in spell]
        return "Multi-cast triggered:\n- " + "\n- ".join(results)

    return cast_spell
