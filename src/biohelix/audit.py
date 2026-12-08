"""Reproducibility chain. FNV-1a 64. Not a security MAC and not an authorization."""

from __future__ import annotations

import json
from typing import Iterable, Mapping

_OFFSET = 14695981039346656037
_PRIME = 1099511628211
_MASK = 0xFFFFFFFFFFFFFFFF


def fnv1a64(data: bytes) -> int:
    h = _OFFSET
    for byte in data:
        h ^= byte
        h = (h * _PRIME) & _MASK
    return h


def canonical(record: Mapping) -> str:
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def chain(records: Iterable[Mapping]) -> str:
    prev = "0" * 16
    for record in records:
        payload = (prev + "|" + canonical(record)).encode("utf-8")
        prev = f"{fnv1a64(payload):016x}"
    return prev
