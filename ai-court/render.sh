#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=../.bin/pylib
for n in "$@"; do
    python3 mix.py "$n"
    python3 court.py "$n" wide "audio/f$n.mp4"
done
