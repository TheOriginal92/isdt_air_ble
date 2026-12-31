"""Print the pip requirements of the Home Assistant components the tests import.

The homeassistant package does not depend on them; Home Assistant installs
them at runtime from the component manifests.
"""

import json
from pathlib import Path

import homeassistant

COMPONENTS = ["bluetooth", "usb", "hassio", "http", "frontend", "lovelace"]

root = Path(homeassistant.__file__).parent / "components"
for component in COMPONENTS:
    manifest = json.loads((root / component / "manifest.json").read_text())
    print(*manifest.get("requirements", []), sep="\n")
