"""Locked constants. Four maps. No fifth face. No clinical vocabulary."""

VERSION = "0.1.0"
LOCK = "2026-12-08"

KLEIN = ("id", "C", "tau", "tauC")
BASES = ("A", "C", "G", "T")

# A=(0,0) G=(1,0) T=(0,1) C=(1,1)
# C adds (0,1): Watson-Crick. tau adds (1,0): transition. tauC adds (1,1).
KAPPA_BASE = 0.50
SMALL_EFFECT_R = 0.20
TRANSVERSION_R = 0.35
Z_CAP = 3.0
R_CAP = 1.0

# Floor reseat only. The predicate does not change with the rung.
PHI_SCALE = {
    "base": 1.0,
    "codon": 0.8,
    "gene": 0.6,
    "genome": 0.4,
}

PARTNERS = ("seq", "reg", "splice", "bg", "env")
CAPABILITIES = (
    "PAIR",
    "BOOK",
    "SCALE",
    "RESZ",
    "POLY",
    "HELIX",
    "GENETIC",
    "BIO",
    "MEDICAL",
)
LANES = ("GENETIC", "BIO", "MEDICAL")
HELIX_BP_PER_TURN = 10.5

# Refused if a caller tries to write them into a report. Not a vocabulary this ledger emits.
FORBIDDEN_CALLS = frozenset(
    {
        "pathogenic",
        "likely_pathogenic",
        "benign",
        "likely_benign",
        "vus",
        "diagnosis",
        "diagnostic",
    }
)

DISCLAIMER = (
    "BioHelix is a constitutive research ledger. "
    "Host chemistry, annotations, and scores stay given. "
    "It does not sequence, diagnose, classify pathogenicity, or replace an assay. "
    "Not a medical device."
)
