# Sequence lane

The base lane. It answers whether a symbol pairs, and under which of the four maps a substitution sits. It does not interpret a phenotype.

## Strand mode and allele mode

**Strand mode** compares a sequence to its mate. The default mate is the complement, so a clean FASTA of A/C/G/T accepts at every site. Pass `partner` to score a real mate.

A Watson–Crick pair is map `C`. Recovered signal is 2/3 for A/T (two hydrogen bonds out of three) and 1 for G/C. Both clear κ = 0.50 at every rung. The background score is not applied.

Anything else on a strand is a mismatch. A transition posts R = 0.20. Any other mismatch posts R = 0.35. The same letter on both strands is a mismatch, not an identity: the mate failed to complement.

**Allele mode** compares reference to alternate. The identical allele posts nothing. A transition posts 0.20. A/T, G/C, A/C, and G/T post 0.35 unless the letter is lowercase or the caller passes `R`.

Lowercase forces a substitution down to the small-effect residual 0.20. It does not turn a proper pair into a mismatch. `a` against its complement still pairs. `a` against `T` in allele mode is a small-effect substitution, map `C`, R = 0.20, booked at the base floor.

## Complement

Complement is right-composition with `C`.

```text
id → C → id
tau → tauC → tau
```

On bases, `C` is A↔T and G↔C. If the string contains U or u, the string is read as RNA and a complement that would be written T is written U. Round-trip holds for DNA and for RNA. N complements to N.

## FASTA

Headers (`>`) are host annotations. `;` comment lines are ignored. Whitespace and digits are stripped. Other characters are kept so a later index does not move. A header that is a clinical label is refused rather than stored.

```text
>demo header
AC GT
12
acgt
N
```

parses as body `ACGTacgtN`, header `demo header`, small-effect mask true on the lowercase run.

## Channels

Map counts on seated sites: `id`, `C`, `tau`, `tauC`, plus `unseated`.

The three dichotomies are the same bits, not extra maps.

| Name | Bit that differs | Maps |
|---|---|---|
| transition | the transition tally itself | `tau` |
| hydrogen_WS | weak/strong | `tau`, `tauC` |
| steric_RY | purine/pyrimidine | `C`, `tauC` |

A complement pair flips RY and preserves WS. A transition flips WS and preserves RY. That is why A/T and G/C are the hydrogen-bond pairs, and A/G and C/T are the transitions.

Worked allele tally, `ACGT` against `AGCT`: two identities, two map-`C` substitutions, steric 2, hydrogen 0, transition 0.

## Helix phase

```text
turn = index / 10.5
```

Index 0 is turn 0. Index 20 is 20/10.5 turns. The phase is a polymer coordinate. HELIX off withholds the coordinate and does not change the decision. The audit chain does not include the phase, so turning the coordinate on or off does not pretend the decision changed.

## Codon rollup

Sites are grouped by threes. A complete codon with no unseated symbol reports the mean recovered magnitude and is accepted only if that mean clears the same floor as the sites. The rollup does not write back onto the sites. A short tail is incomplete: not accepted, not booked.

## Context lift

A mismatch with R = 0.20 and a context credit of 0.40 at G = 0 recovers 0.60 and clears 0.50. The same credit at G = 1 recovers 0.20 and stays booked. PAIR off ignores the credit, so the mismatch stays booked. That is the fail-closed direction: turning a capability off never promotes a site.
