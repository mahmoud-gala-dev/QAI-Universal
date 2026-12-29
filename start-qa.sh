#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec .qa-intelligence/.venv/bin/python .qa-intelligence/scripts/qai.py serve "$@"
