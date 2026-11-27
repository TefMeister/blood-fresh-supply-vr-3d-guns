"""Blood's pictures (Build ART tiles) to PNG, for reading what each weapon frame shows (Build PC, 2026-11-28).
    python art.py <Blood folder> <out.png> 2629 3157-3166 ...     a labelled sheet of those tiles
ART: version, numtiles, first, last; sizex[], sizey[] (shorts), picanm[] (ints), then each tile column by column.
The palette is BLOOD.PAL in BLOOD.RFF (6-bit RGB); index 255 is see-through."""
import glob
import os
import struct
import sys

from PIL import Image, ImageDraw

from kvx import read_rff


def load_tiles(folder):
    tiles = {}
    for path in sorted(glob.glob(os.path.join(folder, "[Tt][Ii][Ll][Ee][Ss]*.[Aa][Rr][Tt]"))):
        d = open(path, "rb").read()
        _v, _n, first, last = struct.unpack_from("<4i", d, 0)
        count = last - first + 1
        xs = struct.unpack_from("<%dh" % count, d, 16)
        ys = struct.unpack_from("<%dh" % count, d, 16 + 2 * count)
        p = 16 + 8 * count
        for i in range(count):
            n = xs[i] * ys[i]
            if n > 0:
                tiles[first + i] = (xs[i], ys[i], d[p:p + n])
            p += max(n, 0)
    return tiles


def palette(folder):
    lumps = read_rff(os.path.join(folder, "BLOOD.RFF"))
    raw = lumps["BLOOD.PAL"]
    return [tuple(min(255, c * 4) for c in raw[3 * i:3 * i + 3]) for i in range(256)]


def image(tile, pal):
    w, h, px = tile
    im = Image.new("RGBA", (w, h))
    for x in range(w):
        for y in range(h):
            c = px[x * h + y]
            im.putpixel((x, y), (0, 0, 0, 0) if c == 255 else pal[c] + (255,))
    return im


def sheet(folder, out, nums, scale=2):
    tiles = load_tiles(folder)
    pal = palette(folder)
    ims = [(n, image(tiles[n], pal)) for n in nums if n in tiles]
    cell = max(max(im.size) for _n, im in ims) * scale + 24
    cols = min(6, len(ims))
    rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (cols * cell, rows * cell), (40, 40, 48))
    dr = ImageDraw.Draw(s)
    for k, (n, im) in enumerate(ims):
        x, y = (k % cols) * cell, (k // cols) * cell
        big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
        s.paste(big, (x + 4, y + 20), big)
        dr.text((x + 4, y + 2), str(n), fill=(255, 255, 0))
    s.save(out)
    print(out, len(ims), "tiles")


def parse(args):
    out = []
    for a in args:
        if "-" in a:
            a0, a1 = a.split("-")
            out += list(range(int(a0), int(a1) + 1))
        else:
            out.append(int(a))
    return out


if __name__ == "__main__":
    sheet(sys.argv[1], sys.argv[2], parse(sys.argv[3:]))
