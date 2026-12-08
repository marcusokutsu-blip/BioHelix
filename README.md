# BioHelix

Constitutive context-residual ledger for genetic, biological, and medical **research**.

Sequence pairing is the base lane. A variant is the same residual call posted against a partner: local sequence, a regulatory credit, a splice stage, a polygenic background, or an environment gradient. The kernel books whatever does not clear the floor. It does not classify pathogenicity and it does not diagnose.

Locked 8 December 2026. Version 0.1.0.

**Not a sequencer. Not a classifier. Not a medical device.**

Host chemistry, annotations, and scores stay given. Quadratic Relativity is not used to derive molecular biology. Four Klein maps. No fifth face.

## Install

Python ≥ 3.10. No runtime dependencies.

```bash
pip install -e ".[dev]"
python -m biohelix --verify
pytest -q
```

## One call

```python
from biohelix import interpret_variant, interpret, DISCLAIMER

# Transition. Posted R = 0.20. Base floor κ = 0.50. Booked.
interpret_variant("A", "G")

# Same magnitude does not clear on one aligned SD (floor halves to 0.25).
interpret_variant("A", "G", background_z=1.0)

# A given residual of 0.30 books at the base floor and clears when the
# aligned background halves it. The opposing score doubles the floor and books.
interpret_variant("A", "G", R=0.30, background_z=0)
interpret_variant("A", "G", R=0.30, background_z=1)
interpret_variant("A", "G", R=0.30, background_z=-1)
```

```bash
python -m biohelix --variant A/G --r 0.30 --background 1
python -m biohelix --fasta examples/demo.fa
```

`DISCLAIMER` is on every report.

## What the lanes answer

| Lane | Partner | What changes | What does not |
|---|---|---|---|
| Genetic | allele or mate (`seq`) | map, scale floor, channel tallies | the predicate |
| Biological | regulatory credit, splice stage | amplify, ResZ pack of the path | individual booked bits |
| Medical | background score | floor only, allele mode | pairing chemistry |

The predicate is strict: recovered **>** κ. Equal to the floor stays booked.

## Floor

κ = 0.50 × Φ(scale) × 2^(−z)

| Scale | Φ | κ at z = 0 |
|---|---|---|
| base | 1.0 | 0.50 |
| codon | 0.8 | 0.40 |
| gene | 0.6 | 0.30 |
| genome | 0.4 | 0.20 |

z is a host score in SD, used only in allele mode. z = +1 (aligned) halves the floor. z = −1 (opposing) doubles it. z is contained to ±3. Environment G does not move this floor. G gates amplify.

## Posted residuals

These are ledger conventions, not estimated effects.

| Situation | Posted R |
|---|---|
| Allele transition (`tau`, A↔G, C↔T) | 0.20 |
| Other seated substitution | 0.35 |
| Lowercase letter on a substitution | 0.20 |
| Explicit `R=` on one site | clamped to [0, 1] |
| Proper Watson–Crick pair | pairing signal 2/3 (A/T) or 1 (G/C), not a variant residual |
| Identical allele | nothing posted |

A default transition stays booked at every rung, including genome (0.20 is not greater than 0.20). Clearing it takes context, a regulatory credit, or a background that drops the floor below the posted residual.

## Maps

| Element | Action on bases |
|---|---|
| `id` | none |
| `C` | A↔T, G↔C. Strand complement. Also the A/T and G/C allele substitution |
| `tau` | A↔G, C↔T. Transition |
| `tauC` | A↔C, G↔T |

Complement of a map is right-composition with `C`. U is the RNA image of T, not a fifth base. N is unseated: not booked, not accepted, not a map.

## Capabilities

Skeleton taken from [Bohei-Shield.AI](https://github.com/marcusokutsu-blip/Bohei-Shield.AI) (BS.AI): a kernel, named capabilities, a verify battery, a reproducibility chain. The cipher, the capability MAC, and the effector are not imported. See [docs/skeleton.md](docs/skeleton.md).

`PAIR`, `SCALE`, `RESZ`, `POLY`, `HELIX`, `GENETIC`, `BIO`, `MEDICAL` may be turned off. A withheld lane withholds that report. It does not un-book. `BOOK` cannot be turned off.

## Documentation

- [docs/context-ledger.md](docs/context-ledger.md) — the lock
- [docs/sequence-lane.md](docs/sequence-lane.md) — pairing, FASTA, channels, helix phase
- [docs/research-lanes.md](docs/research-lanes.md) — genetic, biological, medical
- [docs/skeleton.md](docs/skeleton.md) — what was taken from BS.AI
- [docs/verify-battery.md](docs/verify-battery.md) — the checks
- [SECURITY.md](SECURITY.md)

## License

MIT. Copyright 2026 Marcus Scott Okutsu / Makami.AI.
