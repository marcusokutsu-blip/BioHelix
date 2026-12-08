# Security and scope

BioHelix 0.1.0 is research software. It is not a medical device, not a diagnostic, and not a sequencer.

## What it will not do

- Emit `pathogenic`, `likely_pathogenic`, `benign`, `likely_benign`, `vus`, or `diagnosis`. Those strings are refused, including as a host annotation.
- Turn a capability off in order to accept a residual that the floor rejected.
- Treat N, or any non-base, as a fifth Klein element.
- Store patient identifiers, reads, or clinical records. None are accepted by the package. Do not put them in a FASTA header.

## What the audit line is

The `audit` field is an FNV-1a 64 chain over the canonical site records. Same inputs, same chain. It is a reproducibility seal for a report. It is not a MAC, not a signature, and not an authorization. BS.AI's capability tokens and AEAD are a different product and are not used here.

## Host inputs

Background z, environment G, context credit, regulatory credit, splice stage, and an explicit R are given numbers. BioHelix does not estimate them and does not check that a score is appropriate for a cohort. z is contained to ±3 and R to [0, 1] so a runaway value cannot erase the floor or post a residual above 1. Containment is not validation of the host score.

## Reporting a defect

Open an issue on the repository. Do not send sequence from a living patient as the example.
