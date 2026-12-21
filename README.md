# huffman-compressor

By William Lovequist

Lossless file compression with Huffman coding.

Python 3.8+, no dependencies.

```bash
python3 huffman.py compress notes.txt notes.huff
python3 huffman.py decompress notes.huff restored.txt
python3 -m unittest
```

## Limits
Each file carries a 1 KB frequency table, so very small files get bigger. Files are read fully into memory, and already compressed formats will not shrink.

## License

[MIT](LICENSE)
