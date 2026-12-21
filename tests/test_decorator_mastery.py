import pytest

from mastertower.decorator_mastery import (
    MageGuild,
    power_validator,
    retry_spell,
    spell_timer,
)

# spell_timer


def test_spell_timer_returns_original_result() -> None:
    @spell_timer
    def fireball(damage: int) -> str:
        return f"Fireball deals {damage} damage"

    assert fireball(42) == "Fireball deals 42 damage"


def test_spell_timer_prints_casting_and_completion(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @spell_timer
    def fireball() -> str:
        return "boom"

    fireball()
    lines = capsys.readouterr().out.splitlines()

    assert lines[0] == "Casting fireball..."
    prefix, suffix = "Spell completed in ", " seconds"
    assert lines[1].startswith(prefix)
    assert lines[1].endswith(suffix)
    elapsed = lines[1].removeprefix(prefix).removesuffix(suffix)
    whole, decimals = elapsed.split(".")
    assert whole.isdigit()
    assert len(decimals) == 3
    assert decimals.isdigit()


def test_spell_timer_preserves_metadata() -> None:
    @spell_timer
    def fireball() -> str:
        """Throw a ball of fire."""
        return "boom"

    assert fireball.__name__ == "fireball"
    assert fireball.__doc__ == "Throw a ball of fire."


def test_spell_timer_propagates_exceptions() -> None:
    @spell_timer
    def broken() -> None:
        raise RuntimeError("fizzle")

    with pytest.raises(RuntimeError) as exc_info:
        broken()
    assert str(exc_info.value) == "fizzle"


# power_validator


def test_power_validator_allows_sufficient_power() -> None:
    @power_validator(min_power=10)
    def heal(power: int) -> str:
        return f"Healed with {power}"

    assert heal(15) == "Healed with 15"


def test_power_validator_allows_exact_min_power() -> None:
    @power_validator(min_power=10)
    def heal(power: int) -> str:
        return f"Healed with {power}"

    assert heal(10) == "Healed with 10"


def test_power_validator_rejects_insufficient_power() -> None:
    @power_validator(min_power=10)
    def heal(power: int) -> str:
        return f"Healed with {power}"

    assert heal(9) == "Insufficient power for this spell"


def test_power_validator_reads_power_keyword() -> None:
    @power_validator(min_power=10)
    def heal(target: str, power: int) -> str:
        return f"Healed {target} with {power}"

    assert heal("Arthur", power=20) == "Healed Arthur with 20"
    assert heal("Arthur", power=5) == "Insufficient power for this spell"


def test_power_validator_does_not_call_function_when_invalid() -> None:
    calls: list[int] = []

    @power_validator(min_power=10)
    def heal(power: int) -> str:
        calls.append(power)
        return "healed"

    heal(1)
    assert calls == []


def test_power_validator_preserves_metadata() -> None:
    @power_validator(min_power=10)
    def heal(power: int) -> str:
        """Restore health."""
        return "healed"

    assert heal.__name__ == "heal"
    assert heal.__doc__ == "Restore health."


# retry_spell


def test_retry_spell_returns_result_on_first_success(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @retry_spell(max_attempts=3)
    def shield() -> str:
        return "Shield up"

    assert shield() == "Shield up"
    assert capsys.readouterr().out == ""


def test_retry_spell_succeeds_after_failures(
    capsys: pytest.CaptureFixture[str],
) -> None:
    attempts: list[int] = []

    @retry_spell(max_attempts=3)
    def unstable() -> str:
        attempts.append(1)
        if len(attempts) < 3:
            raise ValueError("unstable magic")
        return "Stabilized"

    assert unstable() == "Stabilized"
    assert len(attempts) == 3
    assert capsys.readouterr().out.splitlines() == [
        "Spell failed, retrying... (attempt 1/3)",
        "Spell failed, retrying... (attempt 2/3)",
    ]


def test_retry_spell_returns_failure_message_after_all_attempts(
    capsys: pytest.CaptureFixture[str],
) -> None:
    attempts: list[int] = []

    @retry_spell(max_attempts=3)
    def doomed() -> str:
        attempts.append(1)
        raise RuntimeError("doomed")

    assert doomed() == "Spell casting failed after 3 attempts"
    assert len(attempts) == 3
    assert capsys.readouterr().out.splitlines() == [
        "Spell failed, retrying... (attempt 1/3)",
        "Spell failed, retrying... (attempt 2/3)",
    ]


def test_retry_spell_single_attempt_does_not_retry(
    capsys: pytest.CaptureFixture[str],
) -> None:
    @retry_spell(max_attempts=1)
    def doomed() -> str:
        raise RuntimeError("doomed")

    assert doomed() == "Spell casting failed after 1 attempts"
    assert capsys.readouterr().out == ""


def test_retry_spell_preserves_metadata() -> None:
    @retry_spell(max_attempts=2)
    def shield() -> str:
        """Raise a magic shield."""
        return "Shield up"

    assert shield.__name__ == "shield"
    assert shield.__doc__ == "Raise a magic shield."


# MageGuild.validate_mage_name


@pytest.mark.parametrize("name", ["Merlin", "Gan", "Merlin the Wise", "abc"])
def test_validate_mage_name_valid(name: str) -> None:
    assert MageGuild.validate_mage_name(name) is True


@pytest.mark.parametrize("name", ["", "Al", "M3rlin", "Merlin!", "Mer-lin"])
def test_validate_mage_name_invalid(name: str) -> None:
    assert MageGuild.validate_mage_name(name) is False


def test_validate_mage_name_callable_from_instance() -> None:
    assert MageGuild().validate_mage_name("Morgana") is True


# MageGuild.cast_spell


def test_cast_spell_with_sufficient_power() -> None:
    guild = MageGuild()
    assert guild.cast_spell("Lightning", 15) == (
        "Successfully cast Lightning with 15 power"
    )


def test_cast_spell_with_exact_min_power() -> None:
    guild = MageGuild()
    assert guild.cast_spell("Frost", 10) == "Successfully cast Frost with 10 power"


def test_cast_spell_with_insufficient_power() -> None:
    guild = MageGuild()
    assert guild.cast_spell("Lightning", 5) == "Insufficient power for this spell"


def test_cast_spell_with_power_keyword() -> None:
    guild = MageGuild()
    assert guild.cast_spell("Storm", power=50) == (
        "Successfully cast Storm with 50 power"
    )
