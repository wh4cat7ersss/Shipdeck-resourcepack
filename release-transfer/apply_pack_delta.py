import gzip
import hashlib
from pathlib import Path
import struct
import sys

old = Path(sys.argv[1]).read_bytes()
output = Path(sys.argv[2])
with gzip.open(Path(__file__).with_name('pack.delta.gz'), 'rb') as patch:
    assert hashlib.sha256(old).digest() == patch.read(32)
    expected = patch.read(32)
    with output.open('wb') as result:
        while opcode := patch.read(1):
            if opcode == b'A':
                size, = struct.unpack('<I', patch.read(4))
                block = patch.read(size)
                assert len(block) == size
            elif opcode == b'C':
                offset, size = struct.unpack('<II', patch.read(8))
                block = old[offset:offset + size]
                assert len(block) == size
            else:
                raise ValueError(f'Unexpected transfer opcode: {opcode}')
            result.write(block)
with output.open('rb') as stream:
    assert hashlib.file_digest(stream, 'sha256').digest() == expected
