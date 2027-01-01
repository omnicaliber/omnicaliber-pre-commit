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
    rev: v0.25.0
    hooks:
      - id: omnicaliber
```

The hook passes regular files and symlinks to the CLI. A change to
`uv.lock` alone can trigger a file-set comparison and report a conflict
in an unchanged workflow. Leave the hook's filename filter unset so new
members reach the CLI. If you override `args`, keep `--` last, for example
`args: ["--no-env-file", "--"]`.

Staging the root `omnicaliber.json` or
`omnicaliber.json5` also checks unchanged project text. The hook skips
automatic fixes for that batch. The
[pre-commit guide](https://www.omnicaliber.com/how-to/pre-commit/)
explains the results and how to change which files it checks.

## Use a Python rule

The hook installs the CLI. If your rule uses the [Python worker package](https://pypi.org/project/omnicaliber-worker/),
pin `omnicaliber-worker==0.25.0` in the rule script and use Python 3.14 or later.
[Run the script with uv](https://www.omnicaliber.com/how-to/python-rule/#run-a-single-file-with-uv)
so the rule can load its dependencies when Git starts the hook. Make sure Git
can find `uv` on `PATH`.

## Install the CLI with uv

```sh
uv tool install git+https://github.com/omnicaliber/omnicaliber-pre-commit@v0.25.0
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
a fourth number: `v0.25.0.1` would still install CLI 0.25.0.

## Release a new version

Do this after the CLI release is published. Skip release candidates, because
`pre-commit autoupdate` would select them.

1. In `setup.cfg`, replace the old version everywhere and copy the four hashes from
   the release's `SHA256SUMS`.

2. Copy the fields of `.pre-commit-hooks.yaml` from the same tag of
   `omnicaliber/omnicaliber`. Keep `language: python`.

3. Update the version in this README.

4. After CI passes, merge the change. On an Apple Silicon Mac with Git, Python
   3.14 and uv, check out the clean merge commit and run the installation test
   before tagging. It uses temporary tool and hook directories.

   ```sh
   UV_PYTHON=3.14 bash .github/test-install.sh
   ```

   If you need a hosted Mac, run the CI workflow manually on the same commit.
   Confirm that the macOS installation job passed.

5. Tag the verified merge commit:

   ```sh
   git tag -a v0.25.0 -m "OmniCaliber 0.25.0"
   git push origin v0.25.0
   ```

Nobody can move a version tag after it is pushed.

## Development

Install the checks with `pre-commit install`. On Linux, CI checks the CLI archives and the JavaScript worker against
`SHA256SUMS`. It also checks the four CLI hashes against `setup.cfg`. Pushes and pull
requests test pre-commit and uv on Linux x86-64, Linux Arm64 and Windows.
Manual runs select macOS for the installation test. `main` accepts only pull requests
that pass.

## License

[Apache-2.0](LICENSE). Report problems in the
[OmniCaliber repository](https://github.com/omnicaliber/omnicaliber/issues). Report a
vulnerability [privately](https://github.com/omnicaliber/omnicaliber-pre-commit/security/advisories/new).
