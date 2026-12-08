# Research lanes

Three reports, one predicate. The lanes are capabilities. Turning one off withholds its block and, where that lane was supplying a lift or a floor reseat, the lift or the reseat is not applied. A site the floor rejected stays rejected.

## Genetic

The genetic lane counts booked, accepted, and unseated sites and repeats the path sum. The objects a genetic question actually needs are already on the sites: the map, the rung, the channels.

Scale identity is the claim worth testing. `A/C` posts 0.35.

| Rung | κ | 0.35 > κ |
|---|---|---|
| base | 0.50 | no, booked |
| codon | 0.40 | no, booked |
| gene | 0.30 | yes, accepted |
| genome | 0.20 | yes, accepted |

SCALE off forces the base floor, so the same allele books again. The predicate is the same comparison at every rung.

A default transition (0.20) does not clear the genome floor, because the inequality is strict. Small-effect letters do not become genome-level findings by changing the rung name.

Codon, gene, and genome here are floor rungs for a posted residual. They are not a gene model and not a GWAS.

## Biological

Regulatory credit and the splice stage are given host numbers. BioHelix does not score a motif and does not predict an isoform.

Regulatory credit is amplify, gated by `(1 − G)`, and only when BIO is on. A credit of 0.40 lifts a 0.20 transition to 0.60, which clears the base floor. BIO off leaves the 0.20 booked.

The splice stage is ResZ on the **path**, not a per-site editor.

Three transitions, path 0.60:

| Stage | Packed | Kept | Sites |
|---|---|---|---|
| 0.10 | 0.50 | yes | still booked |
| 0.60 | 0.00 | yes | still booked |
| 0.00 | 0.60 | no | still booked |
| 1.30 | 0.70 | no | still booked |

A stage that accounts for the whole path reports a packed sum of 0 and does not accept the sites. That is deliberate. Explaining a sum is not a license to promote every letter in it.

RESZ off ignores the stage and leaves the path at 0.60. Environment G does not enter the pack. It only gates amplify.

## Medical

The medical lane is a penetrance envelope: the floor after the host background, and whether the site cleared it. The note on the lane is fixed: `floor reseat only; not a diagnosis`. There is no classification field.

Background is allele-mode only. z = +1 halves κ. z = −1 doubles it.

The locked numerical case, because a default transition is too small to clear on one SD:

| Call | κ | Result |
|---|---|---|
| `R=0.30`, z = 0 | 0.50 | booked |
| `R=0.30`, z = +1 | 0.25 | accepted |
| `R=0.30`, z = −1 | 1.00 | booked |
| default `A/G` (0.20), z = +1 | 0.25 | booked |

So "high background" is not a magic bit. It reseats the floor by a contained factor. One aligned SD is enough for 0.30 and not enough for 0.20. The opposing sign moves the floor the other way. MEDICAL off ignores z, and the 0.30 stays booked at 0.50.

G = 1 withholds amplify and does not cancel this reseat. A proper A/T pair stays accepted under an opposing z, because pairing is not penetrance.

This shape matches a host fact without reimplementing it. In the Penn Medicine BioBank analysis published in JAMA Cardiology on 23 December 2025 (Abramowitz et al., doi:10.1001/jamacardio.2025.4739), polygenic background moved the penetrance of rare cardiomyopathy variants in opposite directions for hypertrophic and dilated disease. BioHelix does not compute those scores and does not name a disease in its output. A caller who already has a score may pass it as `background_z`. The sign convention is the caller's: positive means aligned with the allele under study.

## What a research user can hand to a collaborator

A report with the map, the rung, the floor, the recovered magnitude, the booked leftover, which capability actually moved a number, and the audit chain. Plus the disclaimer. Not a clinical letter.

## What stays outside

Variant calling from chromatograms or BAM files. Population-frequency estimates. Splice models. PRS training. ACMG criteria. Patient records. Those are host systems. This ledger posts their outputs and refuses to relabel them as a diagnosis.
