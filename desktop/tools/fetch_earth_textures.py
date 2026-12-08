#!/usr/bin/env python3
"""Download the two optional NASA SVS visual textures (standard library only)."""
from pathlib import Path
import hashlib
import urllib.request

ROOT = Path(__file__).resolve().parents[1] / "assets" / "earth"
BASE = "https://svs.gsfc.nasa.gov/vis/a000000/a003600/a003615/"
ASSETS = {"earth_clear.jpg": BASE + "earth_noClouds.0330.jpg",
          "earth_cloudy.jpg": BASE + "flat_earth03.jpg"}
MAX_BYTES = 2 * 1024 * 1024


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    downloads = {}
    for name, url in ASSETS.items():
        request = urllib.request.Request(url, headers={"User-Agent": "EarthDocumentary/21B"})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read(MAX_BYTES + 1)
        if not 1024 < len(data) <= MAX_BYTES or not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
            raise ValueError(f"{name}: expected a bounded JPEG image")
        downloads[name] = data
    for name, data in downloads.items():
        path = ROOT / name
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(data)
        temporary.replace(path)
        print(f"{path.name}: {len(data)} bytes, SHA256 {hashlib.sha256(data).hexdigest()}")
    print("Both textures saved. Open/reopen the Godot editor to import them.")


if __name__ == "__main__":
    main()
