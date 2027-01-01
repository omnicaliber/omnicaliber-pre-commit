"""Verify the CLI pins and all five release archives."""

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
    worker = f"omnicaliber-worker-{version}.tgz"
    expected = {url.removeprefix(base) for url in pins}
    if len(pins) != 4 or worker in expected:
        raise ValueError("Expected four CLI pins")
    expected.add(worker)
    for line in lines:
        digest, name = line.split()
        if Path(name).name != name or name not in expected:
            raise ValueError(f"Unexpected or duplicate archive: {name}")
        expected.remove(name)
        if name != worker and pins.get(base + name) != digest:
            raise ValueError(f"Incorrect installer pin for {name}")
        with (directory / name).open("rb") as archive:
            actual = hashlib.file_digest(archive, "sha256").hexdigest()
        if actual != digest:
            raise ValueError(f"Checksum mismatch for {name}")
        print(f"{name} OK")
    if expected:
        raise ValueError(f"Missing archives: {sorted(expected)}")


if __name__ == "__main__":
    verify(sys.argv[1], Path(sys.argv[2]))
