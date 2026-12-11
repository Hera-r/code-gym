import pytest

from creaturefactory import (
    CreatureFactory,
    HealingCreatureFactory,
    TransformCreatureFactory,
)
from creaturefactory.capability import HealCapability, TransformCapability
from creaturefactory.creature import Creature


def test_capabilities_do_not_inherit_from_creature() -> None:
    assert not issubclass(HealCapability, Creature)
    assert not issubclass(TransformCapability, Creature)


def test_capabilities_are_abstract() -> None:
    with pytest.raises(TypeError):
        HealCapability()  # type: ignore[abstract]
    with pytest.raises(TypeError):
        TransformCapability()  # type: ignore[abstract]


def test_factories_inherit_from_creature_factory() -> None:
    assert isinstance(HealingCreatureFactory(), CreatureFactory)
    assert isinstance(TransformCreatureFactory(), CreatureFactory)


def test_healing_creatures_have_both_parents() -> None:
    factory = HealingCreatureFactory()
    for creature in (factory.create_base(), factory.create_evolved()):
        assert isinstance(creature, Creature)
        assert isinstance(creature, HealCapability)
        assert not isinstance(creature, TransformCapability)


def test_transform_creatures_have_both_parents() -> None:
    factory = TransformCreatureFactory()
    for creature in (factory.create_base(), factory.create_evolved()):
        assert isinstance(creature, Creature)
        assert isinstance(creature, TransformCapability)
        assert not isinstance(creature, HealCapability)


def test_sproutling() -> None:
    sproutling = HealingCreatureFactory().create_base()
    assert sproutling.describe() == "Sproutling is a Grass type Creature"
    assert sproutling.attack() == "Sproutling uses Vine Whip!"
    assert sproutling.heal() == "Sproutling heals itself for a small amount"


def test_bloomelle() -> None:
    bloomelle = HealingCreatureFactory().create_evolved()
    assert bloomelle.describe() == "Bloomelle is a Grass/Fairy type Creature"
    assert bloomelle.attack() == "Bloomelle uses Petal Dance!"
    assert bloomelle.heal() == "Bloomelle heals itself and others for a large amount"


def test_shiftling_transform_changes_attack() -> None:
    shiftling = TransformCreatureFactory().create_base()
    assert shiftling.describe() == "Shiftling is a Normal type Creature"
    assert shiftling.transformed is False
    assert shiftling.attack() == "Shiftling attacks normally."
    assert shiftling.transform() == "Shiftling shifts into a sharper form!"
    assert shiftling.transformed is True
    assert shiftling.attack() == "Shiftling performs a boosted strike!"
    assert shiftling.revert() == "Shiftling returns to normal."
    assert shiftling.transformed is False
    assert shiftling.attack() == "Shiftling attacks normally."


def test_morphagon_transform_changes_attack() -> None:
    morphagon = TransformCreatureFactory().create_evolved()
    assert morphagon.describe() == "Morphagon is a Normal/Dragon type Creature"
    assert morphagon.transformed is False
    assert morphagon.attack() == "Morphagon attacks normally."
    assert morphagon.transform() == "Morphagon morphs into a dragonic battle form!"
    assert morphagon.transformed is True
    assert morphagon.attack() == "Morphagon unleashes a devastating morph strike!"
    assert morphagon.revert() == "Morphagon stabilizes its form."
    assert morphagon.transformed is False
    assert morphagon.attack() == "Morphagon attacks normally."


def test_transform_state_is_per_creature() -> None:
    factory = TransformCreatureFactory()
    first, second = factory.create_base(), factory.create_base()
    first.transform()
    assert first.transformed is True
    assert second.transformed is False
