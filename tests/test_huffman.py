import random

from huffman_coder import decode, encode


class TestEncodeDecode:
    def test_round_trips_known_text(self):
        text = b"abracadabra"
        packed, codes, padding, length = encode(text)
        assert decode(packed, codes, padding, length) == text

    def test_the_most_frequent_symbol_gets_the_shortest_code(self):
        text = b"abracadabra"
        _, codes, _, _ = encode(text)
        most_frequent = max(set(text), key=lambda b: text.count(b))
        assert most_frequent == ord("a")
        assert len(codes[most_frequent]) == min(len(c) for c in codes.values())

    def test_single_symbol_input_round_trips(self):
        data = b"zzzzzz"
        packed, codes, padding, length = encode(data)
        assert decode(packed, codes, padding, length) == data

    def test_empty_input_round_trips(self):
        packed, codes, padding, length = encode(b"")
        assert decode(packed, codes, padding, length) == b""

    def test_skewed_frequency_text_actually_compresses(self):
        text = b"aaaaaaaaaabbbbbbccccdd"
        packed, _, _, _ = encode(text)
        assert len(packed) < len(text)

    def test_no_code_is_a_prefix_of_another_code(self):
        """The strongest available correctness check: the
        prefix-free property is what makes bit-by-bit decoding
        unambiguous, so no symbol's code can ever be a prefix of
        another symbol's code."""
        text = b"aaaaaaaaaabbbbbbccccdd"
        _, codes, _, _ = encode(text)
        for sym1, code1 in codes.items():
            for sym2, code2 in codes.items():
                if sym1 != sym2:
                    assert not code2.startswith(code1)

    def test_random_binary_data_round_trips(self):
        rng = random.Random(3)
        for _ in range(30):
            data = bytes(rng.randint(0, 255) for _ in range(rng.randint(0, 200)))
            packed, codes, padding, length = encode(data)
            assert decode(packed, codes, padding, length) == data
