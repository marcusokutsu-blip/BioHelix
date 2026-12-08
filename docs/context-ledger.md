# Context ledger

Locked 8 December 2026. This file is the spec. `biohelix --verify` is the spec in executable form. If they disagree, the battery is what the code does, and this file is corrected to match it. The predicate is not relaxed to make a story true.

## Given, constitutive, open

**Given.** The bases, Watson–Crick pairing, the transition/transversion distinction, H-bond counts (2 for A/T, 3 for G/C), 10.5 bp per helical turn, and any score the caller posts (background, environment, regulatory credit, splice stage, explicit R). U is treated as the RNA image of T.

**Constitutive.** One residual call. Four maps. Recover under the inverse (here the maps are involutions, so the inverse is the map itself). Accept only when the recovered magnitude is strictly above the floor. Otherwise book the leftover into the path. Scale and aligned background reseat the floor and nothing else. Amplify is context plus regulatory credit, times `(1 − G)`. ResZ keeps a further stage only when the packed path is strictly smaller. Capabilities withhold reports.

**Open.** No claim that a posted R equals a molecular effect size. No claim that z equals a published polygenic score. No clinical threshold. Neuralink sequence coupling stays deferred; this ledger does not touch it.

## Token

Each seated site carries:

```text
(map, R, recovered, leftover, scale, κ, G, accepted, booked, Θ)
```

Θ is 1 when the site is accepted and 0 otherwise. Unseated sites (N, or any symbol that is not A/C/G/T/U) have an empty map, Θ = 0, and are neither accepted nor booked. They still occupy a polymer index.

## Predicate

```text
accepted  :=  recovered > κ
booked    :=  not accepted, and a residual was posted
leftover  :=  posted R when booked, else 0
```

Identity alleles post nothing, so they are not booked. A proper pair posts a pairing signal rather than a variant residual. If that signal clears the pairing floor, leftover is 0.

## Floor

```text
κ = 0.50 × Φ(scale) × 2^(−z)
```

Φ is 1.0, 0.8, 0.6, 0.4 on base, codon, gene, genome. z is applied only in allele mode, and only when the MEDICAL capability is on. z = +1 halves κ. z = −1 doubles it. |z| above 3 is contained to 3. Strand pairing does not use z: a background score does not un-pair a base pair.

## Amplify

```text
recovered = base + (context + regulatory) × (1 − G)
```

G is clamped to [0, 1]. G = 1 withholds amplify and does not cancel a background reseat. Context is ignored when PAIR is off. Regulatory credit is ignored when BIO is off. Neither credit may be negative.

## ResZ

On the booked path sum P, a splice stage s is packed as `|P − s|`, compared at 1e-10 resolution.

- Keep when the packed value is strictly smaller than P. The reported path becomes the packed value.
- Discard otherwise. A stage of 0 does not shrink. A stage that overshoots so the remainder grows is discarded.
- A stage equal to P packs to 0 and is kept.
- Keeping or discarding does not flip any site's booked bit. A path that packs to zero has still not accepted the sites.
- RESZ off, BIO off, or POLY off: the stage is not applied. POLY off also withholds the sum.

## Path sum

Sum of booked leftovers, then optional ResZ. The sum is not a vote. Three booked transitions of 0.20 give a path of 0.60 and three booked sites.

## Capabilities

| Name | Off means |
|---|---|
| BOOK | refused. Booking is not optional |
| PAIR | context credit is not applied |
| SCALE | rung forced to base |
| RESZ | splice stage ignored |
| POLY | path sum withheld |
| HELIX | phase withheld |
| GENETIC | genetic lane withheld |
| BIO | regulatory credit ignored, splice stage ignored, biological lane withheld |
| MEDICAL | background ignored, medical lane withheld |

Withholding a lane never changes a site from booked to accepted.

## Audit

FNV-1a 64 over canonical JSON of the site decision records, chained from `0000000000000000`. Reproducibility only. Not a security MAC.

## Non-claims

This ledger does not sequence DNA, call variants from a trace, estimate a polygenic score, predict a splice site, or report a diagnosis. A FASTA file in, a residual report out. The letters were already called by a host.
