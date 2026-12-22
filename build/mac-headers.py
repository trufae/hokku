"""Expose Haiku headers to Clang without shadowing lower-case SDK headers."""
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

# The virtual directories must stay empty. A failed case-sensitive
# lookup then continues down Clang's search path, even on default APFS.
root = Path(sys.argv[1]).absolute()
roots = []
for directory in (
    "headers/os/support", "headers/os/locale", "headers/os/interface",
    # Tracker's AutoLock.h and the kernel's list.h also differ only in case.
    "headers/private/tracker", "headers/private/kernel/util",
):
    print(directory)  # Meson substitutes these include paths.
    (root / directory).mkdir(parents=True, exist_ok=True)  # Meson checks -I paths
    source = Path(__file__).resolve().parents[1] / directory
    for header in sorted(source.rglob("*.h")):
        roots.append({
            "type": "file",
            "name": str(root / directory / header.relative_to(source)),
            "external-contents": str(header),
        })
with NamedTemporaryFile("w", dir=root.parent, delete=False) as overlay:
    json.dump({"version": 0, "case-sensitive": True, "roots": roots}, overlay)
Path(overlay.name).replace(root.with_suffix(".json"))
