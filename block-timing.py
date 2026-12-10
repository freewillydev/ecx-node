"""Measure ECX header timestamp gaps and rolling block-window spans."""
import argparse
from bisect import bisect_right
import hashlib
import json
import socket
import ssl
import statistics
import struct
from datetime import datetime, timezone
from pathlib import Path

HOST = "explorer.ecash.ninja"
BASE = 973727
WIDTH = 80


def download(file, end):
    context = ssl.create_default_context()
    with context.wrap_socket(socket.create_connection((HOST, 50002), timeout=20),
                             server_hostname=HOST) as connection:
        with connection.makefile("rwb") as stream:
            def call(method, *params):
                stream.write(json.dumps({"id": 1, "method": method, "params": params}).encode() + b"\n")
                stream.flush()
                return json.loads(stream.readline())["result"]

            call("server.version", "ecx-lightning-timing", "1.4")
            tip = call("blockchain.headers.subscribe")
            stop = tip["height"] if end is None else end
            if not BASE < stop <= tip["height"]:
                raise ValueError("requested end height is outside the available range")
            expected_tip = tip["hex"] if end is None else call("blockchain.block.header", stop)
            headers = bytearray()
            for first in range(BASE, stop + 1, 2016):
                count = min(2016, stop + 1 - first)
                batch = call("blockchain.block.headers", first, count)
                raw = bytes.fromhex(batch["hex"])
                if batch["count"] != count or len(raw) != count * WIDTH:
                    raise ValueError(f"incomplete batch at {first}")
                headers.extend(raw)
            if headers[-WIDTH:].hex() != expected_tip:
                raise ValueError("tip changed during capture")
    file.write_bytes(headers)


def hash_header(header):
    return hashlib.sha256(hashlib.sha256(header).digest()).digest()


def distribution(values):
    cuts = statistics.quantiles(values, n=100, method="inclusive")
    return dict(min=min(values), p01=cuts[0], p05=cuts[4], p50=cuts[49],
                p95=cuts[94], p99=cuts[98], max=max(values))


def summarize(raw):
    if len(raw) % WIDTH or len(raw) <= WIDTH:
        raise ValueError("need contiguous 80-byte headers from the fork parent")
    headers = [raw[i:i+WIDTH] for i in range(0, len(raw), WIDTH)]
    hashes = list(map(hash_header, headers))
    if any(header[4:36] != previous for header, previous in zip(headers[1:], hashes)):
        raise ValueError("broken header linkage")
    if hashes[0][::-1].hex() != "0000000000000000000132b722697381ee70f3c565ed8c2168ef68d54e3b4f04":
        raise ValueError("unexpected fork parent")
    for height, (header, digest) in enumerate(zip(headers, hashes), BASE):
        compact = struct.unpack_from("<I", header, 72)[0]
        exponent, mantissa = compact >> 24, compact & 0x7fffff
        target = mantissa * 256 ** (exponent - 3) if exponent >= 3 else mantissa >> (8 * (3 - exponent))
        if compact & 0x800000 or not 0 < target < 2**256 or int.from_bytes(digest, "little") > target:
            raise ValueError(f"invalid header proof of work at {height}")
    times = [struct.unpack_from("<I", header, 68)[0] for header in headers]
    gaps = [last - first for first, last in zip(times, times[1:])]
    mtp = [int(statistics.median(times[i-10:i+1])) for i in range(10, len(times))]
    spans = {}
    median_time_spans = {}
    for n in (18, 34, 40, 72, 144, 2016):
        sample = [last - first for first, last in zip(times, times[n:])]
        spans[n] = distribution(sample)
        median_time_spans[n] = distribution([last - first for first, last in zip(mtp, mtp[n:])])
        spans[n]["min_end_height"] = BASE + n + sample.index(min(sample))
        spans[n]["max_end_height"] = BASE + n + sample.index(max(sample))
    mtp_advances = {
        seconds: max(bisect_right(mtp, start + seconds) - 1 - index
                     for index, start in enumerate(mtp))
        for seconds in (30, 60, 240, 300, 600, 900, 3600)
    }
    return dict(base=BASE, tip=BASE+len(gaps), base_hash=hashes[0][::-1].hex(),
                tip_hash=hashes[-1][::-1].hex(), first_fork_time=datetime.fromtimestamp(times[1], timezone.utc).isoformat(),
                tip_time=datetime.fromtimestamp(times[-1], timezone.utc).isoformat(),
                gaps=len(gaps), mean=statistics.mean(gaps), seconds=distribution(gaps),
                longest_gap_end_height=BASE+1+gaps.index(max(gaps)),
                counts={str(bound): sum(gap <= bound for gap in gaps) for bound in
                        (-1, 0, 60, 300, 600, 1800, 3600, 21600, 43200)},
                window_seconds=spans, mtp_window_seconds=median_time_spans,
                max_mtp_height_advance=mtp_advances)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("headers", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--end", type=int, help="pin the download to this height")
    args = parser.parse_args()
    if args.download:
        download(args.headers, args.end)
    print(json.dumps(summarize(args.headers.read_bytes()), indent=2))
