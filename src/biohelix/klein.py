"""Klein four-group on {id, C, tau, tauC}. No fifth element."""

from __future__ import annotations

from .constants import BASES, KLEIN
from .errors import CharterFail

# Bit pairs. Composition is XOR, which is the group law.
_MAP_BITS = {
    "id": (0, 0),
    "tau": (1, 0),
    "C": (0, 1),
    "tauC": (1, 1),
}
_BASE_BITS = {"A": (0, 0), "G": (1, 0), "T": (0, 1), "C": (1, 1)}
_BITS_BASE = {v: k for k, v in _BASE_BITS.items()}
_BITS_MAP = {v: k for k, v in _MAP_BITS.items()}


def require_map(name: str) -> str:
    if name not in _MAP_BITS:
        raise CharterFail(f"not a Klein element: {name}")
    return name


def klein_compose(a: str, b: str) -> str:
    """Right-to-left is irrelevant: the group is abelian. a then b."""
    ax, ay = _MAP_BITS[require_map(a)]
    bx, by = _MAP_BITS[require_map(b)]
    return _BITS_MAP[((ax ^ bx), (ay ^ by))]


def complement_map(m: str) -> str:
    """Complement is right-composition with C. C∘C = id."""
    return klein_compose(m, "C")


def apply_map(base: str, m: str) -> str:
    if base not in _BASE_BITS:
        raise CharterFail(f"not a base: {base}")
    require_map(m)
    x, y = _BASE_BITS[base]
    dx, dy = _MAP_BITS[m]
    return _BITS_BASE[((x ^ dx), (y ^ dy))]


def map_between(a: str, b: str) -> str:
    """Unique element m with m(a) = b."""
    if a not in _BASE_BITS or b not in _BASE_BITS:
        raise CharterFail("map_between requires seated bases")
    ax, ay = _BASE_BITS[a]
    bx, by = _BASE_BITS[b]
    return _BITS_MAP[((ax ^ bx), (ay ^ by))]


def dichotomy_bits(a: str, b: str) -> tuple[int, int]:
    """(d_WS, d_RY). WS is the weak/strong bit. RY is the purine/pyrimidine bit."""
    ax, ay = _BASE_BITS[a]
    bx, by = _BASE_BITS[b]
    return (ax ^ bx, ay ^ by)


def klein_table() -> dict[str, dict[str, str]]:
    return {a: {b: klein_compose(a, b) for b in KLEIN} for a in KLEIN}


def seated(base: str) -> bool:
    return base in BASES
