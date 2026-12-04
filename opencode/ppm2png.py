"""Convert QEMU's PPM screendump to PNG (stdlib only)."""
import struct
import sys
import zlib

src, dst = sys.argv[1], sys.argv[2]
data = open(src, "rb").read()

# Parse the binary P6 header: "P6\n<w> <h>\n<max>\n" then raw RGB.
if not data.startswith(b"P6"):
    sys.exit("not a P6 PPM")
pos = 2
fields = []
while len(fields) < 3:
    while data[pos:pos + 1].isspace():
        pos += 1
    if data[pos:pos + 1] == b"#":
        while data[pos:pos + 1] not in (b"\n", b""):
            pos += 1
        continue
    start = pos
    while not data[pos:pos + 1].isspace():
        pos += 1
    fields.append(int(data[start:pos]))
pos += 1  # single whitespace after maxval
width, height, maxval = fields
assert maxval == 255, maxval
pixels = data[pos:]
assert len(pixels) == width * height * 3, (len(pixels), width * height * 3)

def chunk(tag, body):
    return (struct.pack(">I", len(body)) + tag + body
            + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF))

rows = b"".join(b"\x00" + pixels[y * width * 3:(y + 1) * width * 3]
                for y in range(height))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(rows, 6))
       + chunk(b"IEND", b""))
open(dst, "wb").write(png)
print(f"{width}x{height} -> {dst} ({len(png)} bytes)")
