"""Battery. Each check raises on failure. The CLI and pytest run the same list."""

from __future__ import annotations

from dataclasses import dataclass

from .constants import DISCLAIMER, FORBIDDEN_CALLS, HELIX_BP_PER_TURN, KAPPA_BASE, Z_CAP
from .errors import CharterFail
from .kernel import interpret, interpret_fasta, interpret_variant
from .klein import KLEIN, complement_map, klein_compose, klein_table
from .residual import contain_z, kappa_at, resz_pack
from .sequence import complement_sequence, parse_fasta


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str


def _klein_closure() -> None:
    table = klein_table()
    assert set(table) == set(KLEIN)
    for row in table.values():
        assert set(row.values()) <= set(KLEIN)


def _klein_involutions() -> None:
    for m in KLEIN:
        assert klein_compose(m, m) == "id"
        assert klein_compose("id", m) == m
        assert klein_compose(m, "id") == m


def _klein_associative() -> None:
    for a in KLEIN:
        for b in KLEIN:
            for c in KLEIN:
                left = klein_compose(klein_compose(a, b), c)
                right = klein_compose(a, klein_compose(b, c))
                assert left == right


def _complement_involution() -> None:
    assert complement_sequence(complement_sequence("ACGTACGT")) == "ACGTACGT"
    assert complement_sequence(complement_sequence("ACGU")) == "ACGU"
    assert complement_sequence("ACGU") == "UGCA"
    assert complement_map("id") == "C"
    assert complement_map("C") == "id"
    assert complement_map(complement_map("tau")) == "tau"


def _complement_right() -> None:
    for m in KLEIN:
        assert complement_map(m) == klein_compose(m, "C")


def _proper_pairs() -> None:
    at = interpret("A", "T", mode="strand")
    gc = interpret("G", "C", mode="strand")
    assert at.sites[0].kind == "pair" and at.sites[0].accepted and not at.sites[0].booked
    assert gc.sites[0].accepted and gc.sites[0].recovered == 1.0
    assert at.sites[0].recovered > KAPPA_BASE
    for scale in ("base", "codon", "gene", "genome"):
        report = interpret("ACGT", complement_sequence("ACGT"), mode="strand", scale=scale)
        assert all(s.accepted and not s.booked for s in report.sites)


def _transition_books() -> None:
    report = interpret("A", "G", mode="strand")
    site = report.sites[0]
    assert site.map == "tau" and site.R == 0.20
    assert site.booked and not site.accepted
    assert site.recovered < site.kappa


def _context_and_environment() -> None:
    lifted = interpret("A", "G", mode="strand", context_credit=0.40, environment_g=0.0)
    assert lifted.sites[0].accepted and not lifted.sites[0].booked
    held = interpret("A", "G", mode="strand", context_credit=0.40, environment_g=1.0)
    assert held.sites[0].booked and not held.sites[0].accepted
    # Background reseat still clears when amplify is withheld.
    both = interpret_variant("A", "G", R=0.30, background_z=1.0, environment_g=1.0, context_credit=0.40)
    assert both.sites[0].accepted
    # Pairing is not penetrance.
    paired = interpret("A", "T", mode="strand", background_z=-1.0)
    assert paired.sites[0].accepted


def _background_reseat() -> None:
    rare = interpret_variant("A", "G", R=0.30, background_z=0.0)
    assert rare.sites[0].booked and rare.kappa == KAPPA_BASE
    aligned = interpret_variant("A", "G", R=0.30, background_z=1.0)
    assert aligned.sites[0].accepted and aligned.kappa == KAPPA_BASE * 0.5
    opposing = interpret_variant("A", "G", R=0.30, background_z=-1.0)
    assert opposing.sites[0].booked and opposing.kappa == KAPPA_BASE * 2.0
    # A default transition does not clear on one aligned SD.
    small = interpret_variant("A", "G", background_z=1.0)
    assert small.sites[0].R == 0.20 and small.sites[0].booked
    assert contain_z(100.0) == Z_CAP
    assert kappa_at("base", 100.0) == kappa_at("base", Z_CAP)


