import sys, os, zlib, struct

# Temporarily patch main.py to not actually write files during testing
script_path = '/home/kami/cato-income/makefun/work/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/entry-1797536956359/main.py'

with open(script_path) as f:
    src = f.read()

# Replace paths with safe versions for testing
src = src.replace('os.makedirs("/output"', '# os.makedirs')
src = src.replace('/output/entry.png', '/tmp/mtest_debug/entry.png')

exec(src)

# Check the raw_rgb we built
total_bytes = sum(len(r) for r in rows)  # each row is a bytearray of length W*3
expected = H * W * 3   # just canvas bytes
print(f"W={W}, H={H}")
print(f"Canvas: {len(rows)} rows x {len(rows[0])} bytes = {sum(len(r) for r in rows)}")

# Build what make_png sends to zlib
raw_rgb = b""
for row_ in rows:
    raw_rgb += bytes(row_)

compressed = zlib.compress(raw_rgb, 5)
decompressed = zlib.decompress(compressed)
per_row_data = H * (1 + W * 3)  # expected decompressed size including filter byte per row

print(f"raw_rgb length (no filter bytes!): {len(raw_rgb)}")  
print(f"If we add filter byte per row: {H} x (1 + {W}*3) = {per_row_data}")
print(f"difference: {per_row_data - len(raw_rgb)}")
