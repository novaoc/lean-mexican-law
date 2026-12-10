import MxLaw.Basic
import MxLaw.Jornada2027
import MxLaw.IsrTarifas
import MxLaw.ImssNomina2026
import MxLaw.Resico
import MxLaw.AguinaldoPtu2026
import MxLaw.LiquidacionLft
import MxLaw.Art54Pluris
import MxLaw.CffArt81_82
import MxLaw.ErrorDeSaltoScjn
import MxLaw.JurisprudenciaLaboral
import MxLaw.BillLinter
import MxLaw.CpeumAuditoria
import MxLaw.PensionesLss2030
import MxLaw.AmparoAuditoria
import MxLaw.CnppAuditoria
import MxLaw.ParchesVerificados
import MxLaw.Mutation
import MxLaw.SalarioMinimoCascada
import MxLaw.RentaCdmx

/-!
# Audit.lean — Automated Axiom Audit for All Formal Lean 4 Proof Modules

Prints the exact axioms underlying headline theorems across all 19 formal modules.
`tools/audit.sh` runs `lake env lean Audit.lean` and fails if any axiom outside Lean's
three standard axioms (`propext`, `Classical.choice`, `Quot.sound`) appears.
-/

-- 1. Core Level-1 structural soundness & completeness meta-theorems
#print axioms MxLaw.resolved_of_not_misplaced
#print axioms MxLaw.all_refs_resolved_of_nil
#print axioms MxLaw.absent_of_scanDups
#print axioms MxLaw.duplicates_complete
#print axioms MxLaw.keys_unique_of_scanDups_nil
#print axioms MxLaw.isDuplicate_sound

-- 2. Negative / mutation test suite
#print axioms MxLaw.Mutation.baseline_is_clean
#print axioms MxLaw.Mutation.mutation_deleted_article_caught
#print axioms MxLaw.Mutation.mutation_repealed_article_caught
#print axioms MxLaw.Mutation.mutation_repealed_fraccion_caught
#print axioms MxLaw.Mutation.mutation_missing_fraccion_caught
#print axioms MxLaw.Mutation.mutation_apartado_b_missing_frac_caught
#print axioms MxLaw.Mutation.mutation_duplicate_key_caught
#print axioms MxLaw.Mutation.mutation_corrupted_trie_rejected
#print axioms MxLaw.Mutation.mutation_bill_linter_rejects_unpatched_repeal

-- 3. Level-2 / Level-3 statutory proof modules
#print axioms MxLaw.Jornada2027.constitutional_compatibility
#print axioms MxLaw.Jornada2027.hours_conservation
#print axioms MxLaw.Jornada2027.transition_convergence_2030_full
#print axioms MxLaw.Jornada2027.art68_threshold_ambiguity_2027

#print axioms MxLaw.IsrTarifas.brackets_cover_all_positive
#print axioms MxLaw.IsrTarifas.subsidio_empleo_cliff_2026
#print axioms MxLaw.IsrTarifas.dead_zone_theorem_2026
#print axioms MxLaw.IsrTarifas.rmf_2026_b9_b10_micro_cliff

#print axioms MxLaw.ImssNomina2026.lss_art36_smg_cliff_2026
#print axioms MxLaw.ImssNomina2026.lss_art36_dead_zone_2026
#print axioms MxLaw.ImssNomina2026.combined_subsidio_cliff_2026
#print axioms MxLaw.ImssNomina2026.combined_subsidio_dead_zone_2026

#print axioms MxLaw.Resico.resico_annual_four_cliffs
#print axioms MxLaw.Resico.resico_annual_top_dead_zone
#print axioms MxLaw.Resico.resico_2027_cap_expansion_savings

#print axioms MxLaw.AguinaldoPtu2026.uma_drift_aguinaldo_2026
#print axioms MxLaw.AguinaldoPtu2026.aguinaldo_taxable_for_all_above_smg
#print axioms MxLaw.AguinaldoPtu2026.ptu_new_hire_vs_senior_divergence

#print axioms MxLaw.LiquidacionLft.voluntary_resignation_15yr_cliff_general
#print axioms MxLaw.LiquidacionLft.prima_antiguedad_general_exempt_vs_zlfn_taxable
#print axioms MxLaw.LiquidacionLft.art48_backpay_cap_vs_uncapped

#print axioms MxLaw.Art54Pluris.supermajority_exact_threshold
#print axioms MxLaw.Art54Pluris.coalition_vs_party_supermajority_divergence

