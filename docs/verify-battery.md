# Verify battery

```bash
python -m biohelix --verify
pytest -q
```

Both run `biohelix.verify.run`. Exit status is non-zero if any check fails. A check that raises is a failed check. The report is the assertion, not a summary that can hide it.

| Check | What it locks |
|---|---|
| `klein_closure` | The four-by-four table stays inside `{id, C, tau, tauC}` |
| `klein_involutions` | Every element squared is `id` |
| `klein_associativity` | All 64 triples |
| `complement_involution` | DNA and RNA complement round-trip; `C` then `C` is `id` |
| `complement_right_composition` | Complement of a map is compose-with-`C` on the right |
| `proper_pairs` | A/T and G/C accept. A clean complement accepts at all four rungs |
| `transition_books_at_base` | Strand A against G posts 0.20 and books at 0.50 |
| `context_lift_and_environment_gate` | Credit 0.40 lifts that mismatch at G = 0 and not at G = 1. G = 1 does not cancel an aligned background. Opposing z does not un-pair A/T |
| `background_reseat` | R = 0.30 books, clears at z = +1 (κ = 0.25), books at z = −1 (κ = 1). Default 0.20 does not clear at z = +1. z = 100 is contained to 3 |
| `resz_and_path_sum` | Three transitions sum to 0.60 and stay booked. Stage 0.10 packs to 0.50. Stage 0.60 packs to 0 and still does not accept the sites. Stage 0 and stage 1.30 are discarded. RESZ off and BIO off leave 0.60 |
| `unseated_and_no_fifth_face` | N is unseated. Map `X` raises. Allele identity is not booked. The same letter on a strand is a booked mismatch |
| `fasta_case_and_small_effect` | Whitespace and digits drop. Lowercase forces R = 0.20 on a substitution. A clean FASTA complement accepts |
| `scale_ladder` | A/C (0.35) books at base and codon, clears at gene and genome. SCALE off forces base. A transition stays booked at genome. Codon mean uses the same floor and does not rewrite sites. A one-base string has an incomplete codon |
| `channels_and_helix` | `ACGT`/`AGCT` tallies. A/G is one transition and one WS flip. Index 20 is 20/10.5 turns. HELIX off withholds the phase and does not un-book |
| `audit_reproducibility` | Two identical reports share a 16-hex chain. One substituted base changes it |
| `fail_closed` | `classification=pathogenic` and a `diagnosis` annotation raise and emit nothing. No report value is a forbidden label. MEDICAL, BIO, PAIR, and GENETIC off do not un-book. POLY off withholds the sum. BOOK cannot be turned off. A non-clinical annotation is kept. The medical note does not diagnose |

Sixteen checks. The medical numbers used above are the ones a reader can recompute by hand: 0.50, 0.25, 1.00, 0.20, 0.30, 0.35, 0.60, 0.50.
