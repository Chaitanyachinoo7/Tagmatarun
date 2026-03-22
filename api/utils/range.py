from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ByteRange:
    start: int
    end: int

    @property
    def length(self) -> int:
        return self.end - self.start + 1


def parse_range_header(range_header: str, total_size: int) -> ByteRange:
    if total_size < 0:
        raise ValueError("invalid size")
    if not range_header:
        raise ValueError("missing range")
    if not range_header.startswith("bytes="):
        raise ValueError("unsupported range unit")
    spec = range_header[len("bytes=") :].strip()
    if "," in spec:
        raise ValueError("multiple ranges not supported")
    if "-" not in spec:
        raise ValueError("invalid range")
    left, right = spec.split("-", 1)
    left = left.strip()
    right = right.strip()
    if left == "" and right == "":
        raise ValueError("invalid range")
    if left == "":
        suffix_len = int(right)
        if suffix_len <= 0:
            raise ValueError("invalid suffix")
        if suffix_len > total_size:
            suffix_len = total_size
        start = total_size - suffix_len
        end = total_size - 1
        return ByteRange(start=start, end=end)
    start = int(left)
    if start < 0:
        raise ValueError("invalid start")
    if right == "":
        end = total_size - 1
    else:
        end = int(right)
    if start >= total_size:
        raise ValueError("range not satisfiable")
    if end < start:
        raise ValueError("invalid end")
    if end >= total_size:
        end = total_size - 1
    return ByteRange(start=start, end=end)

