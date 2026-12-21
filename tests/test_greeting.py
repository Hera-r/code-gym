import pytest

from workbench.greeting import greet


def test_greet_success() -> None:
    assert greet("Luffy") == "Salama, Luffy"
    assert greet("Zoro") == "Salama, Zoro"


@pytest.mark.parametrize("name", ["", " ", "Barbe Noir", "  SpacesBefore"])
def test_greet_invalid_inputs(name: str) -> None:
    with pytest.raises(ValueError) as exc_info:
        greet(name)
    assert (
        str(exc_info.value) == "The input string cannot be empty or contain any spaces"
    )
