"""Fail-closed errors. A refused call does not become a result."""


class BioHelixError(Exception):
    """Base error."""


class CharterFail(BioHelixError):
    """Fifth face, clinical label, or non-finite residual. Nothing is emitted."""


class ScaleError(BioHelixError):
    """Unknown scale rung."""
