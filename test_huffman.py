import random
import unittest

from huffman import compress, decompress


class HuffmanTest(unittest.TestCase):
    def test_round_trips(self):
        rng = random.Random(1)
        noise = bytes(rng.randrange(256) for _ in range(5000))
        for data in (b"", b"a", b"aaaa", b"hello world", bytes(range(256)), noise):
            self.assertEqual(decompress(compress(data)), data)

    def test_shrinks_skewed_data(self):
        data = b"a" * 9000 + b"b" * 1000
        self.assertLess(len(compress(data)), len(data) // 3)

    def test_rejects_damaged_input(self):
        with self.assertRaises(ValueError):
            decompress(b"xx")
        with self.assertRaises(ValueError):
            decompress(compress(b"hello world")[:-1])


if __name__ == "__main__":
    unittest.main()
