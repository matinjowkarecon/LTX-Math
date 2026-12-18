# Release validation record

**Scope:** reconstructed R4.3.4 public release source, publication configuration template and exact matched frontend asset inventory. Offline tests performed on 18 December 2026 (Python 3.12, Node.js 24).

| Suite | Result |
| --- | ---: |
| Python route/ownership/transport/native-demo tests | 135 passed |
| JavaScript core checks | 615 passed |
| JavaScript startup contracts | 13 passed |
| Compiler API/regression tests | 8 passed |
| Catalog visual/raw/inline/block checks | 2,808 passed across 351 entries |
| Negative catalog safety checks | 13 passed |
| Mixed-message compiler cases | 20 passed |
| Snapshot regression tests | 13 passed |

Counts are from separate suites and may overlap; they are not a count of unique features or distinct physical devices.

The source is reconstructed from the release materials: native demo fallback, compiler normalization, curated catalog augmentation, public-user admission and public regression-test changes were replayed. First-party frontend files match the release fixture hashes. Infrastructure-specific host and bot-identity constants were replaced with validated configuration. Original production deployment scripts, machine paths, receipts, account-specific IDs, and private audit artifacts are excluded.

The browser bundles were present in the private owner release export but complete historical dependency notices and lockfiles were not. They are not included in the public Git history. CI does not test native Telegram clients, the actual cloud Worker isolate, real network delivery, full physical-device coverage or external users' accounts. This record therefore does not claim that every Audit 12 REVIEW/BLOCKED item is closed or that external delivery has been independently reverified.

See the [user guides](LTX-Math-Guide-EN.pdf) for illustrated demonstrations (schematic examples, not screenshots of a live Telegram session).
