"""Check the installer pins and the bytes of every published CLI archive."""

import configparser
import hashlib
import sys
from pathlib import Path


def verify(version: str, directory: Path) -> None:
    base = f"https://github.com/omnicaliber/omnicaliber/releases/download/v{version}/"
    config = configparser.ConfigParser(interpolation=None)
    config.read("setup.cfg")
    entries = config["setuptools_download"]["download_scripts"]
    pins = {}
    for block in entries.strip().split("\n["):
        fields = dict(line.split(" = ", 1) for line in block.splitlines()[1:])
        url = fields["url"]
        if url in pins:
            raise ValueError(f"Duplicate archive: {url}")
        pins[url] = fields["sha256"]

    lines = (directory / "SHA256SUMS").read_text().splitlines()
    if len(lines) != 4 or len(pins) != 4:
        raise ValueError("Expected four CLI archives")
    for line in lines:
        digest, name = line.split()
        if Path(name).name != name or pins.pop(base + name) != digest:
            raise ValueError(f"Incorrect installer pin for {name}")
        with (directory / name).open("rb") as archive:
            actual = hashlib.file_digest(archive, "sha256").hexdigest()
        if actual != digest:
            raise ValueError(f"Checksum mismatch for {name}")
        print(f"{name} OK")


if __name__ == "__main__":
    verify(sys.argv[1], Path(sys.argv[2]))