#print axioms MxLaw.CffArt81_82.every_active_infraction_covered
#print axioms MxLaw.CffArt81_82.exact_orphan_sanctions
#print axioms MxLaw.CffArt81_82.rmf_cannot_fix_cff_orphans

#print axioms MxLaw.PensionesLss2030.lss168_dead_bands_general_2026
#print axioms MxLaw.PensionesLss2030.lss168_dead_bands_zlfn_2026
#print axioms MxLaw.PensionesLss2030.lss168_smg_employer_cliff_2026_and_2030
#print axioms MxLaw.PensionesLss2030.lisr151_deduction_cap_crossover_and_erosion

-- 4. Level-3.5 SCJN jurisprudence, Bill Linter, full-statute audits & verified patches
#print axioms MxLaw.ErrorDeSaltoScjn.no_jump_error_iff_not_has_jump
#print axioms MxLaw.ErrorDeSaltoScjn.subsidio_empleo_2026_has_jump_error
#print axioms MxLaw.ErrorDeSaltoScjn.marginal_bracket_structure_prevents_jump_error

#print axioms MxLaw.JurisprudenciaLaboral.art48_compound_overtakes_uncapped_at_month_118
#print axioms MxLaw.JurisprudenciaLaboral.issste_2026_cap_divergence

#print axioms MxLaw.BillLinter.lintBill_empty_is_clean
#print axioms MxLaw.BillLinter.replay_dof_2024_09_15_cpeum_art95_caught
#print axioms MxLaw.BillLinter.lint_aguinaldo_30d_tax_explosion

#print axioms MxLaw.CpeumAuditoria.cpeum_complete_coverage_136
#print axioms MxLaw.CpeumAuditoria.scjn_presidency_art94_vs_art97_contradiction
#print axioms MxLaw.CpeumAuditoria.tdj_art100_pigeonhole_recusal_impossible
#print axioms MxLaw.CpeumAuditoria.art74_iv_transition_budget_zero_days

#print axioms MxLaw.AmparoAuditoria.amparo_audit_counts
#print axioms MxLaw.AmparoAuditoria.extradition_art126_vs_art127_antinomy
#print axioms MxLaw.AmparoAuditoria.art158_wrong_title_reference

#print axioms MxLaw.CnppAuditoria.cnpp_audit_counts
#print axioms MxLaw.CnppAuditoria.art476_hearing_windows_disjoint
#print axioms MxLaw.CnppAuditoria.electronic_notification_art82_vs_art87_clash
#print axioms MxLaw.CnppAuditoria.art239_art240_seizure_polarity_inversion

#print axioms MxLaw.ParchesVerificados.parches_inventory
#print axioms MxLaw.ParchesVerificados.subsidio_phaseout_eliminates_cliff
#print axioms MxLaw.ParchesVerificados.lss_art36_phaseout_eliminates_cliff
#print axioms MxLaw.ParchesVerificados.resico_marginal_eliminates_all_cliffs
#print axioms MxLaw.ParchesVerificados.cpeum_art100_tdj_recusal_fix_iff

-- 5. Minimum-wage quadruple shock & 2026–2030 cascade
#print axioms MxLaw.SalarioMinimoCascada.overtime_above_smg_always_taxable
#print axioms MxLaw.SalarioMinimoCascada.overtime_cliff_general_9h_and_12h
#print axioms MxLaw.SalarioMinimoCascada.overtime_cliff_zlfn_hits_5uma_cap_in_2030
#print axioms MxLaw.SalarioMinimoCascada.fonacot_cap_doubles_above_smg
#print axioms MxLaw.SalarioMinimoCascada.prevision_social_floor_prevents_cliff
#print axioms MxLaw.SalarioMinimoCascada.prevision_social_uma_erosion_2026
#print axioms MxLaw.SalarioMinimoCascada.workplace_death_indemnity_2026_general_vs_zlfn
#print axioms MxLaw.SalarioMinimoCascada.smg_plus_one_cent_quadruple_shock_2026

-- 6. CDMX housing-lease cap, deposit, and registry (Gaceta Oficial 28 Aug 2024)
#print axioms MxLaw.RentaCdmx.tope_2448d_sound_and_monotone
#print axioms MxLaw.RentaCdmx.second_increase_exceeds_single_annual_cap
#print axioms MxLaw.RentaCdmx.reported_2026_second_step
#print axioms MxLaw.RentaCdmx.tenant_change_does_not_inherit_cap
#print axioms MxLaw.RentaCdmx.deposit_tracks_capped_rent
#print axioms MxLaw.RentaCdmx.registry_outer_deadline
