#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown -- entry program.

The kitten picture was made at build time and ships beside this file
as ``assets/kitten.png``. This program runs offline in the sandbox: it
reads that picture, proves it is a whole, well-formed PNG, re-encodes
it, and writes the result to ``/output/entry.png``. It then reads the
written file back through the same checker and confirms the pixels are
identical to the shipped picture and the file fits the competition gate
(PNG, at most 1024 by 1024 pixels, at most 1,048,576 bytes). It prints a
short gate report and exits 0 on PASS, 1 on any failure.

Only the Python standard library is used. No network, no randomness, no
clock: the same input always produces the same output bytes.
"""

import binascii
import os
import struct
import sys
import time
import zlib

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "assets", "kitten.png")
OUT_PATH = "/output/entry.png"
MAX_BYTES = 1048576          # 1 MiB gate
MAX_DIM = 1024               # 1024 px gate
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class BadPng(Exception):
    """Raised when the picture is not a whole, well-formed PNG."""


def _u32(data, offset):
    return struct.unpack(">I", data[offset:offset + 4])[0]


def read_png(data):
    """Parse PNG bytes into (width, height, channels, pixel rows).

    Checks the signature, every chunk length and CRC, the IHDR fields,
    and that IEND is the last chunk with nothing after it. Only 8-bit,
    non-interlaced, truecolour (RGB) or truecolour-with-alpha (RGBA)
    pictures are accepted. Returns the decoded rows as a list of bytes
    objects, one per scanline, each ``width * channels`` bytes long.
    """
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise BadPng("not a PNG (bad signature)")
    pos = 8
    width = height = None
    channels = None
    idat = bytearray()
    seen_iend = False
    seen_ihdr = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise BadPng("truncated chunk header")
        length = _u32(data, pos)
        ctype = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            raise BadPng("truncated chunk %r" % ctype)
        payload = data[pos + 8:pos + 8 + length]
        stored_crc = _u32(data, pos + 8 + length)
        actual_crc = binascii.crc32(ctype + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise BadPng("bad CRC in chunk %r" % ctype)
        if ctype == b"IHDR":
            if seen_ihdr:
                raise BadPng("duplicate IHDR")
            seen_ihdr = True
            if length != 13:
                raise BadPng("bad IHDR length")
            width, height = struct.unpack(">II", payload[:8])
            depth, colour = payload[8], payload[9]
            if depth != 8:
                raise BadPng("only 8-bit depth supported, got %d" % depth)
            if colour == 2:
                channels = 3
            elif colour == 6:
                channels = 4
            else:
                raise BadPng("only RGB/RGBA supported, colour type %d"
                             % colour)
            if payload[10] != 0 or payload[11] != 0:
                raise BadPng("only non-interlaced, standard filtering")
            if payload[12] != 0:
                raise BadPng("interlaced PNG not supported")
            if width < 1 or height < 1 or width > MAX_DIM or height > MAX_DIM:
                raise BadPng("dimensions %dx%d outside the gate"
                             % (width, height))
        elif ctype == b"IDAT":
            if not seen_ihdr:
                raise BadPng("IDAT before IHDR")
            idat += payload
        elif ctype == b"IEND":
            seen_iend = True
            if pos + 12 + length != len(data):
                raise BadPng("trailing bytes after IEND")
            break
        pos += 12 + length
    if not seen_ihdr:
        raise BadPng("missing IHDR")
    if not seen_iend:
        raise BadPng("missing IEND")
    if not idat:
        raise BadPng("missing IDAT")
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    if len(raw) != height * (stride + 1):
        raise BadPng("pixel data has the wrong length")
    rows = []
    prev = bytearray(stride)
    for y in range(height):
        ftype = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                if pa <= pb and pa <= pc:
                    pred = a
                elif pb <= pc:
                    pred = b
                else:
                    pred = c
                line[i] = (line[i] + pred) & 0xFF
        else:
            raise BadPng("unknown filter type %d on row %d" % (ftype, y))
        rows.append(bytes(line))
        prev = line
    return width, height, channels, rows


def _chunk(ctype, payload):
    return (struct.pack(">I", len(payload)) + ctype + payload
            + struct.pack(">I", binascii.crc32(ctype + payload) & 0xFFFFFFFF))


def _filter_row(ftype, row, prev, channels):
    """Filter one scanline with PNG filter ``ftype``; returns the bytes."""
    out = bytearray(len(row))
    if ftype == 0:
        out[:] = row
    elif ftype == 1:
        for i in range(len(row)):
            left = row[i - channels] if i >= channels else 0
            out[i] = (row[i] - left) & 0xFF
    elif ftype == 2:
        for i in range(len(row)):
            out[i] = (row[i] - prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(len(row)):
            left = row[i - channels] if i >= channels else 0
            out[i] = (row[i] - ((left + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(len(row)):
            a = row[i - channels] if i >= channels else 0
            b = prev[i]
            c = prev[i - channels] if i >= channels else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            if pa <= pb and pa <= pc:
                pred = a
            elif pb <= pc:
                pred = b
            else:
                pred = c
            out[i] = (row[i] - pred) & 0xFF
    return out


def _filter_score(filtered):
    """Sum of absolute values, bytes read as signed: the standard
    predictor of how small a filtered row compresses."""
    total = 0
    for b in filtered:
        total += b if b < 128 else 256 - b
    return total


def write_png(width, height, channels, rows):
    """Encode pixel rows as a PNG with a per-row adaptive filter choice.

    Each row tries all five PNG filters and keeps the one whose filtered
    bytes score lowest; the whole stream is then compressed at zlib
    level 9. A fixed filter for every row wastes the byte budget on a
    photo-like picture (filter 0 throughout runs well over the 1 MiB
    gate at this size), so the per-row choice is what fits the gate.
    Deterministic: ties keep the lowest filter number.
    """
    colour = 2 if channels == 3 else 6
    ihdr = struct.pack(">IIBBBBB", width, height, 8, colour, 0, 0, 0)
    raw = bytearray()
    prev = bytes(len(rows[0]))
    for row in rows:
        best_ftype = 0
        best_data = None
        best_score = None
        for ftype in range(5):
            cand = _filter_row(ftype, row, prev, channels)
            score = _filter_score(cand)
            if best_score is None or score < best_score:
                best_ftype, best_data, best_score = ftype, cand, score
        raw.append(best_ftype)
        raw += best_data
        prev = row
    idat = zlib.compress(bytes(raw), 9)
    out = bytearray(PNG_SIGNATURE)
    out += _chunk(b"IHDR", ihdr)
    out += _chunk(b"IDAT", idat)
    out += _chunk(b"IEND", b"")
    return bytes(out)


def main():
    started = time.time()
    with open(ASSET, "rb") as handle:
        asset_bytes = handle.read()
    width, height, channels, rows = read_png(asset_bytes)
    encoded = write_png(width, height, channels, rows)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "wb") as handle:
        handle.write(encoded)
    with open(OUT_PATH, "rb") as handle:
        out_bytes = handle.read()
    out_w, out_h, out_ch, out_rows = read_png(out_bytes)
    same_pixels = (out_w == width and out_h == height
                   and out_ch == channels and out_rows == rows)
    size_ok = len(out_bytes) <= MAX_BYTES
    dim_ok = out_w <= MAX_DIM and out_h <= MAX_DIM
    elapsed = time.time() - started
    print("kitten picture: %dx%d, %d channel(s)" % (width, height, channels))
    print("output: %s, %d bytes" % (OUT_PATH, len(out_bytes)))
    print("gate: dimensions <= %dx%d: %s; size <= %d bytes: %s; "
          "pixels identical: %s"
          % (MAX_DIM, MAX_DIM, "PASS" if dim_ok else "FAIL",
             MAX_BYTES, "PASS" if size_ok else "FAIL",
             "PASS" if same_pixels else "FAIL"))
    print("runtime: %.2f s (limit 60 s)" % elapsed)
    if dim_ok and size_ok and same_pixels:
        print("GATE: PASS")
        return 0
    print("GATE: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
