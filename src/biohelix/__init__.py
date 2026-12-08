"""BioHelix — constitutive context-residual ledger for sequence research."""

from .constants import DISCLAIMER, VERSION
from .kernel import interpret, interpret_fasta, interpret_variant
from .klein import apply_map, complement_map, klein_compose
from .residual import kappa_at
from .sequence import complement_sequence, parse_fasta
from .verify import run as verify_biohelix

__version__ = VERSION

__all__ = [
    "DISCLAIMER",
    "VERSION",
    "apply_map",
    "complement_map",
    "complement_sequence",
    "interpret",
    "interpret_fasta",
    "interpret_variant",
    "kappa_at",
    "klein_compose",
    "parse_fasta",
    "verify_biohelix",
]
