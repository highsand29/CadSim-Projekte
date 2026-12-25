"""bin -> uf2 (RP2040), damit picotool zum Bauen nicht noetig ist. Aufruf: bin2uf2.py ein.bin aus.uf2"""
import struct
import sys
d = open(sys.argv[1], "rb").read()
n = (len(d) + 255) // 256
with open(sys.argv[2], "wb") as f:
    for i in range(n):
        p = d[i * 256:(i + 1) * 256].ljust(256, b"\0")
        f.write(struct.pack("<8I", 0x0A324655, 0x9E5D5157, 0x2000, 0x10000000 + i * 256, 256, i, n, 0xE48BFF56)
                + p.ljust(476, b"\0") + struct.pack("<I", 0x0AB16F30))
