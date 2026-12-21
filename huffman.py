"""Lossless file compression with Huffman coding."""
import argparse
import heapq
import struct
from collections import Counter

HEADER = struct.Struct(">256I")  # how often each byte value occurs


def build_codes(counts):
    """Map each byte to a bit string; common bytes get shorter strings."""
    heap = [(n, byte, {byte: ""}) for byte, n in sorted(counts.items())]
    heapq.heapify(heap)
    if len(heap) == 1:
        return {heap[0][1]: "0"}
    while len(heap) > 1:
        n1, k1, left = heapq.heappop(heap)
        n2, _, right = heapq.heappop(heap)
        merged = {b: "0" + c for b, c in left.items()}
        merged.update({b: "1" + c for b, c in right.items()})
        heapq.heappush(heap, (n1 + n2, k1, merged))
    return heap[0][2] if heap else {}


def compress(data):
    counts = Counter(data)
    codes = build_codes(counts)
    bits = "".join(codes[b] for b in data)
    bits += "0" * (-len(bits) % 8)
    body = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
    return HEADER.pack(*(counts[b] for b in range(256))) + body


def decompress(blob):
    if len(blob) < HEADER.size:
        raise ValueError("not a compressed file")
    counts = {b: n for b, n in enumerate(HEADER.unpack_from(blob)) if n}
    lookup = {code: b for b, code in build_codes(counts).items()}
    total, out, code = sum(counts.values()), bytearray(), ""
    for byte in blob[HEADER.size:]:
        for bit in format(byte, "08b"):
            if len(out) == total:
                break
            code += bit
            if code in lookup:
                out.append(lookup[code])
                code = ""
    if len(out) != total:
        raise ValueError("compressed data is truncated")
    return bytes(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["compress", "decompress"])
    p.add_argument("source")
    p.add_argument("target")
    a = p.parse_args(argv)
    try:
        with open(a.source, "rb") as f:
            data = f.read()
        result = compress(data) if a.mode == "compress" else decompress(data)
        with open(a.target, "xb") as f:  # never overwrite
            f.write(result)
    except (OSError, ValueError) as e:
        p.error(str(e))
    print(f"{len(data)} -> {len(result)} bytes")


if __name__ == "__main__":
    main()
