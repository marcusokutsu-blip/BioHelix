# Skeleton from BS.AI

BioHelix takes its shape from [Bohei-Shield.AI](https://github.com/marcusokutsu-blip/Bohei-Shield.AI) v2.1, the `bs-ai/` tree. It does not take the security machinery.

## Used

| BS.AI | BioHelix |
|---|---|
| Kernel decides, lanes do not override it | `interpret` decides; GENETIC / BIO / MEDICAL only report |
| Named capabilities, default closed in spirit | Named capabilities. Off withholds. It never grants an acceptance the floor refused |
| Klein composition checked by `--verify` | Same four names, same group law, checked by `--verify` |
| Residual record with booked and remainder | `R`, recovered, leftover, booked, accepted |
| Fail-closed charter errors | Clinical labels, a fifth map, and turning BOOK off raise `CharterFail` and emit nothing |
| Verify entry point | `python -m biohelix --verify` and pytest call one list |

## Not used

| Left in BS.AI | Why it stays there |
|---|---|
| HMAC capability tokens, ML-DSA, X25519, ML-KEM | Authorization and key agreement. This ledger does not authorize an agent |
| ChaCha / XChaCha envelopes | Nothing here is sealed |
| Shakujo effector | No side effect is applied to a host system |
| ONI replay memory, Kanabo locks, Minuteman | No agent is dissipated and no file is locked |
| Ops-log MAC | The BioHelix chain is FNV-1a over the decision records. The README and SECURITY.md call it a reproducibility seal |

Klein residuals in BS.AI are telemetry and do not grant capabilities. The same sentence holds here: a small R does not grant a medical lane, and a medical lane does not grant an acceptance below the floor.

## Dependency direction

BioHelix does not import `bsai`. A reader who wants the security kernel clones Bohei-Shield.AI. A reader who wants the sequence ledger clones this repository. The two stay separate so a change to a cipher cannot move a biology floor, and a change to a floor cannot move a cipher.
