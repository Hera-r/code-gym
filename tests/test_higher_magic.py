from higherealm.higher_magic import (
    conditional_caster,
    heal,
    power_amplifier,
    spell,
    spell_combiner,
    spell_sequence,
)


def is_strong(target: str, power: int) -> bool:
    return power >= 10


def test_spell_combiner_returns_callable() -> None:
    assert callable(spell_combiner(spell, heal))


def test_spell_combiner_returns_tuple_of_both_results() -> None:
    combined = spell_combiner(spell, heal)

    assert combined("Dragon", 10) == (
        "A powerful spell strikes Dragon with intensity level 10!",
        "Heal restores Dragon for 10 HP",
    )


def test_spell_combiner_keeps_order() -> None:
    combined = spell_combiner(heal, spell)

    result = combined("Dragon", 5)

    assert result[0] == heal("Dragon", 5)
    assert result[1] == spell("Dragon", 5)


def test_spell_combiner_passes_keyword_arguments() -> None:
    combined = spell_combiner(spell, heal)

    assert combined(target="Orc", power=3) == (spell("Orc", 3), heal("Orc", 3))


def test_power_amplifier_returns_callable() -> None:
    assert callable(power_amplifier(spell, 3))


def test_power_amplifier_multiplies_power() -> None:
    mega_spell = power_amplifier(spell, 3)

    assert mega_spell("Dragon", 10) == spell("Dragon", 30)


def test_power_amplifier_with_multiplier_one() -> None:
    same_heal = power_amplifier(heal, 1)

    assert same_heal("Elf", 7) == heal("Elf", 7)


def test_power_amplifier_with_multiplier_zero() -> None:
    weak_spell = power_amplifier(spell, 0)

    assert weak_spell("Goblin", 50) == spell("Goblin", 0)


def test_power_amplifier_can_be_chained() -> None:
    ultra_spell = power_amplifier(power_amplifier(spell, 2), 5)

    assert ultra_spell("Dragon", 1) == spell("Dragon", 10)


def test_conditional_caster_returns_callable() -> None:
    assert callable(conditional_caster(is_strong, spell))


def test_conditional_caster_casts_when_condition_true() -> None:
    caster = conditional_caster(is_strong, spell)

    assert caster("Dragon", 15) == spell("Dragon", 15)


def test_conditional_caster_fizzles_when_condition_false() -> None:
    caster = conditional_caster(is_strong, spell)

    assert caster("Dragon", 5) == "Spell fizzled"


def test_conditional_caster_condition_receives_same_arguments() -> None:
    received: list[tuple[str, int]] = []

    def recording_condition(target: str, power: int) -> bool:
        received.append((target, power))
        return True

    caster = conditional_caster(recording_condition, heal)
    caster("Elf", 8)

    assert received == [("Elf", 8)]


def test_conditional_caster_does_not_cast_when_condition_false() -> None:
    casts: list[str] = []

    def recording_spell(target: str, power: int) -> str:
        casts.append(target)
        return "cast"

    caster = conditional_caster(is_strong, recording_spell)
    caster("Orc", 1)

    assert casts == []


def test_spell_sequence_returns_callable() -> None:
    assert callable(spell_sequence([spell, heal]))


def test_spell_sequence_returns_list_of_results_in_order() -> None:
    sequence = spell_sequence([spell, heal, spell])

    assert sequence("Dragon", 4) == [
        spell("Dragon", 4),
        heal("Dragon", 4),
        spell("Dragon", 4),
    ]


def test_spell_sequence_empty_list() -> None:
    sequence = spell_sequence([])

    assert sequence("Dragon", 4) == []


def test_spell_sequence_casts_in_order() -> None:
    order: list[str] = []

    def first(target: str, power: int) -> str:
        order.append("first")
        return "first"

    def second(target: str, power: int) -> str:
        order.append("second")
        return "second"

    spell_sequence([first, second])("Elf", 1)

    assert order == ["first", "second"]
