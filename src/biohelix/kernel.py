"""Kernel. Capabilities withhold reports. They never un-book a residual."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from .audit import chain
from .constants import (
    CAPABILITIES,
    DISCLAIMER,
    FORBIDDEN_CALLS,
    HELIX_BP_PER_TURN,
    KAPPA_BASE,
    PHI_SCALE,
    SMALL_EFFECT_R,
    TRANSVERSION_R,
    VERSION,
)
from .errors import CharterFail, ScaleError
from .klein import dichotomy_bits, map_between
from .residual import clamp_unit, clears, contain_r, finite, kappa_at, resz_pack
from .sequence import canon_base, complement_sequence, helix_turn

_CLINICAL_KEYS = {"classification", "diagnosis", "pathogenic", "call"}


def _reject_label(value: object) -> None:
    if not isinstance(value, str):
        return
    key = value.strip().lower().replace(" ", "_").replace("-", "_")
    if key in FORBIDDEN_CALLS:
        raise CharterFail("clinical labels are refused")


def normalize_caps(caps: Mapping[str, bool] | None) -> dict[str, bool]:
    out = {name: True for name in CAPABILITIES}
    if not caps:
        return out
    for name, enabled in caps.items():
        if name not in out:
            raise CharterFail(f"unknown capability: {name}")
        out[name] = bool(enabled)
    return out


def _q(value: float) -> float:
    return round(float(value), 10)


@dataclass
class Site:
    index: int
    query: str
    observed: str
    map: str
    kind: str
    R: float
    recovered: float
    leftover: float
    kappa: float
    accepted: bool
    booked: bool
    unseated: bool
    theta: int
    helix_turn: float | None
    small_effect: bool

    def audit_record(self) -> dict[str, object]:
        return {
            "i": self.index,
            "q": self.query,
            "o": self.observed,
            "m": self.map,
            "k": self.kind,
            "R": _q(self.R),
            "recovered": _q(self.recovered),
            "leftover": _q(self.leftover),
            "kappa": _q(self.kappa),
            "accepted": self.accepted,
            "booked": self.booked,
            "unseated": self.unseated,
            "theta": self.theta,
        }


@dataclass
class Report:
    version: str
    disclaimer: str
    mode: str
    scale: str
    kappa: float
    background_z: float
    environment_g: float
    sites: list[Site]
    channels: dict[str, int]
    dichotomies: dict[str, int]
    path_sum: float | None
    resz: dict[str, object] | None
    codon_rollups: list[dict[str, object]]
    lanes: dict[str, dict[str, object]]
    audit: str
    helix_bp_per_turn: float
    host_annotation: str | None = None
    extra: dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return {
            "version": self.version,
            "disclaimer": self.disclaimer,
            "mode": self.mode,
            "scale": self.scale,
            "kappa": _q(self.kappa),
            "background_z": _q(self.background_z),
            "environment_g": _q(self.environment_g),
            "host_annotation": self.host_annotation,
            "sites": [s.audit_record() | {"helix_turn": None if s.helix_turn is None else _q(s.helix_turn)} for s in self.sites],
            "channels": self.channels,
            "dichotomies": self.dichotomies,
            "path_sum": None if self.path_sum is None else _q(self.path_sum),
            "resz": self.resz,
            "codon_rollups": self.codon_rollups,
            "lanes": self.lanes,
            "audit": self.audit,
            "helix_bp_per_turn": self.helix_bp_per_turn,
        }


def _signal(query: str, observed: str, mode: str, small: bool, override: float | None) -> tuple[str, str, float, float]:
    """Return map, kind, posted R, base recovered."""
    q = canon_base(query)
    o = canon_base(observed)
    if q is None or o is None:
        return "", "unseated", 0.0, 0.0
    m = map_between(q, o)
    if mode == "strand" and m == "C":
        bonds = 3.0 if q in ("G", "C") else 2.0
        return m, "pair", 0.0, bonds / 3.0
    if mode == "allele" and m == "id":
        return m, "identity", 0.0, 0.0
    posted = SMALL_EFFECT_R if m == "tau" else TRANSVERSION_R
    if small:
        posted = SMALL_EFFECT_R
    if override is not None and mode == "allele":
        posted = contain_r(override)
    return m, "variant" if mode == "allele" else "mismatch", posted, posted


def interpret(
    sequence: str,
    partner: str | None = None,
    *,
    mode: str = "strand",
    scale: str = "base",
    background_z: float = 0.0,
    environment_g: float = 0.0,
    context_credit: float = 0.0,
    reg_credit: float = 0.0,
    splice_delta: float | None = None,
    posted_override: float | None = None,
    capabilities: Mapping[str, bool] | None = None,
    host_annotation: str | None = None,
    small_effect: tuple[bool, ...] | None = None,
    **extra: object,
) -> Report:
    """Post every site under one residual call.

    Strand mode scores pairing against the mate (default: the complement).
    Allele mode scores ref→alt. Background reseats the floor only in allele mode.
    """
    banned = set(extra) & _CLINICAL_KEYS
    if banned:
        raise CharterFail("clinical labels are refused")
    for value in extra.values():
        _reject_label(value)
    _reject_label(host_annotation)
    if mode not in ("strand", "allele"):
        raise CharterFail(f"unknown mode: {mode}")
    if scale not in PHI_SCALE:
        raise ScaleError(f"unknown scale: {scale}")
    if splice_delta is not None:
        finite("splice_delta", splice_delta)

    caps = normalize_caps(capabilities)
    if not caps["BOOK"]:
        raise CharterFail("BOOK cannot be turned off")

    scale_used = scale if caps["SCALE"] else "base"
    z_used = background_z if (caps["MEDICAL"] and mode == "allele") else 0.0
    kappa = kappa_at(scale_used, z_used)
    gee = clamp_unit(environment_g)
    context = max(0.0, finite("context_credit", context_credit)) if caps["PAIR"] else 0.0
    regulatory = max(0.0, finite("reg_credit", reg_credit)) if caps["BIO"] else 0.0
    amplify = (context + regulatory) * (1.0 - gee)

    if mode == "strand" and partner is None:
        partner = complement_sequence(sequence)
    if partner is None:
        raise CharterFail("allele mode requires the alternate sequence")
    if len(partner) != len(sequence):
        raise CharterFail("partner length must match the sequence")
    if posted_override is not None and len(sequence) != 1:
        raise CharterFail("posted R override is for a single site")

    sites: list[Site] = []
    channels = {"id": 0, "C": 0, "tau": 0, "tauC": 0, "unseated": 0}
    dichotomies = {"transition": 0, "steric_RY": 0, "hydrogen_WS": 0}
    booked_chunks: list[float] = []

    for i, (q_raw, o_raw) in enumerate(zip(sequence, partner)):
        small = (q_raw.isalpha() and q_raw.islower()) or (o_raw.isalpha() and o_raw.islower())
        if small_effect is not None and i < len(small_effect):
            small = small or small_effect[i]
        m, kind, posted, base = _signal(q_raw, o_raw, mode, small, posted_override)
        turn = helix_turn(i) if caps["HELIX"] else None
        if kind == "unseated":
            channels["unseated"] += 1
            sites.append(
                Site(i, q_raw, o_raw, "", "unseated", 0.0, 0.0, 0.0, kappa, False, False, True, 0, turn, small)
            )
            continue
        q = canon_base(q_raw)
        o = canon_base(o_raw)
        assert q is not None and o is not None
        channels[m] += 1
        d_ws, d_ry = dichotomy_bits(q, o)
        if m == "tau":
            dichotomies["transition"] += 1
        if d_ry:
            dichotomies["steric_RY"] += 1
        if d_ws:
            dichotomies["hydrogen_WS"] += 1
        if kind == "pair":
            pair_kappa = KAPPA_BASE * (PHI_SCALE[scale_used] if scale_used in PHI_SCALE else 1.0)
            # Pairing is not penetrance. Background does not reseat it. Amplify may still add.
            recovered = base + amplify
            accepted = clears(recovered, pair_kappa)
            booked = not accepted
            leftover = 0.0 if accepted else max(0.0, 1.0 - base)
            site_kappa = pair_kappa
        elif kind == "identity":
            recovered = 0.0
            accepted = False
            booked = False
            leftover = 0.0
            site_kappa = kappa
        else:
            recovered = base + amplify
            accepted = clears(recovered, kappa)
            booked = not accepted
            leftover = 0.0 if accepted else posted
            site_kappa = kappa
        if booked:
            booked_chunks.append(leftover)
        sites.append(
            Site(
                i, q_raw, o_raw, m, kind, posted, recovered, leftover, site_kappa,
                accepted, booked, False, 1 if accepted else 0, turn, small,
            )
        )

    raw_path = sum(booked_chunks)
    resz: dict[str, object] | None = None
    path_sum: float | None
    if caps["POLY"]:
        path_sum = raw_path
        if splice_delta is not None and caps["RESZ"] and caps["BIO"]:
            kept, packed = resz_pack(raw_path, float(splice_delta))
            resz = {
                "kept": kept,
                "before": _q(raw_path),
                "packed": _q(packed),
                "stage": _q(float(splice_delta)),
            }
            if kept:
                path_sum = packed
    else:
        path_sum = None
    if path_sum is not None:
        path_sum = _q(path_sum)

    rollups = _codon_rollups(sites, kappa)
    lanes = _lanes(caps, sites, path_sum, resz, z_used if caps["MEDICAL"] else None, kappa, mode)
    audit = chain([site.audit_record() for site in sites] + [{"path": None if path_sum is None else _q(path_sum)}])
    return Report(
        version=VERSION,
        disclaimer=DISCLAIMER,
        mode=mode,
        scale=scale_used,
        kappa=kappa,
        background_z=z_used if mode == "allele" else 0.0,
        environment_g=gee,
        sites=sites,
        channels=channels,
        dichotomies=dichotomies,
        path_sum=path_sum,
        resz=resz,
        codon_rollups=rollups,
        lanes=lanes,
        audit=audit,
        helix_bp_per_turn=HELIX_BP_PER_TURN,
        host_annotation=host_annotation,
    )


def _codon_rollups(sites: list[Site], kappa: float) -> list[dict[str, object]]:
    rollups: list[dict[str, object]] = []
    for start in range(0, len(sites), 3):
        chunk = sites[start : start + 3]
        if len(chunk) < 3 or any(s.unseated for s in chunk):
            rollups.append({"start": start, "complete": False, "accepted": False, "booked": False})
            continue
        mean = sum(s.recovered for s in chunk) / 3.0
        accepted = clears(mean, kappa)
        rollups.append(
            {
                "start": start,
                "complete": True,
                "recovered": _q(mean),
                "kappa": _q(kappa),
                "accepted": accepted,
                "booked": not accepted,
            }
        )
    return rollups


def _lanes(caps, sites, path_sum, resz, z_used, kappa, mode) -> dict[str, dict[str, object]]:
    n_booked = sum(1 for s in sites if s.booked)
    n_accepted = sum(1 for s in sites if s.accepted)
    n_unseated = sum(1 for s in sites if s.unseated)
    genetic: dict[str, object]
    if caps["GENETIC"]:
        genetic = {
            "withheld": False,
            "n_booked": n_booked,
            "n_accepted": n_accepted,
            "n_unseated": n_unseated,
            "path_sum": None if path_sum is None else _q(path_sum),
        }
    else:
        genetic = {"withheld": True}
    if caps["BIO"]:
        bio: dict[str, object] = {"withheld": False, "resz": resz}
    else:
        bio = {"withheld": True}
    if caps["MEDICAL"]:
        if mode != "allele":
            envelope = "not_applied"
        elif n_booked and not n_accepted:
            envelope = "booked"
        elif n_accepted and not n_booked:
            envelope = "accepted"
        elif n_accepted and n_booked:
            envelope = "mixed"
        else:
            envelope = "empty"
        medical: dict[str, object] = {
            "withheld": False,
            "background_z": None if z_used is None else _q(z_used),
            "kappa": _q(kappa),
            "envelope": envelope,
            "note": "floor reseat only; not a diagnosis",
        }
    else:
        medical = {"withheld": True}
    return {"GENETIC": genetic, "BIO": bio, "MEDICAL": medical}


def interpret_variant(ref: str, alt: str, *, R: float | None = None, **kwargs: object) -> Report:
    """One allele. R, when given, is a host magnitude, clamped to [0, 1]."""
    return interpret(ref, alt, mode="allele", posted_override=R, **kwargs)


def interpret_fasta(text: str, **kwargs: object) -> list[Report]:
    from .sequence import parse_fasta

    reports = []
    for record in parse_fasta(text):
        reports.append(
            interpret(
                record.body,
                mode="strand",
                small_effect=record.small_effect,
                host_annotation=record.header or None,
                **kwargs,
            )
        )
    return reports
