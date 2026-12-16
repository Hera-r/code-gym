from collections.abc import Callable
from types import ModuleType

import pytest

from loadingprograms import loading
from loadingprograms.loading import DEPENDENCIES, check_dependencies, load_module


def fake_loader(
    installed: dict[str, str | None],
) -> Callable[[str], ModuleType | None]:
    def _load(name: str) -> ModuleType | None:
        if name not in installed:
            return None
        module = ModuleType(name)
        version = installed[name]
        if version is not None:
            module.__version__ = version  # type: ignore[attr-defined]
        return module

    return _load


def test_load_module_existing() -> None:
    module = load_module("json")

    assert module is not None
    assert module.__name__ == "json"


def test_load_module_missing() -> None:
    assert load_module("this_module_does_not_exist") is None


def test_check_dependencies_all_installed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    installed: dict[str, str | None] = {name: "1.0" for name in DEPENDENCIES}
    monkeypatch.setattr(loading, "load_module", fake_loader(installed))

    modules = check_dependencies()

    assert set(modules) == set(DEPENDENCIES)
    assert all(module is not None for module in modules.values())
    assert capsys.readouterr().out.splitlines() == [
        "Checking dependencies:",
        "[OK] pandas (1.0) - Data manipulation ready",
        "[OK] numpy (1.0) - Numerical computation ready",
        "[OK] requests (1.0) - Network access ready",
        "[OK] matplotlib (1.0) - Visualization ready",
    ]


def test_check_dependencies_missing_and_unknown_version(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    installed: dict[str, str | None] = {"numpy": None}
    monkeypatch.setattr(loading, "load_module", fake_loader(installed))

    modules = check_dependencies()

    assert modules["pandas"] is None
    assert modules["numpy"] is not None
    assert modules["requests"] is None
    assert modules["matplotlib"] is None
    assert capsys.readouterr().out.splitlines() == [
        "Checking dependencies:",
        "[MISSING] pandas - Required, not installed",
        "[OK] numpy (unknown) - Numerical computation ready",
        "[MISSING] requests - Optional, not installed",
        "[MISSING] matplotlib - Required, not installed",
    ]
