# omnicaliber-pre-commit

A [pre-commit](https://pre-commit.com/) hook for
[OmniCaliber](https://github.com/omnicaliber/omnicaliber). It installs the
OmniCaliber command-line interface (CLI), so `rev` selects the CLI version and
contributors don't install it themselves.

## Use the hook

Add this to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/omnicaliber/omnicaliber-pre-commit
    rev: v0.11.0
    hooks:
      - id: omnicaliber
```

The hook checks changed files. Staging the root `omnicaliber.json` or
`omnicaliber.json5` also checks unchanged project text. The hook skips
automatic fixes for that batch. The
[pre-commit guide](https://www.omnicaliber.com/how-to/pre-commit/)
explains the results and how to change which files it checks.

## Use a Python rule

The hook installs the CLI. If your rule uses the [Python worker package](https://pypi.org/project/omnicaliber-worker/),
pin `omnicaliber-worker==0.11.0` in the rule script and use Python 3.14 or later.
[Run the script with uv](https://www.omnicaliber.com/how-to/python-rule/#run-a-single-file-with-uv)
so the rule can load its dependencies when Git starts the hook. Make sure Git
can find `uv` on `PATH`.

## Install the CLI with uv

```sh
uv tool install git+https://github.com/omnicaliber/omnicaliber-pre-commit@v0.11.0
```

## Supported platforms

- Linux on x86-64 or ARM64, with glibc 2.28 or later
- macOS 11 or later on Apple silicon
- Windows on x86-64

Installation needs Python 3.10 or later and access to GitHub and PyPI. On another
platform, it fails with `omnicaliber-binary is not supported on your platform`.
Alpine Linux doesn't use glibc. The package installs there, but the CLI can't
start. See the
[installation guide](https://www.omnicaliber.com/how-to/install/)
for manual installation and source builds.

## How it works

This repository contains a small Python package and no OmniCaliber source code.
When pre-commit or uv builds it,
[setuptools-download](https://github.com/asottile/setuptools-download) downloads
the CLI from its
[GitHub release](https://github.com/omnicaliber/omnicaliber/releases). The build
fails if the archive doesn't match the SHA-256 hash in `setup.cfg`.

## Versions

Each tag matches a CLI version. If only this package needs a fix, its version gets
a fourth number: `v0.11.0.1` would still install CLI 0.11.0.

## Release a new version

Do this after the CLI release is published. Skip release candidates, because
`pre-commit autoupdate` would select them.

1. In `setup.cfg`, replace the old version everywhere and copy the four hashes from
   the release's `SHA256SUMS`.

2. Copy the fields of `.pre-commit-hooks.yaml` from the same tag of
   `omnicaliber/omnicaliber`. Keep `language: python`.

3. Update the version in this README.

4. Merge the change after CI passes, then tag the merged commit:

   ```sh
   git tag -a v0.11.0 -m "OmniCaliber 0.11.0"
   git push origin v0.11.0
   ```

Nobody can move a version tag after it is pushed.

## Development

Install the checks with `pre-commit install`. CI runs them, then installs the CLI on
each supported platform with pre-commit and uv. `main` accepts only pull requests
that pass.

## License

[Apache-2.0](LICENSE). Report problems in the
[OmniCaliber repository](https://github.com/omnicaliber/omnicaliber/issues). Report a
vulnerability [privately](https://github.com/omnicaliber/omnicaliber-pre-commit/security/advisories/new).
