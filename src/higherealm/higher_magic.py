from collections.abc import Callable


def spell(target: str, power: int) -> str:
    return f"A powerful spell strikes {target} with intensity level {power}!"


def heal(target: str, power: int) -> str:
    return f"Heal restores {target} for {power} HP"


def spell_combiner(
    spell1: Callable[..., object], spell2: Callable[..., object]
) -> Callable[..., tuple[object, object]]:
    return lambda *args, **kwargs: (spell1(*args, **kwargs), spell2(*args, **kwargs))


def power_amplifier(
    base_spell: Callable[[str, int], object], multiplier: int
) -> Callable[[str, int], object]:
    return lambda target, power: base_spell(target, power * multiplier)


def conditional_caster(
    condition: Callable[..., bool], spell: Callable[..., object]
) -> Callable[..., object]:
    return lambda *args, **kwargs: (
        spell(*args, **kwargs) if condition(*args, **kwargs) else "Spell fizzled"
    )


def spell_sequence(
    spells: list[Callable[..., object]],
) -> Callable[..., list[object]]:
    return lambda *args, **kwargs: [s(*args, **kwargs) for s in spells]
