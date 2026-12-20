from memorydepths.scope_mysteries import (
    enchantment_factory,
    mage_counter,
    memory_vault,
    spell_accumulator,
)


def test_mage_counter_returns_callable() -> None:
    assert callable(mage_counter())


def test_mage_counter_starts_at_one() -> None:
    counter = mage_counter()

    assert counter() == 1


def test_mage_counter_persists_between_calls() -> None:
    counter = mage_counter()

    assert [counter() for _ in range(3)] == [1, 2, 3]


def test_mage_counters_are_independent() -> None:
    counter_a = mage_counter()
    counter_b = mage_counter()

    counter_a()
    counter_a()

    assert counter_a() == 3
    assert counter_b() == 1


def test_spell_accumulator_returns_callable() -> None:
    assert callable(spell_accumulator(10))


def test_spell_accumulator_adds_to_initial_power() -> None:
    accumulator = spell_accumulator(10)

    assert accumulator(5) == 15


def test_spell_accumulator_accumulates_over_time() -> None:
    accumulator = spell_accumulator(100)

    assert accumulator(20) == 120
    assert accumulator(30) == 150
    assert accumulator(-50) == 100


def test_spell_accumulators_are_independent() -> None:
    first = spell_accumulator(0)
    second = spell_accumulator(0)

    first(10)

    assert second(1) == 1


def test_enchantment_factory_returns_callable() -> None:
    assert callable(enchantment_factory("Flaming"))


def test_enchantment_factory_formats_item() -> None:
    flaming = enchantment_factory("Flaming")

    assert flaming("Sword") == "Flaming Sword"


def test_enchantment_factory_creates_different_enchantments() -> None:
    flaming = enchantment_factory("Flaming")
    frozen = enchantment_factory("Frozen")

    assert flaming("Shield") == "Flaming Shield"
    assert frozen("Shield") == "Frozen Shield"


def test_memory_vault_returns_store_and_recall() -> None:
    vault = memory_vault()

    assert set(vault) == {"store", "recall"}
    assert callable(vault["store"])
    assert callable(vault["recall"])


def test_memory_vault_recalls_stored_value() -> None:
    vault = memory_vault()

    vault["store"]("secret", 42)

    assert vault["recall"]("secret") == 42


def test_memory_vault_missing_key() -> None:
    vault = memory_vault()

    assert vault["recall"]("unknown") == "Memory not found"


def test_memory_vault_overwrites_value() -> None:
    vault = memory_vault()

    vault["store"]("spell", "Fireball")
    vault["store"]("spell", "Ice Storm")

    assert vault["recall"]("spell") == "Ice Storm"


def test_memory_vaults_are_independent() -> None:
    vault_a = memory_vault()
    vault_b = memory_vault()

    vault_a["store"]("key", "value")

    assert vault_b["recall"]("key") == "Memory not found"
