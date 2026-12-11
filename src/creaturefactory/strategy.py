from abc import ABC, abstractmethod

from .capability import HealCapability, TransformCapability
from .creature import Creature


class InvalidStrategyError(Exception):
    def __init__(self, strategy: "BattleStrategy", creature: Creature) -> None:
        super().__init__(
            f"Invalid Creature '{creature.name}' for this {strategy.name} strategy"
        )


class BattleStrategy(ABC):
    name = ""

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool: ...

    @abstractmethod
    def act(self, creature: Creature) -> list[str]: ...


class NormalStrategy(BattleStrategy):
    name = "normal"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, Creature)

    def act(self, creature: Creature) -> list[str]:
        if not self.is_valid(creature):
            raise InvalidStrategyError(self, creature)
        return [creature.attack()]


class AggressiveStrategy(BattleStrategy):
    name = "aggressive"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)

    def act(self, creature: Creature) -> list[str]:
        if not isinstance(creature, TransformCapability):
            raise InvalidStrategyError(self, creature)
        return [creature.transform(), creature.attack(), creature.revert()]


class DefensiveStrategy(BattleStrategy):
    name = "defensive"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, HealCapability)

    def act(self, creature: Creature) -> list[str]:
        if not isinstance(creature, HealCapability):
            raise InvalidStrategyError(self, creature)
        return [creature.attack(), creature.heal()]
