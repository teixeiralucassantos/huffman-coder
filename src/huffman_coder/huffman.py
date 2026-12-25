"""A lossless data compressor - built from scratch - implements
Huffman coding: it builds a binary tree where more frequent bytes
get shorter bit codes and rarer bytes get longer ones, then packs
the input into that variable-length bit encoding.

## Why more frequent symbols must get shorter codes, not an
arbitrary assignment

The whole point of a variable-length code is to spend fewer total
bits than a fixed-width encoding would - that only works if the
bytes that occur most often are the ones with the shortest codes,
since total output size is `sum(frequency * code_length)` over
every symbol. `_build_tree`'s greedy merge (always combining the
two least-frequent nodes first) is what guarantees this: a symbol
that started with a low frequency gets merged early and ends up
deep in the tree (a long code), while a high-frequency symbol
merges late and stays shallow (a short code).

## Why no code is ever a prefix of another code

If one symbol's code were a prefix of another's, a decoder reading
bit by bit couldn't tell which symbol it had just finished reading
without looking ahead - "prefix-free" codes are what make greedy,
one-bit-at-a-time decoding unambiguous. This falls directly out of
the tree structure: every symbol sits at a distinct leaf, and a
leaf's code is the path of left/right branches to reach it, which
by construction can never also be a path to a different leaf
further down the same branch.

## Why a single-symbol input is handled as a special case

A Huffman tree needs at least two leaves to have any branches to
assign 0/1 codes to - with only one distinct byte in the input,
there's nothing to branch on, and the natural construction would
assign that symbol a zero-length code, which collapses the whole
encoding to nothing. `encode` detects this case and assigns a
length-1 code explicitly, so the data can still round-trip.
"""

from __future__ import annotations

import heapq
from collections import Counter
from itertools import count

__all__ = ["encode", "decode"]


class _Node:
    __slots__ = ("freq", "symbol", "left", "right")

    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right


def _build_tree(frequencies):
    tiebreaker = count()
    heap = [(freq, next(tiebreaker), _Node(freq, symbol)) for symbol, freq in frequencies.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        freq1, _, node1 = heapq.heappop(heap)
        freq2, _, node2 = heapq.heappop(heap)
        merged = _Node(freq1 + freq2, left=node1, right=node2)
        heapq.heappush(heap, (merged.freq, next(tiebreaker), merged))

    return heap[0][2]


def _build_codes(node, prefix="", codes=None):
    if codes is None:
        codes = {}
    if node.symbol is not None:
        codes[node.symbol] = prefix or "0"
        return codes
    _build_codes(node.left, prefix + "0", codes)
    _build_codes(node.right, prefix + "1", codes)
    return codes


def encode(data):
    """Encodes `data` (bytes). Returns `(packed_bytes, codes,
    padding, length)` where `codes` maps each byte value to its bit
    string, `padding` is how many extra zero bits were appended to
    reach a whole number of bytes, and `length` is the original
    byte count."""
    if not data:
        return b"", {}, 0, 0

    frequencies = Counter(data)
    if len(frequencies) == 1:
        (only_symbol,) = frequencies.keys()
        codes = {only_symbol: "0"}
    else:
        tree = _build_tree(frequencies)
        codes = _build_codes(tree)

    bits = "".join(codes[byte] for byte in data)
    padding = (8 - len(bits) % 8) % 8
    bits += "0" * padding

    packed = bytearray()
    for i in range(0, len(bits), 8):
        packed.append(int(bits[i:i + 8], 2))

    return bytes(packed), codes, padding, len(data)


def decode(packed_bytes, codes, padding, length):
    """Reverses `encode`, returning the original `bytes`."""
    if length == 0:
        return b""

    bits = "".join(f"{byte:08b}" for byte in packed_bytes)
    if padding:
        bits = bits[:-padding]

    reverse_codes = {code: symbol for symbol, code in codes.items()}

    result = bytearray()
    buffer = ""
    for bit in bits:
        buffer += bit
        if buffer in reverse_codes:
            result.append(reverse_codes[buffer])
            buffer = ""
            if len(result) == length:
                break

    return bytes(result)
