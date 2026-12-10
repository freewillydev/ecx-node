"""Check local slot-24 blocks and synthetic extension framing without a build."""
import argparse
import io
import struct
import sys
from pathlib import Path

MAGIC = bytes.fromhex("ec0a7408")
WITHDRAWAL = 0x40000000
BMM = 1 << 20
GENESIS = "339338fc0b0bb0335be328093701858361cfdaad31928825727113f402cc6f68"
BLOCK_ONE = "9fdf2f901152d54359b89bd7acd314739d96168de70fd019defcaa2448762225"


def read_exact(stream, size):
    data = stream.read(size)
    if len(data) != size:
        raise ValueError("truncated block")
    return data


def decode(raw, messages):
    """Model the CLN patch's signed-header path and use Elements' tx codec."""
    stream = io.BytesIO(raw)
    fixed = read_exact(stream, 68)
    version = struct.unpack_from("<I", fixed)[0]
    if version & (1 << 31):
        raise ValueError("this check covers slot 24's signed-header format")
    commitments = read_exact(stream, 32 * (bool(version & WITHDRAWAL) + bool(version & BMM)))
    time_height = read_exact(stream, 8)
    challenge_start = stream.tell()
    read_exact(stream, messages.deser_compact_size(stream))
    challenge = raw[challenge_start:stream.tell()]
    read_exact(stream, messages.deser_compact_size(stream))  # Solution, outside hash.
    tx_start = stream.tell()
    transactions = messages.deser_vector(stream, messages.CTransaction)
    if messages.ser_vector(transactions, "serialize_with_witness") != raw[tx_start:stream.tell()]:
        raise ValueError("noncanonical or truncated transactions")
    tx_hashes = [messages.hash256(tx.serialize_without_witness()) for tx in transactions]
    if messages.CBlock.get_merkle_root(tx_hashes) != int.from_bytes(fixed[36:68], "little"):
        raise ValueError("transaction Merkle root mismatch")
    proof_start = stream.tell()
    if version & BMM:
        length = messages.deser_compact_size(stream)
        if raw[proof_start:stream.tell()] != messages.ser_compact_size(length):
            raise ValueError("noncanonical proof size")
        if length != len(raw) - stream.tell():
            raise ValueError("wrong proof size")
        read_exact(stream, length)
    if stream.read(1):
        raise ValueError("unparsed tail")
    digest = messages.hash256(fixed + commitments + time_height + challenge)
    return digest[::-1].hex(), fixed[4:36][::-1].hex(), len(transactions)


def read_blocks(directory):
    key = (directory / "xor.dat").read_bytes()
    with (directory / "blk00000.dat").open("rb") as file:
        def read(size):
            offset = file.tell()
            return bytes(value ^ key[(offset + i) % len(key)]
                         for i, value in enumerate(read_exact(file, size)))
        for _ in range(2):
            magic, length = struct.unpack("<4sI", read(8))
            if magic != MAGIC or not 76 < length <= 64 * 1024:
                raise ValueError("unexpected slot-24 block record")
            yield read(length)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elements_source", type=Path)
    parser.add_argument("blocks_directory", type=Path)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.elements_source / "test/functional"))
    from test_framework import messages

    genesis, block_one = read_blocks(args.blocks_directory)
    assert decode(genesis, messages) == (GENESIS, "0" * 64, 1)
    assert decode(block_one, messages) == (BLOCK_ONE, GENESIS, 3)
    assert struct.unpack_from("<I", block_one)[0] == 0x20000000

    # Reuse real block one's transaction payload, reframe only the header/body.
    # Its signed challenge is one byte and its solution vector is empty.
    assert block_one[76:79] == b"\x01\x51\x00"
    withdrawal = bytes.fromhex("9a" * 32)
    body = bytes(range(253))
    proof_hash = messages.hash256(body)
    cases = (
        (WITHDRAWAL, withdrawal, b""),
        (BMM, proof_hash, messages.ser_string(body)),
        (WITHDRAWAL | BMM, withdrawal + proof_hash, messages.ser_string(body)),
    )
    for flags, commitments, tail in cases:
        fixed = struct.pack("<I", 0x20000000 | flags) + block_one[4:68]
        extended = fixed + commitments + block_one[68:] + tail
        preimage = fixed + commitments + block_one[68:78]
        expected = messages.hash256(preimage)[::-1].hex()
        assert decode(extended, messages) == (expected, GENESIS, 3)
        for invalid in (extended[:-1], extended + b"\x00"):
            try:
                decode(invalid, messages)
            except (ValueError, struct.error):
                pass
            else:
                raise AssertionError("accepted a truncated or surplus block")
    print(f"Matched real slot-24 blocks {GENESIS} and {BLOCK_ONE} and their link")
    print("Passed three synthetic extension forms and six invalid framing cases")


if __name__ == "__main__":
    main()
