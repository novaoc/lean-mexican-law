# Findings Summary (`lean-mexican-law`)

> **Interactive platform & live law reader:** [https://radar-normativo.com.mx](https://radar-normativo.com.mx/)
> **Audit cutoff:** `2026-12-10` · **Lean toolchain:** `v4.36.0` · **Pinned corpus commit:** `94600072479d`

Generated deterministically from [site/site-data.json](site/site-data.json) by `tools/build_pages_redirect.py`.

## Corpus & Verification Totals

| Metric | Count |
| --- | ---: |
| Statutes compiled in Lean 4 (`federal` + `estatal`) | **758** (462 + 296) |
| Articles (`units_with_hierarchy`) | **247,266** (246,026) |
| Transitorios | **37,389** |
| Kernel-verified citations (`intra` + `cross`) | **64,410** (49,518 + 14,892) |
| Fraction references checked | **12,032** |
| Confirmed live defects (`families` / `cards`) | **224** (101 / 92) |
| Active articles citing 16 abrogated federal laws | **520** across **186** laws |
| Confirmed gazette duplicate article keys | **36** across **18** state laws |
| Active *salario mínimo* articles classified | **938** across **260** laws |
| Verified legislative proposals (`hygiene` + `alternatives`) | **25** (15 + 10) |
| Total Lean modules (`hand-written` + `per-law`) | **778** (20 + 758) |
| Axiom-audited theorems (`Audit.lean`) | **83** (standard axioms only) |

## Key Machine-Checked Monetary & Structural Figures

| Finding | Live URL | Verified Figure |
| --- | --- | --- |
| Subsidio al empleo 2026 cliff (`+$0.01` at `$11,492.66`) | [/#isr](https://radar-normativo.com.mx/#isr) | `$535.64` drop (`$601.03` dead zone) |
| LSS art. 36 IMSS cliff (`SMG + $0.01`) | [/#isr](https://radar-normativo.com.mx/#isr) | `$235.52` drop (`$271.87` dead zone; `$621.34` combined) |
| RESICO annual cliff (`+$0.01` at `$2,500,000.00`) | [/#resico](https://radar-normativo.com.mx/#resico) | `$12,499.99` drop (`$12,820.50` dead zone) |
| LSS art. 168 employer CEAV 2030 jump (`SMG + $0.01`, ZLFN) | [/#pensiones](https://radar-normativo.com.mx/#pensiones) | `+$961.36/mo` |
| CPEUM art. 54 coalition vs. party seats | [/#art54](https://radar-normativo.com.mx/#art54) | `334` seats vs. `310` cap (`+24`) |
| CFF art. 82 orphan sanctions (repealed `2013`) | [/#cff](https://radar-normativo.com.mx/#cff) | `2` fines still updated in RMF `2026` |

## Audited Lean 4 Theorems (83)

| # | Module | Theorem | Source |
| ---: | --- | --- | --- |
| 1 | `MxLaw.Basic` | `resolved_of_not_misplaced` | [MxLaw/Basic.lean#L255](MxLaw/Basic.lean#L255) |
| 2 | `MxLaw.Basic` | `all_refs_resolved_of_nil` | [MxLaw/Basic.lean#L265](MxLaw/Basic.lean#L265) |
| 3 | `MxLaw.Basic` | `absent_of_scanDups` | [MxLaw/Basic.lean#L345](MxLaw/Basic.lean#L345) |
| 4 | `MxLaw.Basic` | `duplicates_complete` | [MxLaw/Basic.lean#L357](MxLaw/Basic.lean#L357) |
| 5 | `MxLaw.Basic` | `keys_unique_of_scanDups_nil` | [MxLaw/Basic.lean#L376](MxLaw/Basic.lean#L376) |
| 6 | `MxLaw.Basic` | `isDuplicate_sound` | [MxLaw/Basic.lean#L391](MxLaw/Basic.lean#L391) |
| 7 | `MxLaw.Mutation` | `baseline_is_clean` | [MxLaw/Mutation.lean#L46](MxLaw/Mutation.lean#L46) |
| 8 | `MxLaw.Mutation` | `mutation_deleted_article_caught` | [MxLaw/Mutation.lean#L56](MxLaw/Mutation.lean#L56) |
| 9 | `MxLaw.Mutation` | `mutation_repealed_article_caught` | [MxLaw/Mutation.lean#L65](MxLaw/Mutation.lean#L65) |
| 10 | `MxLaw.Mutation` | `mutation_repealed_fraccion_caught` | [MxLaw/Mutation.lean#L73](MxLaw/Mutation.lean#L73) |
| 11 | `MxLaw.Mutation` | `mutation_missing_fraccion_caught` | [MxLaw/Mutation.lean#L81](MxLaw/Mutation.lean#L81) |
| 12 | `MxLaw.Mutation` | `mutation_apartado_b_missing_frac_caught` | [MxLaw/Mutation.lean#L90](MxLaw/Mutation.lean#L90) |
| 13 | `MxLaw.Mutation` | `mutation_duplicate_key_caught` | [MxLaw/Mutation.lean#L101](MxLaw/Mutation.lean#L101) |
| 14 | `MxLaw.Mutation` | `mutation_corrupted_trie_rejected` | [MxLaw/Mutation.lean#L113](MxLaw/Mutation.lean#L113) |
| 15 | `MxLaw.Mutation` | `mutation_bill_linter_rejects_unpatched_repeal` | [MxLaw/Mutation.lean#L119](MxLaw/Mutation.lean#L119) |
| 16 | `MxLaw.Jornada2027` | `constitutional_compatibility` | [MxLaw/Jornada2027.lean#L473](MxLaw/Jornada2027.lean#L473) |
| 17 | `MxLaw.Jornada2027` | `hours_conservation` | [MxLaw/Jornada2027.lean#L535](MxLaw/Jornada2027.lean#L535) |
| 18 | `MxLaw.Jornada2027` | `transition_convergence_2030_full` | [MxLaw/Jornada2027.lean#L685](MxLaw/Jornada2027.lean#L685) |
| 19 | `MxLaw.Jornada2027` | `art68_threshold_ambiguity_2027` | [MxLaw/Jornada2027.lean#L752](MxLaw/Jornada2027.lean#L752) |
| 20 | `MxLaw.IsrTarifas` | `brackets_cover_all_positive` | [MxLaw/IsrTarifas.lean#L183](MxLaw/IsrTarifas.lean#L183) |
| 21 | `MxLaw.IsrTarifas` | `subsidio_empleo_cliff_2026` | [MxLaw/IsrTarifas.lean#L921](MxLaw/IsrTarifas.lean#L921) |
| 22 | `MxLaw.IsrTarifas` | `dead_zone_theorem_2026` | [MxLaw/IsrTarifas.lean#L956](MxLaw/IsrTarifas.lean#L956) |
| 23 | `MxLaw.IsrTarifas` | `rmf_2026_b9_b10_micro_cliff` | [MxLaw/IsrTarifas.lean#L424](MxLaw/IsrTarifas.lean#L424) |
| 24 | `MxLaw.ImssNomina2026` | `lss_art36_smg_cliff_2026` | [MxLaw/ImssNomina2026.lean#L133](MxLaw/ImssNomina2026.lean#L133) |
| 25 | `MxLaw.ImssNomina2026` | `lss_art36_dead_zone_2026` | [MxLaw/ImssNomina2026.lean#L237](MxLaw/ImssNomina2026.lean#L237) |
| 26 | `MxLaw.ImssNomina2026` | `combined_subsidio_cliff_2026` | [MxLaw/ImssNomina2026.lean#L261](MxLaw/ImssNomina2026.lean#L261) |
| 27 | `MxLaw.ImssNomina2026` | `combined_subsidio_dead_zone_2026` | [MxLaw/ImssNomina2026.lean#L302](MxLaw/ImssNomina2026.lean#L302) |
| 28 | `MxLaw.Resico` | `resico_annual_four_cliffs` | [MxLaw/Resico.lean#L413](MxLaw/Resico.lean#L413) |
| 29 | `MxLaw.Resico` | `resico_annual_top_dead_zone` | [MxLaw/Resico.lean#L507](MxLaw/Resico.lean#L507) |
| 30 | `MxLaw.Resico` | `resico_2027_cap_expansion_savings` | [MxLaw/Resico.lean#L621](MxLaw/Resico.lean#L621) |
| 31 | `MxLaw.AguinaldoPtu2026` | `uma_drift_aguinaldo_2026` | [MxLaw/AguinaldoPtu2026.lean#L105](MxLaw/AguinaldoPtu2026.lean#L105) |
| 32 | `MxLaw.AguinaldoPtu2026` | `aguinaldo_taxable_for_all_above_smg` | [MxLaw/AguinaldoPtu2026.lean#L126](MxLaw/AguinaldoPtu2026.lean#L126) |
| 33 | `MxLaw.AguinaldoPtu2026` | `ptu_new_hire_vs_senior_divergence` | [MxLaw/AguinaldoPtu2026.lean#L244](MxLaw/AguinaldoPtu2026.lean#L244) |
| 34 | `MxLaw.LiquidacionLft` | `voluntary_resignation_15yr_cliff_general` | [MxLaw/LiquidacionLft.lean#L103](MxLaw/LiquidacionLft.lean#L103) |
| 35 | `MxLaw.LiquidacionLft` | `prima_antiguedad_general_exempt_vs_zlfn_taxable` | [MxLaw/LiquidacionLft.lean#L158](MxLaw/LiquidacionLft.lean#L158) |
| 36 | `MxLaw.LiquidacionLft` | `art48_backpay_cap_vs_uncapped` | [MxLaw/LiquidacionLft.lean#L190](MxLaw/LiquidacionLft.lean#L190) |
| 37 | `MxLaw.Art54Pluris` | `supermajority_exact_threshold` | [MxLaw/Art54Pluris.lean#L40](MxLaw/Art54Pluris.lean#L40) |
| 38 | `MxLaw.Art54Pluris` | `coalition_vs_party_supermajority_divergence` | [MxLaw/Art54Pluris.lean#L159](MxLaw/Art54Pluris.lean#L159) |
| 39 | `MxLaw.CffArt81_82` | `every_active_infraction_covered` | [MxLaw/CffArt81_82.lean#L204](MxLaw/CffArt81_82.lean#L204) |
| 40 | `MxLaw.CffArt81_82` | `exact_orphan_sanctions` | [MxLaw/CffArt81_82.lean#L215](MxLaw/CffArt81_82.lean#L215) |
| 41 | `MxLaw.CffArt81_82` | `rmf_cannot_fix_cff_orphans` | [MxLaw/CffArt81_82.lean#L252](MxLaw/CffArt81_82.lean#L252) |
| 42 | `MxLaw.PensionesLss2030` | `lss168_dead_bands_general_2026` | [MxLaw/PensionesLss2030.lean#L89](MxLaw/PensionesLss2030.lean#L89) |
| 43 | `MxLaw.PensionesLss2030` | `lss168_dead_bands_zlfn_2026` | [MxLaw/PensionesLss2030.lean#L115](MxLaw/PensionesLss2030.lean#L115) |
| 44 | `MxLaw.PensionesLss2030` | `lss168_smg_employer_cliff_2026_and_2030` | [MxLaw/PensionesLss2030.lean#L135](MxLaw/PensionesLss2030.lean#L135) |
| 45 | `MxLaw.PensionesLss2030` | `lisr151_deduction_cap_crossover_and_erosion` | [MxLaw/PensionesLss2030.lean#L182](MxLaw/PensionesLss2030.lean#L182) |
| 46 | `MxLaw.ErrorDeSaltoScjn` | `no_jump_error_iff_not_has_jump` | [MxLaw/ErrorDeSaltoScjn.lean#L80](MxLaw/ErrorDeSaltoScjn.lean#L80) |
| 47 | `MxLaw.ErrorDeSaltoScjn` | `subsidio_empleo_2026_has_jump_error` | [MxLaw/ErrorDeSaltoScjn.lean#L140](MxLaw/ErrorDeSaltoScjn.lean#L140) |
| 48 | `MxLaw.ErrorDeSaltoScjn` | `marginal_bracket_structure_prevents_jump_error` | [MxLaw/ErrorDeSaltoScjn.lean#L278](MxLaw/ErrorDeSaltoScjn.lean#L278) |
| 49 | `MxLaw.JurisprudenciaLaboral` | `art48_compound_overtakes_uncapped_at_month_118` | [MxLaw/JurisprudenciaLaboral.lean#L168](MxLaw/JurisprudenciaLaboral.lean#L168) |
| 50 | `MxLaw.JurisprudenciaLaboral` | `issste_2026_cap_divergence` | [MxLaw/JurisprudenciaLaboral.lean#L204](MxLaw/JurisprudenciaLaboral.lean#L204) |
| 51 | `MxLaw.BillLinter` | `lintBill_empty_is_clean` | [MxLaw/BillLinter.lean#L171](MxLaw/BillLinter.lean#L171) |
| 52 | `MxLaw.BillLinter` | `replay_dof_2024_09_15_cpeum_art95_caught` | [MxLaw/BillLinter.lean#L207](MxLaw/BillLinter.lean#L207) |
| 53 | `MxLaw.BillLinter` | `lint_aguinaldo_30d_tax_explosion` | [MxLaw/BillLinter.lean#L276](MxLaw/BillLinter.lean#L276) |
| 54 | `MxLaw.CpeumAuditoria` | `cpeum_complete_coverage_136` | [MxLaw/CpeumAuditoria.lean#L68](MxLaw/CpeumAuditoria.lean#L68) |
| 55 | `MxLaw.CpeumAuditoria` | `scjn_presidency_art94_vs_art97_contradiction` | [MxLaw/CpeumAuditoria.lean#L95](MxLaw/CpeumAuditoria.lean#L95) |
| 56 | `MxLaw.CpeumAuditoria` | `tdj_art100_pigeonhole_recusal_impossible` | [MxLaw/CpeumAuditoria.lean#L111](MxLaw/CpeumAuditoria.lean#L111) |
| 57 | `MxLaw.CpeumAuditoria` | `art74_iv_transition_budget_zero_days` | [MxLaw/CpeumAuditoria.lean#L149](MxLaw/CpeumAuditoria.lean#L149) |
| 58 | `MxLaw.AmparoAuditoria` | `amparo_audit_counts` | [MxLaw/AmparoAuditoria.lean#L44](MxLaw/AmparoAuditoria.lean#L44) |
| 59 | `MxLaw.AmparoAuditoria` | `extradition_art126_vs_art127_antinomy` | [MxLaw/AmparoAuditoria.lean#L63](MxLaw/AmparoAuditoria.lean#L63) |
| 60 | `MxLaw.AmparoAuditoria` | `art158_wrong_title_reference` | [MxLaw/AmparoAuditoria.lean#L85](MxLaw/AmparoAuditoria.lean#L85) |
| 61 | `MxLaw.CnppAuditoria` | `cnpp_audit_counts` | [MxLaw/CnppAuditoria.lean#L30](MxLaw/CnppAuditoria.lean#L30) |
| 62 | `MxLaw.CnppAuditoria` | `art476_hearing_windows_disjoint` | [MxLaw/CnppAuditoria.lean#L54](MxLaw/CnppAuditoria.lean#L54) |
| 63 | `MxLaw.CnppAuditoria` | `electronic_notification_art82_vs_art87_clash` | [MxLaw/CnppAuditoria.lean#L78](MxLaw/CnppAuditoria.lean#L78) |
| 64 | `MxLaw.CnppAuditoria` | `art239_art240_seizure_polarity_inversion` | [MxLaw/CnppAuditoria.lean#L127](MxLaw/CnppAuditoria.lean#L127) |
| 65 | `MxLaw.ParchesVerificados` | `parches_inventory` | [MxLaw/ParchesVerificados.lean#L81](MxLaw/ParchesVerificados.lean#L81) |
| 66 | `MxLaw.ParchesVerificados` | `subsidio_phaseout_eliminates_cliff` | [MxLaw/ParchesVerificados.lean#L416](MxLaw/ParchesVerificados.lean#L416) |
| 67 | `MxLaw.ParchesVerificados` | `lss_art36_phaseout_eliminates_cliff` | [MxLaw/ParchesVerificados.lean#L1112](MxLaw/ParchesVerificados.lean#L1112) |
| 68 | `MxLaw.ParchesVerificados` | `resico_marginal_eliminates_all_cliffs` | [MxLaw/ParchesVerificados.lean#L559](MxLaw/ParchesVerificados.lean#L559) |
| 69 | `MxLaw.ParchesVerificados` | `cpeum_art100_tdj_recusal_fix_iff` | [MxLaw/ParchesVerificados.lean#L716](MxLaw/ParchesVerificados.lean#L716) |
| 70 | `MxLaw.SalarioMinimoCascada` | `overtime_above_smg_always_taxable` | [MxLaw/SalarioMinimoCascada.lean#L109](MxLaw/SalarioMinimoCascada.lean#L109) |
| 71 | `MxLaw.SalarioMinimoCascada` | `overtime_cliff_general_9h_and_12h` | [MxLaw/SalarioMinimoCascada.lean#L121](MxLaw/SalarioMinimoCascada.lean#L121) |
| 72 | `MxLaw.SalarioMinimoCascada` | `overtime_cliff_zlfn_hits_5uma_cap_in_2030` | [MxLaw/SalarioMinimoCascada.lean#L139](MxLaw/SalarioMinimoCascada.lean#L139) |
| 73 | `MxLaw.SalarioMinimoCascada` | `fonacot_cap_doubles_above_smg` | [MxLaw/SalarioMinimoCascada.lean#L174](MxLaw/SalarioMinimoCascada.lean#L174) |
| 74 | `MxLaw.SalarioMinimoCascada` | `prevision_social_floor_prevents_cliff` | [MxLaw/SalarioMinimoCascada.lean#L224](MxLaw/SalarioMinimoCascada.lean#L224) |
| 75 | `MxLaw.SalarioMinimoCascada` | `prevision_social_uma_erosion_2026` | [MxLaw/SalarioMinimoCascada.lean#L237](MxLaw/SalarioMinimoCascada.lean#L237) |
| 76 | `MxLaw.SalarioMinimoCascada` | `workplace_death_indemnity_2026_general_vs_zlfn` | [MxLaw/SalarioMinimoCascada.lean#L267](MxLaw/SalarioMinimoCascada.lean#L267) |
| 77 | `MxLaw.SalarioMinimoCascada` | `smg_plus_one_cent_quadruple_shock_2026` | [MxLaw/SalarioMinimoCascada.lean#L346](MxLaw/SalarioMinimoCascada.lean#L346) |
| 78 | `MxLaw.RentaCdmx` | `tope_2448d_sound_and_monotone` | [MxLaw/RentaCdmx.lean#L100](MxLaw/RentaCdmx.lean#L100) |
| 79 | `MxLaw.RentaCdmx` | `second_increase_exceeds_single_annual_cap` | [MxLaw/RentaCdmx.lean#L115](MxLaw/RentaCdmx.lean#L115) |
| 80 | `MxLaw.RentaCdmx` | `reported_2026_second_step` | [MxLaw/RentaCdmx.lean#L127](MxLaw/RentaCdmx.lean#L127) |
| 81 | `MxLaw.RentaCdmx` | `tenant_change_does_not_inherit_cap` | [MxLaw/RentaCdmx.lean#L174](MxLaw/RentaCdmx.lean#L174) |
| 82 | `MxLaw.RentaCdmx` | `deposit_tracks_capped_rent` | [MxLaw/RentaCdmx.lean#L190](MxLaw/RentaCdmx.lean#L190) |
| 83 | `MxLaw.RentaCdmx` | `registry_outer_deadline` | [MxLaw/RentaCdmx.lean#L277](MxLaw/RentaCdmx.lean#L277) |

> **Not legal advice:** Nothing in this repository constitutes legal, tax, labor, or compliance advice, nor an official determination of *vigencia*.
