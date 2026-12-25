#!/usr/bin/env bash
# Baut mic6_usb.uf2. Braucht cmake, gcc-arm-none-eabi und das pico-sdk (mit Submodul tinyusb) in PICO_SDK_PATH.
set -e
cd "$(dirname "$0")"
B=${BUILD_DIR:-build}
cmake -S . -B "$B" -DPICO_NO_PICOTOOL=1 >/dev/null
cmake --build "$B" -j"$(nproc)"
python3 bin2uf2.py "$B/mic6_usb.bin" mic6_usb.uf2
ls -l mic6_usb.uf2
