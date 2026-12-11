import pytest

import creaturefactory
from creaturefactory import AquaFactory, CreatureFactory, FlameFactory
from creaturefactory.creature import Creature


def run_factory(factory: CreatureFactory) -> None:
    print("Testing factory")
    for creature in (factory.create_base(), factory.create_evolved()):
        print(creature.describe())
        print(creature.attack())


def run_battle(first: CreatureFactory, second: CreatureFactory) -> None:
    print("Testing battle")
    a, b = first.create_base(), second.create_base()
    print(a.describe())
    print("vs.")
    print(b.describe())
    print("fight!")
    print(a.attack())
    print(b.attack())


def test_package_hides_concrete_creatures() -> None:
    assert sorted(creaturefactory.__all__) == [
        "AggressiveStrategy",
        "AquaFactory",
        "BattleStrategy",
        "CreatureFactory",
        "DefensiveStrategy",
        "FlameFactory",
        "HealingCreatureFactory",
        "InvalidStrategyError",
        "NormalStrategy",
        "TransformCreatureFactory",
    ]
    for name in (
        "Flameling",
        "Pyrodon",
        "Aquabub",
        "Torragon",
        "Sproutling",
        "Bloomelle",
        "Shiftling",
        "Morphagon",
    ):
        assert not hasattr(creaturefactory, name)


def test_abstract_classes_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError):
        CreatureFactory()  # type: ignore[abstract]
    with pytest.raises(TypeError):
        Creature("x", "y")  # type: ignore[abstract]


def test_flame_factory(capsys: pytest.CaptureFixture[str]) -> None:
    run_factory(FlameFactory())
    assert capsys.readouterr().out.splitlines() == [
        "Testing factory",
        "Flameling is a Fire type Creature",
        "Flameling uses Ember!",
        "Pyrodon is a Fire/Flying type Creature",
        "Pyrodon uses Flamethrower!",
    ]


def test_aqua_factory(capsys: pytest.CaptureFixture[str]) -> None:
    run_factory(AquaFactory())
    assert capsys.readouterr().out.splitlines() == [
        "Testing factory",
        "Aquabub is a Water type Creature",
        "Aquabub uses Water Gun!",
        "Torragon is a Water type Creature",
        "Torragon uses Hydro Pump!",
    ]


def test_battle(capsys: pytest.CaptureFixture[str]) -> None:
    run_battle(FlameFactory(), AquaFactory())
    assert capsys.readouterr().out.splitlines() == [
        "Testing battle",
        "Flameling is a Fire type Creature",
        "vs.",
        "Aquabub is a Water type Creature",
        "fight!",
        "Flameling uses Ember!",
        "Aquabub uses Water Gun!",
    ]


def test_factories_create_creatures() -> None:
    for factory in (FlameFactory(), AquaFactory()):
        assert isinstance(factory.create_base(), Creature)
        assert isinstance(factory.create_evolved(), Creature)


def test_each_call_creates_a_new_creature() -> None:
    factory = FlameFactory()
    assert factory.create_base() is not factory.create_base()
