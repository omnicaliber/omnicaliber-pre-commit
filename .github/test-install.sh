#!/usr/bin/env bash
set -euo pipefail
checkout=$(git rev-parse --show-toplevel)
cd "$checkout"
revision=$(git rev-parse HEAD)
CLI_VERSION=${CLI_VERSION:-$(sed -n 's/^version = //p' setup.cfg | cut -d. -f1-3)}
scratch=$(mktemp -d)
trap 'rm -r -- "$scratch"' EXIT
if [[ -z "${GITHUB_ACTIONS:-}" ]]; then
  export UV_TOOL_DIR="$scratch/tools" UV_TOOL_BIN_DIR="$scratch/bin"
  # A missing hook executable must fail even if the same CLI is on PATH.
  mkdir "$scratch/guard"
  printf '%s\n' '#!/bin/sh' 'echo "Missing CLI in the hook environment" >&2' 'exit 127' > "$scratch/guard/omnicaliber"
  chmod +x "$scratch/guard/omnicaliber"
  export PRE_COMMIT_HOME="$scratch/hooks" PATH="$scratch/guard:$scratch/bin:$PATH"
fi

uv tool install pre-commit --constraints .github/requirements.txt
project="$scratch/project"
mkdir "$project"
cd "$project"
git init -q
config() {
  printf '%s\n' \
    'repos:' \
    "  - repo: '$checkout'" \
    "    rev: $revision" \
    '    hooks:' \
    '      - id: omnicaliber' \
    '        verbose: true' > .pre-commit-config.yaml
  if [ "$1" = --version ]; then
    # --version belongs to the CLI, before the check subcommand.
    echo '        entry: omnicaliber --version' >> .pre-commit-config.yaml
  fi
}
echo '{"rules": {"omnicaliber/no-em-dash": {"severity": "error"}}}' > omnicaliber.json
printf '# Clean\n\nPlain text.\n' > clean.md
printf '# Dash\n\nA dash \342\200\224 here.\n' > dash.md
git add .

config --version
pre-commit run --files clean.md | tee version.txt
grep -qxF "omnicaliber $CLI_VERSION" <(tr -d '\r' < version.txt)

config ''
pre-commit run --files clean.md
status=0
pre-commit run --files dash.md > dash.txt || status=$?
cat dash.txt
test "$status" -eq 1
grep -qF omnicaliber/no-em-dash dash.txt

cd "$checkout"
uv tool install .
reported="$("$(uv tool dir --bin)/omnicaliber" --version | tr -d '\r')"
echo "$reported"
test "$reported" = "omnicaliber $CLI_VERSION"
