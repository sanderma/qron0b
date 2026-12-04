#!/usr/bin/env bash
# Build the firmware (wrapper around the Makefile).
# Extra arguments are passed to make, e.g.:
#   ./build.sh                                   # ATtiny44A (default)
#   ./build.sh MCU=attiny24a AVRDUDE_PART=t24    # ATtiny24A

set -e # Stop script early if a command fails
cd "$(dirname "$0")"

make "$@"
