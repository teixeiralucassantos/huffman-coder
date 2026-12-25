# huffman-coder

A lossless data compressor - built entirely from scratch -
implements Huffman coding: it builds a binary tree where more
frequent bytes get shorter bit codes and rarer bytes get longer
ones, then packs the input into that variable-length bit encoding.

## Decisions worth knowing

- **More frequent symbols must get shorter codes, not an arbitrary
  assignment**: total output size is `sum(frequency * code_length)`
  over every symbol, so the greedy merge (always combining the two
  least-frequent nodes first) guarantees a low-frequency symbol
  ends up deep in the tree (long code) while a high-frequency one
  stays shallow (short code).
- **No code is ever a prefix of another code**: this falls directly
  out of the tree structure - every symbol sits at a distinct leaf,
  and a leaf's path can never also be a path to a different leaf
  further down the same branch - which is what makes bit-by-bit
  decoding unambiguous.
- **A single-symbol input is handled as a special case**: a Huffman
  tree needs at least two leaves to have branches to assign 0/1
  codes to, so a single distinct byte is given an explicit
  length-1 code rather than collapsing to nothing.

## Usage

```python
from huffman_coder import encode, decode

packed, codes, padding, length = encode(data)
original = decode(packed, codes, padding, length)
```

## Tests

`pytest` (7 tests, including 30 random binary round-trips) plus an
end-to-end demo: a chunk of natural-language text compressed to
about 54% of its original size.

- `test_no_code_is_a_prefix_of_another_code` is the strongest
  available correctness check - the prefix-free property is what
  makes bit-by-bit decoding unambiguous at all.

## Known limitations

- The codes dictionary itself isn't serialized alongside the
  packed bytes in a self-contained format; a real file format
  would need to store it (or a canonical derivation of it) too.
- Compression ratio depends entirely on how skewed the input's byte
  frequencies are; already-random or already-compressed data will
  not shrink, and can even grow slightly from code-length overhead
  on adversarial inputs.
