"""FASTA, complement, helix phase. U is the RNA image of T, not a fifth base."""

from __future__ import annotations

from dataclasses import dataclass

from .constants import HELIX_BP_PER_TURN
from .klein import apply_map


def _is_rna_letter(letter: str) -> bool:
    return letter in ("U", "u")


def canon_base(letter: str) -> str | None:
    if letter in ("A", "a", "C", "c", "G", "g"):
        return letter.upper()
    if letter in ("T", "t", "U", "u"):
        return "T"
    return None


def complement_letter(letter: str) -> str:
    """Right action by C. Case and U/T are preserved. N stays N. Anything else stays put."""
    if letter in ("N", "n"):
        return letter
    rna = _is_rna_letter(letter)
    key = canon_base(letter)
    if key is None:
        return letter
    out = apply_map(key, "C")
    if rna and out == "T":
        out = "U"
    return out if letter.isupper() else out.lower()


def complement_sequence(sequence: str) -> str:
    """Complement is the right action by C.

    A single U or u marks the string as RNA, so a complement that would be T is written U.
    U is the RNA image of T, not a fifth base. N is unchanged.
    """
    rna = any(ch in ("U", "u") for ch in sequence)
    out: list[str] = []
    for ch in sequence:
        letter = complement_letter(ch)
        if rna and letter in ("T", "t"):
            letter = "U" if letter.isupper() else "u"
        out.append(letter)
    return "".join(out)


@dataclass(frozen=True)
class FastaRecord:
    header: str
    body: str
    small_effect: tuple[bool, ...]


def parse_fasta(text: str) -> list[FastaRecord]:
    """Strip headers, whitespace, and digits. Keep letters in order, including N and unexpected symbols.

    Unexpected symbols are not dropped, so a later index is not silently shifted.
    Lowercase letters are the small-effect mask.
    """
    records: list[FastaRecord] = []
    header: str | None = None
    chunks: list[str] = []

    def flush() -> None:
        nonlocal header, chunks
        if header is None and not chunks:
            return
        raw = "".join(chunks)
        letters = []
        small = []
        for ch in raw:
            if ch.isspace() or ch.isdigit():
                continue
            letters.append(ch)
            small.append(ch.isalpha() and ch.islower())
        records.append(
            FastaRecord(
                header="" if header is None else header,
                body="".join(letters),
                small_effect=tuple(small),
            )
        )
        header = None
        chunks = []

    for line in text.splitlines():
        if line.startswith(">"):
            flush()
            header = line[1:].strip()
            chunks = []
        elif line.startswith(";"):
            continue
        else:
            chunks.append(line)
    flush()
    return records


def helix_turn(index: int) -> float:
    """Polymer coordinate. 10.5 bp per turn. Not a map."""
    return index / HELIX_BP_PER_TURN
