"""Generate app icons (fir tree on dark background) without third-party libs."""
import zlib, struct, sys, os

BG = (0x14, 0x15, 0x17); GREEN = (0x3f, 0xae, 0x7f); GOLD = (0xcd, 0xb4, 0x6a)
TREE = [(14, 2), (22, 13), (18, 13), (24, 21), (4, 21), (10, 13), (6, 13)]  # 28x28 grid
TRUNK = (12.5, 21, 15.5, 26)

def inside(pt, poly):
    x, y = pt; c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c

def color_at(gx, gy):
    if inside((gx, gy), TREE): return GREEN
    if TRUNK[0] <= gx <= TRUNK[2] and TRUNK[1] <= gy <= TRUNK[3]: return GOLD
    return BG

def render(size, art=0.72, ss=4):
    """art = share of the icon edge taken by the 24x24 drawing (x 4..24, y 2..26)."""
    scale = size * art / 24.0
    ox = size / 2 - 14 * scale; oy = size / 2 - 14 * scale
    rows = []
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            r = g = b = 0
            for sy in range(ss):
                for sx in range(ss):
                    gx = (px + (sx + .5) / ss - ox) / scale
                    gy = (py + (sy + .5) / ss - oy) / scale
                    c = color_at(gx, gy); r += c[0]; g += c[1]; b += c[2]
            n = ss * ss; row += bytes((r // n, g // n, b // n))
        rows.append(bytes(row))
    return b''.join(rows)

def png(size, raw):
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

out = sys.argv[1]
for name, size, art in [('icon-32', 32, .86), ('icon-180', 180, .7), ('icon-192', 192, .7),
                        ('icon-512', 512, .7), ('icon-maskable-512', 512, .56)]:
    with open(os.path.join(out, name + '.png'), 'wb') as f:
        f.write(png(size, render(size, art, 4 if size < 300 else 2)))
    print(name)
