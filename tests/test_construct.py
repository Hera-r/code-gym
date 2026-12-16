import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "src" / "starthematrix" / "construct.py"


def run_construct(python: str) -> list[str]:
    result = subprocess.run(
        [python, str(SCRIPT)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stderr == ""
    return result.stdout.splitlines()


def test_construct_inside_venv() -> None:
    if sys.prefix == sys.base_prefix:
        pytest.skip("pytest must run inside a virtual environment (uv run pytest)")

    lines = run_construct(sys.executable)

    assert lines == [
        "MATRIX STATUS: Welcome to the construct",
        f"Current Python: {sys.executable}",
        f"Virtual Environment: {os.path.basename(sys.prefix)}",
        f"Environment Path: {sys.prefix}",
        "",
        "SUCCESS: You're in an isolated environment!",
        "Safe to install packages without affecting",
        "the global system.",
        "",
        "Package installation path:",
        lines[-1],
    ]
    assert lines[-1].startswith(sys.prefix)
    assert lines[-1].endswith("site-packages")


def test_construct_outside_venv() -> None:
    # The venv python is a symlink to the global python:
    # following the link runs the script outside the venv.
    global_python = os.path.realpath(sys.executable)
    if global_python == sys.executable:
        pytest.skip("could not find the global python interpreter")

    lines = run_construct(global_python)

    assert lines == [
        "MATRIX STATUS: You're still plugged in",
        f"Current Python: {global_python}",
        "Virtual Environment: None detected",
        "",
        "WARNING: You're in the global environment!",
        "The machines can see everything you install.",
        "To enter the construct, run:",
        "python -m venv matrix_env",
        "source matrix_env/bin/activate # On Unix",
        "matrix_env\\Scripts\\activate # On Windows",
        "",
        "Then run this program again.",
    ]
