import os
import site
import sys

current_python = sys.executable
environment_path = sys.prefix
is_venv = sys.prefix != sys.base_prefix

if is_venv:
    environment_name = os.path.basename(environment_path)
    print("MATRIX STATUS: Welcome to the construct")
    print(f"Current Python: {current_python}")
    print(f"Virtual Environment: {environment_name}")
    print(f"Environment Path: {environment_path}")
    print("")
    print("SUCCESS: You're in an isolated environment!")
    print("Safe to install packages without affecting")
    print("the global system.")
    print("")
    print("Package installation path:")
    print(site.getsitepackages()[0])
else:
    print("MATRIX STATUS: You're still plugged in")
    print(f"Current Python: {current_python}")
    print("Virtual Environment: None detected")
    print("")
    print("WARNING: You're in the global environment!")
    print("The machines can see everything you install.")
    print("To enter the construct, run:")
    print("python -m venv matrix_env")
    print("source matrix_env/bin/activate # On Unix")
    print("matrix_env\\Scripts\\activate # On Windows")
    print("")
    print("Then run this program again.")
