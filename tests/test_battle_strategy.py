import pytest

from creaturefactory import (
    AggressiveStrategy,
    AquaFactory,
    BattleStrategy,
    CreatureFactory,
    DefensiveStrategy,
    FlameFactory,
    HealingCreatureFactory,
    InvalidStrategyError,
    NormalStrategy,
    TransformCreatureFactory,
)


def run_tournament(
    opponents: list[tuple[CreatureFactory, BattleStrategy]],
) -> list[str]:
    lines: list[str] = []
    for factory, strategy in opponents:
        creature = factory.create_base()
        lines.append(creature.describe())
        lines.extend(strategy.act(creature))
    return lines


def test_battle_strategy_is_abstract() -> None:
    with pytest.raises(TypeError):
        BattleStrategy()  # type: ignore[abstract]


def test_normal_strategy_is_valid_for_any_creature() -> None:
    strategy = NormalStrategy()
    for factory in (
        FlameFactory(),
        AquaFactory(),
        HealingCreatureFactory(),
        TransformCreatureFactory(),
    ):
        assert strategy.is_valid(factory.create_base())
        assert strategy.is_valid(factory.create_evolved())


def test_aggressive_strategy_is_valid_only_for_transform() -> None:
    strategy = AggressiveStrategy()
    assert strategy.is_valid(TransformCreatureFactory().create_base())
    assert strategy.is_valid(TransformCreatureFactory().create_evolved())
    assert not strategy.is_valid(FlameFactory().create_base())
    assert not strategy.is_valid(HealingCreatureFactory().create_base())


def test_defensive_strategy_is_valid_only_for_heal() -> None:
    strategy = DefensiveStrategy()
    assert strategy.is_valid(HealingCreatureFactory().create_base())
    assert strategy.is_valid(HealingCreatureFactory().create_evolved())
    assert not strategy.is_valid(AquaFactory().create_base())
    assert not strategy.is_valid(TransformCreatureFactory().create_base())


def test_normal_strategy_attacks() -> None:
    creature = FlameFactory().create_base()
    assert NormalStrategy().act(creature) == ["Flameling uses Ember!"]


def test_aggressive_strategy_transforms_attacks_and_reverts() -> None:
    creature = TransformCreatureFactory().create_base()
    assert AggressiveStrategy().act(creature) == [
        "Shiftling shifts into a sharper form!",
        "Shiftling performs a boosted strike!",
        "Shiftling returns to normal.",
    ]
    assert creature.transformed is False


def test_defensive_strategy_attacks_then_heals() -> None:
    creature = HealingCreatureFactory().create_evolved()
    assert DefensiveStrategy().act(creature) == [
        "Bloomelle uses Petal Dance!",
        "Bloomelle heals itself and others for a large amount",
    ]


def test_aggressive_strategy_rejects_invalid_creature() -> None:
    creature = FlameFactory().create_base()
    with pytest.raises(InvalidStrategyError) as exc_info:
        AggressiveStrategy().act(creature)
    assert (
        str(exc_info.value)
        == "Invalid Creature 'Flameling' for this aggressive strategy"
    )


def test_defensive_strategy_rejects_invalid_creature() -> None:
    creature = TransformCreatureFactory().create_base()
    with pytest.raises(InvalidStrategyError) as exc_info:
        DefensiveStrategy().act(creature)
    assert (
        str(exc_info.value)
        == "Invalid Creature 'Shiftling' for this defensive strategy"
    )


def test_tournament_uses_each_strategy() -> None:
    assert run_tournament(
        [
            (FlameFactory(), NormalStrategy()),
            (HealingCreatureFactory(), DefensiveStrategy()),
            (TransformCreatureFactory(), AggressiveStrategy()),
        ]
    ) == [
        "Flameling is a Fire type Creature",
        "Flameling uses Ember!",
        "Sproutling is a Grass type Creature",
        "Sproutling uses Vine Whip!",
        "Sproutling heals itself for a small amount",
        "Shiftling is a Normal type Creature",
        "Shiftling shifts into a sharper form!",
        "Shiftling performs a boosted strike!",
        "Shiftling returns to normal.",
    ]


def test_tournament_stops_on_invalid_combination() -> None:
    with pytest.raises(InvalidStrategyError):
        run_tournament(
            [
                (AquaFactory(), NormalStrategy()),
                (AquaFactory(), DefensiveStrategy()),
            ]
        )
