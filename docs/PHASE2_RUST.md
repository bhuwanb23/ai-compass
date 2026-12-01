# AI Compass — Phase 2 Rust Module

**Status:** Implemented and verified in this workspace on 2026-12-01.  
**Package:** `compass_core` (PyO3 0.22, Maturin editable install).

## Exports

The `compass_core` Python extension exports three functions:

- `score_buzzword_density(description: str) -> float`
- `detect_pricing_dark_patterns(pricing_text: str) -> list[str]`
- `score_permission_anomaly(app_category: str, permissions: list[str]) -> tuple[float, list[str]]`

Implementation: [`../rust/src/lib.rs`](../rust/src/lib.rs). Python smoke tests: [`../backend/tests/test_compass_core.py`](../backend/tests/test_compass_core.py).

## Behavior and guardrails

### Buzzword score

- Case-insensitive, token/phrase-aware matching; punctuation and hyphens delimit tokens.
- Each vocabulary phrase contributes at most one hit per description.
- Applies the supplied density-difference formula and clamps to `[0, 1]`; empty input returns neutral `0.5`.
- The score is a lexical feature, **not** a probability, technical-quality judgment, or scam verdict.

**Calibration issue to resolve before classifier use:** The supplied multiplier (`20`) saturates the sample hype description to `1.0` and the sample technical description to `0.0`, rather than the illustrative `0.731` and `0.198`. Also, a proposed `>0.4` threshold would classify the empty-input neutral score (`0.5`) as “high hype.” The formula/threshold therefore need calibration on a real labeled validation set before they drive a verdict; Phase 2 does not claim that calibration.

### Pricing text signals

The detector returns cautious review prompts for eight lexical patterns: weekly interval wording, trial/renewal wording, missing annual-price wording in the supplied excerpt, cancellation-claim/method ambiguity, urgency wording, reference-price wording, permission language near pricing, and a tier name without visible feature details. Phrase coverage includes common listing variants such as “$7 a week,” “kicks in automatically after the trial,” “auto-renewing,” and “$70 a year”; these additions improve extraction recall but do not change the cautious meaning of each prompt.

The wording deliberately avoids asserting that the behavior is deceptive. For example, weekly billing alone is not proof of a dark pattern, an urgency claim may be true, and absence of annual-price wording in an excerpt does not prove that no annual plan exists. A complete, dated screen/terms review is required before assigning a taxonomy label or accusing an app.

### Permission review ratio

- Normalizes fully qualified Android permission names and deduplicates repeated values.
- Compares exact permission names with a small category baseline and a context-sensitive review list.
- Returns `flagged unique permissions / unique supplied permissions` plus readable flags.
- An empty list returns `(0.0, [])` for interface compatibility, but means **no permission evidence was supplied**, not that the app is safe.
- A flag/score is not a security or abuse finding. Permissions can be valid for a specific feature, platform, or OS version; verify necessity and user consent.

## Build and test

From the repository root, with the Rust toolchain available on `PATH`:

```bash
cargo fmt --manifest-path rust/Cargo.toml -- --check
cargo test --manifest-path rust/Cargo.toml

source backend/.venv/bin/activate
cd rust
maturin develop
cd ..
python -m pytest -q backend/tests/test_compass_core.py
cargo build --release --manifest-path rust/Cargo.toml
```

If the toolchain is managed by rustup, ensure the active `RUSTUP_HOME`/`CARGO_HOME` and toolchain `bin` directory are on `PATH`. The extension must be built with the backend virtualenv's Python selected; `maturin develop` installs into the active environment.

## Verification record (2026-12-01)

- Rust `cargo fmt --check`: passed.
- Rust unit tests: **9 passed** (including weekly/trial phrasing variants observed in source material).
- `maturin develop`: built and installed the editable CPython 3.11 extension.
- Python smoke tests: **9 passed**.
- Release build with LTO/one codegen unit: passed.
- Sample functions returned directional hype/substance results, no signals for the transparent pricing example, five cautious signals for the supplied pricing excerpt, and a `0.6` review ratio for three flagged permissions out of five.
- No API/router integration, classifier training, or verdict threshold was added in Phase 2.
