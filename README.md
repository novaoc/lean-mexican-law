# Mexican Law in Lean 4

[![Lean 4 CI](https://github.com/CoyStan/lean-mexican-law/actions/workflows/lean.yml/badge.svg)](https://github.com/CoyStan/lean-mexican-law/actions/workflows/lean.yml)

> **Interactive platform & live law reader (Spanish):** [radar-normativo.com.mx](https://radar-normativo.com.mx/) · **Plain findings table:** [FINDINGS.md](FINDINGS.md)
>
> **Work in progress:** Corrections, issues, and PRs are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our public [CORRECTIONS.md](CORRECTIONS.md) log.

Machine-checked **structural compilation of 758 Mexican federal and state statutes** paired with **20 formal Lean 4 proof modules** (core Lean 4.36.0 only — no Mathlib, zero `sorry`, zero `native_decide`, standard axioms only, checked automatically via [Audit.lean](Audit.lean) and [tools/audit.sh](tools/audit.sh)).

---

## At a Glance

| Metric | Value | Source |
| --- | --- | --- |
| **Statutes compiled in Lean 4** | **758** (`462` federal + `296` state across all 32 states) | [data/laws.csv](data/laws.csv) |
| **Structural units & AST** | **247,266** articles (`246,026` with `Libro/Título/Capítulo/Sección` AST paths), **37,389** transitorios, **259,348** fracciones, **44,972** incisos | [data/units.csv](data/units.csv) |
| **Kernel-verified citations** | **64,410** (**49,518** intra-law + **14,892** cross-law) + **12,032** fracción checks (`41` Apartado-qualified units) | [data/references.csv](data/references.csv) |
| **Confirmed live citation defects** | **224** across **101 families** (`222` verified citations + `2` CFF Art. 82 orphan sanctions; **0 unverified cross-law rows**) | [faults/confirmed_defects.csv](faults/confirmed_defects.csv) |
| **Other structural audits** | **36** confirmed gazette duplicate article keys · **938** active *salario mínimo* articles classified across `260` laws (`108` genuinely moving with CONASAMI, `99` SMG/UMA tax & social caps, `475` obsolete fines) · **520** active articles citing `16` abrogated federal laws · **162** live abolished-organ refs (`79` laws) | [reviews/](reviews/) |
| **Formal proof modules** | **20** modules (`MxLaw.Basic`, `18` statutory/jurisprudence/linter/audit/patch modules, `MxLaw.Mutation`) + **758** per-law modules (**778 total**) | [MxLaw/](MxLaw/) |

---

## Selected Findings

| Finding | Scope | What Lean / Verification Shows | Module / Dataset |
| --- | --- | --- | --- |
| **Payroll double cliff (2026)** | LISR + Subsidio + LSS Art. 36 | A `$0.01` raise above minimum wage drops pocket net pay **`-$235.52`** (`$271.87` dead zone); a `$0.01` raise at `$11,492.66` drops net pay **`-$535.64`** (`$621.34` dead zone with IMSS). | [IsrTarifas.lean](MxLaw/IsrTarifas.lean), [ImssNomina2026.lean](MxLaw/ImssNomina2026.lean) |
| **RESICO whole-base cliffs** | LISR Arts. 113-E & 113-F | All 4 bracket thresholds drop net income (`-$12,499.99` on `$0.01` at `$2.5M`, **`$12,820.50`** annual dead zone); 2027 `$5M` cap unlocks `$1.10M` savings at 20% expenses. | [Resico.lean](MxLaw/Resico.lean) |
| **Dead pension bands (2026–2030)** | LSS Art. 168 & LISR Art. 151 | Row 2 (`[1.01 SM, 1.50 UMA]`) is mathematically empty (`∅`), leaving **3** dead employer bands in Zona General and **5** in ZLFN; `+$0.01` above SMG spikes employer CEAV up to **`+$961.36/mo`** by 2030. | [PensionesLss2030.lean](MxLaw/PensionesLss2030.lean) |
| **Mexican Constitution (136/136 arts.)** | CPEUM | Direct contradiction between Art. 94 (2-yr rotating SCJN Presidency) and Art. 97 (4-yr Pleno election); Art. 100 TDJ 5-judge / 3-commission / 4-vote pigeonhole impossibility; Art. 79 & Guanajuato Constitution Art. 66 mirror broken judicial-reform citations. | [CpeumAuditoria.lean](MxLaw/CpeumAuditoria.lean) |
| **Cross-law broken citations** | Federal & State (14,892 refs) | `LGE` Art. 111 & `Ley Reglamentaria Art. 3o` cite repealed `CPEUM` Art. 3o fr. IX (2024); `CFF` Arts. 36-bis & 81 cite `LISR` Arts. 59/63/66/68 repealed Nov 2026 & `LIVA` Art. 29 fr. VIII repealed 2002; Sonora & Tamaulipas Constitutions cite repealed `CPEUM` Art. 73 fr. XV. | [confirmed_defects.csv](faults/confirmed_defects.csv) |
| **CNPP (490/490 arts.)** | Criminal Procedure | Art. 476 appellate hearing windows are strictly disjoint (`∅`); Art. 82 vs. Art. 87 electronic notifications clash by 1 day; Art. 417 (`imputable`) & Art. 240 (seizure) invert boolean polarity. | [CnppAuditoria.lean](MxLaw/CnppAuditoria.lean) |
| **Ley de Amparo (272/272 arts.)** | Constitutional Litigation | Art. 126 (*de plano*) vs. Art. 127 (*incidente*) extradition antinomy; Art. 158 cites `Título Quinto` (Fines) instead of `Título Tercero` (Compliance); Art. 254 unitless fine. | [AmparoAuditoria.lean](MxLaw/AmparoAuditoria.lean) |
| **2027–2030 Workweek Transition** | CPEUM 123-A & LFT Arts. 58–68 | Two literal readings of LFT Art. 68 ¶2 diverge in overtime pay during 2027–2029 and **provably converge in 2030** (`∀ w r`). | [Jornada2027.lean](MxLaw/Jornada2027.lean) |
| **Verified Before/After Patches** | 25 legislative proposals | Separates **15 unambiguous hygiene diffs** from **10 multi-option policy designs**, proving linear phase-outs & marginal brackets eliminate every payroll/RESICO cliff (`∀ g`). | [ParchesVerificados.lean](MxLaw/ParchesVerificados.lean) |
| **CDMX housing rent (2024)** | CCDF Arts. 2448 C–F | Annual increase ≤ prior-year Banxico inflation, once; a second capped step exceeds it; a new tenant's `cantidad pactada` is not capped by the previous rent; deposit ≤ one month; registry outer transitory deadline **120** days. Reported 2026 example: **3.69%**. | [RentaCdmx.lean](MxLaw/RentaCdmx.lean) |

---

## Formal Lean 4 Modules (20)

| Module | Topic | Key Machine-Checked Result |
| --- | --- | --- |
| [Basic.lean](MxLaw/Basic.lean) | Core Level-1 AST & verifier | Single-pass `O(N+M)` `scanRefs`, `ByteTrie` `scanDups`, 6 soundness/completeness meta-theorems. |
| [Mutation.lean](MxLaw/Mutation.lean) | Negative / mutation tests | Proves `scanRefs`, `scanDups`, Apartado checks, and `BillLinter` catch 8 injected failure modes. |
| [SalarioMinimoCascada.lean](MxLaw/SalarioMinimoCascada.lean) | Minimum-wage quadruple shock | Proves `SMG + $0.01` simultaneously triggers 4 shocks (LSS 36, LSS 168, LISR 93-I overtime, LFT 97/110 FONACOT/INFONAVIT) + LISR 93 anti-cliff guard & LFT 486/502 death indemnity gap (`$1.26M`). |
| [Jornada2027.lean](MxLaw/Jornada2027.lean) | 2026–2030 LFT workweek | Hours conservation, 2027–2029 Art. 68 divergence witnesses, universal 2030 convergence. |
| [IsrTarifas.lean](MxLaw/IsrTarifas.lean) | RMF 2026 ISR + Subsidio | Bracket partition, `-$535.64` cliff, `$601.03` dead zone, unique `-$0.01` rounding cliff at `$141,880.67`. |
| [ImssNomina2026.lean](MxLaw/ImssNomina2026.lean) | Real net pay (ISR + IMSS) | Dual cliffs (`-$235.52` at SMG + `-$535.64` at Subsidio), `$621.34` combined dead zone, 25-UMA cap. |
| [Resico.lean](MxLaw/Resico.lean) | RESICO & 2027 `$5M` cap | 4 monthly & 4 annual cliffs (`-$12,499.99`), `$12,820.50` dead zone, Art. 152 crossovers. |
| [AguinaldoPtu2026.lean](MxLaw/AguinaldoPtu2026.lean) | Aguinaldo, Vacaciones, PTU | UMA drift leaves minimum-wage aguinaldo taxable above `$234.63/day`; `$25k` PTU tenure gap. |
| [LiquidacionLft.lean](MxLaw/LiquidacionLft.lean) | Severance & ZLFN crossover | 15-year resignation cliff (`$0 → $113k/$158k`); ZLFN *prima de antigüedad* crosses `90 UMAs`. |
| [Art54Pluris.lean](MxLaw/Art54Pluris.lean) | CPEUM Art. 54 seat caps | Neutral arithmetic of `300`, `+8%`, `334` supermajority, and party vs. coalition `24`-seat divergence. |
| [CffArt81_82.lean](MxLaw/CffArt81_82.lean) | CFF Arts. 81–82 fines | `40/40` active coverage, exact `2` 2013 orphan sanctions, RMF updates cannot clear them (`∀ upd`). |
| [PensionesLss2030.lean](MxLaw/PensionesLss2030.lean) | LSS Art. 168 & LISR Art. 151 | Inverted empty band, `3`/`5` dead bands, SMG & 4-UMA employer cliffs, `$213,973` deduction cap. |
| [ErrorDeSaltoScjn.lean](MxLaw/ErrorDeSaltoScjn.lean) | SCJN `P./J. 90/99` doctrine | Universal theorems: marginal brackets prevent `error de salto`; whole-base jumps force it. |
| [JurisprudenciaLaboral.lean](MxLaw/JurisprudenciaLaboral.lean) | SCJN labor & ISSSTE rulings | Art. 48 simple vs. compound crossover at month 118; ISSSTE 10-UMA vs. 10-SMG (`-$59,319/mo`). |
| [BillLinter.lean](MxLaw/BillLinter.lean) | Pre-publication bill linter | Replays DOF 2024-09-15 & 2025-04-16 breakages; quantifies pending 30-day aguinaldo ripple (`4.92×`). |
| [CpeumAuditoria.lean](MxLaw/CpeumAuditoria.lean) | 136-article CPEUM audit | 8 theorems covering Art. 94/97, Art. 100 TDJ pigeonhole, Art. 127 III, Art. 74 IV, quorums. |
| [AmparoAuditoria.lean](MxLaw/AmparoAuditoria.lean) | 272-article Amparo audit | 5 zero-axiom theorems: Art. 126/127 extradition, Art. 158 wrong Title, Art. 88/129 shifts, Art. 254. |
| [CnppAuditoria.lean](MxLaw/CnppAuditoria.lean) | 490-article CNPP audit | 7 theorems: Art. 476 disjoint windows, Art. 82/87 clash, Art. 417 & Art. 240 polarity flips. |
| [ParchesVerificados.lean](MxLaw/ParchesVerificados.lean) | Verified Before/After patches | 11 theorems proving proposed phase-outs, marginal tables, and structural fixes eliminate each bug. |
| [RentaCdmx.lean](MxLaw/RentaCdmx.lean) | CDMX Arts. 2448 C–F rent rules | Inflation cap sound & monotone, once-a-year vs. a second step, tenant-change edge, one-month deposit, 30+90 registry. |

---

## What Lean Proves — and What It Does Not

Lean proves *exactly* what is written in each theorem, nothing more:

| Layer | What the Lean 4 kernel certifies | What remains outside Lean (human / legal domain) |
| --- | --- | --- |
| **Level 1 (758 generated modules)** | Every `scan_eq`, `dups_complete_eq`, `unresolved_absent`, and `duplicates_sound` result matches `data/*.csv` with zero missed duplicates or hidden keys. | Whether a flagged citation is a real statutory bug vs. a capture/extraction artifact (audited separately in [reviews/official_verifications.json](reviews/official_verifications.json)). |
| **Level 2–3 (statutory arithmetic)** | Exact universal properties (`∀`) and counterexamples of the encoded statutory formulas (brackets, caps, cliffs, dead zones, transition convergence). | Whether a court or administrative rule (*RMF*, transitory decree, judicial interpretation) overrides or softens the literal formula in practice. |
| **Level 3.5 (SCJN jurisprudence)** | Mathematical divergence between two explicit formal readings (e.g., literal text vs. binding SCJN *jurisprudencia*). | Constitutionality, proportionality, or *vigencia* determinations — these are institutional judicial acts (Level 4). |
| **Full-statute audits & patches** | Exact counts, contradictions, disjoint windows, and before/after behavior of proposed statutory patches. | Policy choices between Option A and Option B (marked explicitly as multi-option legislative design decisions). |

> **Not legal advice:** Nothing in this repository or its web showcase constitutes legal, tax, labor, or compliance advice, nor an official determination of *vigencia*. Always consult the *Diario Oficial de la Federación*, state official gazettes, and qualified Mexican legal counsel.

---

## Quickstart & Reproducibility

Requires [elan](https://github.com/leanprover/elan) (pins `leanprover/lean4:v4.36.0`) and Python 3.11+ (stdlib only, no pip installs, no Mathlib).

```bash
# 1. Build core + all 20 formal proof modules (~10 s)
lake build MxLaw.Basic MxLaw.Jornada2027 MxLaw.IsrTarifas MxLaw.ImssNomina2026 \
  MxLaw.Resico MxLaw.AguinaldoPtu2026 MxLaw.LiquidacionLft MxLaw.Art54Pluris \
  MxLaw.CffArt81_82 MxLaw.ErrorDeSaltoScjn MxLaw.JurisprudenciaLaboral \
  MxLaw.BillLinter MxLaw.CpeumAuditoria MxLaw.PensionesLss2030 \
  MxLaw.AmparoAuditoria MxLaw.CnppAuditoria MxLaw.ParchesVerificados \
  MxLaw.Mutation MxLaw.SalarioMinimoCascada MxLaw.RentaCdmx

# 2. Run the automated axiom & trust-minimization audit (#print axioms)
bash tools/audit.sh

# 3. Pre-publication legislative bill linter across all 758 laws (<3 s)
python3 tools/lint_bill.py --self-test
python3 tools/lint_bill.py examples/bills/iniciativa_aguinaldo_30_dias.json

# 4. Regenerate Lean modules / faults, site-data.json contract, and Pages redirector
python3 tools/generate.py
python3 tools/export_site_data.py
python3 tools/build_pages_redirect.py
python3 tools/check_site_agreement.py

# 5. Optional: RAM-safe tiered kernel rebuild of all 778 modules (16 GB RAM laptop)
./tools/build_all.sh 1 2 3
```

---

## Repository Layout

- `MxLaw/` — 20 hand-written Lean 4 modules + `MxLaw/Gen/` (758 generated per-law modules)
- `Audit.lean` & `tools/audit.sh` — automated `#print axioms` verification gate
- `site/site-data.json` & `FINDINGS.md` — theorem-verified JSON contract and plain Markdown findings table
- `data/` — pinned CSV exports (`laws.csv`, `units.csv`, `references.csv`, `definitions.csv`, `provenance.json`)
- `faults/` — kernel-checked defect tables (`confirmed_defects.csv`, `unresolved.csv`, `repealed_targets.csv`, `repealed_fracciones.csv`, `missing_fracciones.csv`, `duplicate_keys.csv`)
- `reviews/` — official-source verifications, duplicate-key audit, UMA scan, abolished-organs & abrogated-laws audits, full-statute JSON audits, and 25 legislative patches
- `tools/` — `generate.py`, `lint_bill.py`, `export_site_data.py`, `build_pages_redirect.py`, `check_site_agreement.py`, `build_all.sh`, `audit.sh`
- `docs/index.html` — zero-dependency static editorial showcase (hand-written inline SVG, no external scripts)
- [CONTRIBUTING.md](CONTRIBUTING.md) · [CORRECTIONS.md](CORRECTIONS.md) · [CITATION.cff](CITATION.cff)