def _resz_and_path() -> None:
    booked = interpret("AAA", "GGG", mode="allele")
    assert all(s.booked for s in booked.sites)
    assert booked.path_sum == 0.60
    assert all(not s.accepted for s in booked.sites)
    kept = interpret("AAA", "GGG", mode="allele", splice_delta=0.10)
    assert kept.resz is not None and kept.resz["kept"] is True
    assert kept.path_sum == 0.50
    assert all(s.booked for s in kept.sites)
    explained = interpret("AAA", "GGG", mode="allele", splice_delta=0.60)
    assert explained.resz is not None and explained.resz["kept"] is True
    assert explained.path_sum == 0.0
    assert all(s.booked and not s.accepted for s in explained.sites)
    discarded = interpret("AAA", "GGG", mode="allele", splice_delta=1.30)
    assert discarded.resz is not None and discarded.resz["kept"] is False
    assert discarded.path_sum == 0.60
    zero = interpret("AAA", "GGG", mode="allele", splice_delta=0.0)
    assert zero.resz is not None and zero.resz["kept"] is False
    off = interpret("AAA", "GGG", mode="allele", splice_delta=0.10, capabilities={"RESZ": False})
    assert off.resz is None and off.path_sum == 0.60
    bio_off = interpret("AAA", "GGG", mode="allele", splice_delta=0.10, capabilities={"BIO": False})
    assert bio_off.resz is None and bio_off.path_sum == 0.60
    assert resz_pack(0.20, 0.05) == (True, 0.15)
    assert resz_pack(0.20, 0.20) == (True, 0.0)
    assert resz_pack(0.20, 0.50)[0] is False


def _unseated_and_fifth() -> None:
    report = interpret("ANT", complement_sequence("ANT"), mode="strand")
    assert report.sites[1].unseated and not report.sites[1].booked and not report.sites[1].accepted
    assert report.channels["unseated"] == 1
    assert report.sites[0].accepted and report.sites[2].accepted
    try:
        klein_compose("id", "X")
    except CharterFail:
        pass
    else:
        raise AssertionError("fifth map was accepted")
    identity = interpret_variant("A", "A")
    assert identity.sites[0].kind == "identity" and not identity.sites[0].booked
    same = interpret("A", "A", mode="strand")
    assert same.sites[0].kind == "mismatch" and same.sites[0].booked


def _fasta_and_case() -> None:
    records = parse_fasta(">demo header\nAC GT\n12\nacgt\nN\n")
    assert len(records) == 1
    assert records[0].header == "demo header"
    assert records[0].body == "ACGTacgtN"
    assert records[0].small_effect[4] is True
    lowered = interpret("Ag", "AA", mode="strand")
    assert lowered.sites[1].small_effect and lowered.sites[1].R == 0.20 and lowered.sites[1].booked
    paired = interpret_fasta(">x\nAC\n")
    assert all(site.accepted for site in paired[0].sites)
    tv = interpret_variant("a", "T")
    assert tv.sites[0].map == "C" and tv.sites[0].R == 0.20 and tv.sites[0].booked


def _scale_ladder() -> None:
    outcomes = {}
    for scale in ("base", "codon", "gene", "genome"):
        report = interpret_variant("A", "C", scale=scale)
        outcomes[scale] = (report.sites[0].booked, report.kappa)
    assert outcomes["base"][0] is True
    assert outcomes["codon"][0] is True
    assert outcomes["gene"][0] is False
    assert outcomes["genome"][0] is False
    assert outcomes["genome"][1] < outcomes["gene"][1] < outcomes["codon"][1] < outcomes["base"][1]
    forced = interpret_variant("A", "C", scale="genome", capabilities={"SCALE": False})
    assert forced.scale == "base" and forced.sites[0].booked
    # A default transition does not clear on the genome rung. Strict floor.
    tiny = interpret_variant("A", "G", scale="genome")
    assert tiny.sites[0].booked and tiny.sites[0].R == 0.20
    roll = interpret("ATG", "ACG", mode="allele")
    assert roll.sites[0].kind == "identity" and roll.sites[1].booked and roll.sites[2].kind == "identity"
    assert roll.codon_rollups[0]["complete"] is True
    assert roll.codon_rollups[0]["booked"] is True
    partial = interpret_variant("A", "G")
    assert partial.codon_rollups[0]["complete"] is False


