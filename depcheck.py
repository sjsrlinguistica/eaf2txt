import importlib
import subprocess
import sys

# Map of import name/pipname
DEPENDENCIES = {
    "py3langid": "py3langid"
}

for import_name, pip_name in DEPENDENCIES.items():
    print(f"Checking dependency: {import_name}")
    try:
        importlib.import_module(import_name)
    except ImportError:
        print(f"Dependency {import_name} not found. Installing {pip_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
        print(f"Dependency {import_name} installed successfully.")
print ("All dependencies verified.")