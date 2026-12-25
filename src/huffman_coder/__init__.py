"""Lossless compression via Huffman coding with a frequency-weighted binary tree, built from scratch."""

from .huffman import decode, encode

__version__ = "0.1.0"

__all__ = ["encode", "decode"]
