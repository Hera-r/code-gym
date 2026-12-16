import importlib
from types import ModuleType

DEPENDENCIES: dict[str, tuple[str, bool]] = {
    "pandas": ("Data manipulation ready", True),
    "numpy": ("Numerical computation ready", True),
    "requests": ("Network access ready", False),
    "matplotlib": ("Visualization ready", True),
}


def load_module(name: str) -> ModuleType | None:
    try:
        return importlib.import_module(name)
    except ImportError:
        return None


def check_dependencies() -> dict[str, ModuleType | None]:
    print("Checking dependencies:")
    modules: dict[str, ModuleType | None] = {}
    for name, (message, required) in DEPENDENCIES.items():
        module = load_module(name)
        modules[name] = module
        if module is not None:
            version = getattr(module, "__version__", "unknown")
            print(f"[OK] {name} ({version}) - {message}")
        elif required:
            print(f"[MISSING] {name} - Required, not installed")
        else:
            print(f"[MISSING] {name} - Optional, not installed")
    return modules
