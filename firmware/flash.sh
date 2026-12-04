#!/usr/bin/env bash
# Flash the firmware (wrapper around the Makefile).
#   ./flash.sh            # flash firmware only
#   ./flash.sh --fuses    # flash low fuse (0x62) + firmware (first flash)
# Extra arguments are passed to make, e.g.:
#   ./flash.sh PORT=USB1
#   ./flash.sh MCU=attiny24a AVRDUDE_PART=t24

set -e # Stop script early if a command fails
cd "$(dirname "$0")"

TARGET=flash
if [ "$1" = "--fuses" ]; then
    TARGET=flash_fuses
    shift
fi

make "$TARGET" "$@"