def _channels_and_helix() -> None:
    report = interpret("ACGT", "AGCT", mode="allele")
    assert report.channels == {"id": 2, "C": 2, "tau": 0, "tauC": 0, "unseated": 0}
    assert report.dichotomies["steric_RY"] == 2
    assert report.dichotomies["hydrogen_WS"] == 0
    assert report.dichotomies["transition"] == 0
    step = interpret_variant("A", "G")
    assert step.dichotomies["transition"] == 1
    assert step.dichotomies["hydrogen_WS"] == 1
    assert step.dichotomies["steric_RY"] == 0
    assert step.sites[0].helix_turn == 0.0
    phase = interpret("A" * 21, "C" * 21, mode="allele")
    assert phase.sites[21 - 1].helix_turn == 20 / HELIX_BP_PER_TURN
    hidden = interpret_variant("A", "G", capabilities={"HELIX": False})
    assert hidden.sites[0].helix_turn is None
    assert hidden.sites[0].booked is True


def _audit() -> None:
    a = interpret("ACGT", "AGGT", mode="allele")
    b = interpret("ACGT", "AGGT", mode="allele")
    assert a.audit == b.audit and len(a.audit) == 16
    c = interpret("ACGT", "AGTT", mode="allele")
    assert c.audit != a.audit


def _fail_closed() -> None:
    try:
        interpret_variant("A", "G", classification="pathogenic")
    except CharterFail:
        pass
    else:
        raise AssertionError("pathogenic label was accepted")
    try:
        interpret_variant("A", "G", host_annotation="diagnosis")
    except CharterFail:
        pass
    else:
        raise AssertionError("diagnosis annotation was accepted")
    report = interpret_variant("A", "G", R=0.30, background_z=1.0)
    blob_values = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            assert "classification" not in node
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
        elif isinstance(node, str):
            blob_values.append(node)

    walk(report.to_dict())
    for value in blob_values:
        assert value.strip().lower().replace(" ", "_") not in FORBIDDEN_CALLS
    assert report.disclaimer == DISCLAIMER
    med_off = interpret_variant("A", "G", R=0.30, background_z=1.0, capabilities={"MEDICAL": False})
    assert med_off.lanes["MEDICAL"]["withheld"] is True
    assert med_off.sites[0].booked is True
    bio_off = interpret_variant("A", "G", reg_credit=0.40, capabilities={"BIO": False})
    assert bio_off.sites[0].booked is True
    pair_off = interpret("A", "G", mode="strand", context_credit=0.40, capabilities={"PAIR": False})
    assert pair_off.sites[0].booked is True
    poly_off = interpret("AAA", "GGG", mode="allele", capabilities={"POLY": False})
    assert poly_off.path_sum is None
    assert all(s.booked for s in poly_off.sites)
    genetic_off = interpret_variant("A", "G", capabilities={"GENETIC": False})
    assert genetic_off.lanes["GENETIC"]["withheld"] is True
    assert genetic_off.sites[0].booked is True
    try:
        interpret_variant("A", "G", capabilities={"BOOK": False})
    except CharterFail:
        pass
    else:
        raise AssertionError("BOOK was allowed to turn off")
    note = interpret_variant("A", "G", host_annotation="cohort-3")
    assert note.host_annotation == "cohort-3"
    assert note.lanes["MEDICAL"]["note"].startswith("floor reseat only")


def checks() -> list[tuple[str, callable]]:
    return [
        ("klein_closure", _klein_closure),
        ("klein_involutions", _klein_involutions),
        ("klein_associativity", _klein_associative),
        ("complement_involution", _complement_involution),
        ("complement_right_composition", _complement_right),
        ("proper_pairs", _proper_pairs),
        ("transition_books_at_base", _transition_books),
        ("context_lift_and_environment_gate", _context_and_environment),
        ("background_reseat", _background_reseat),
        ("resz_and_path_sum", _resz_and_path),
        ("unseated_and_no_fifth_face", _unseated_and_fifth),
        ("fasta_case_and_small_effect", _fasta_and_case),
        ("scale_ladder", _scale_ladder),
        ("channels_and_helix", _channels_and_helix),
        ("audit_reproducibility", _audit),
        ("fail_closed", _fail_closed),
    ]


def run() -> list[Check]:
    results: list[Check] = []
    for name, fn in checks():
        try:
            fn()
        except Exception as exc:  # battery must report, not hide
            results.append(Check(name, False, f"{type(exc).__name__}: {exc}"))
        else:
            results.append(Check(name, True, "ok"))
    return results


def all_passed(results: list[Check] | None = None) -> bool:
    return all(item.passed for item in (results if results is not None else run()))
