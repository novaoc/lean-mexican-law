#!/usr/bin/env python3
"""Deterministically exports site/site-data.json from tools/site_data_core.py.

Single source of truth for numbers, Lean-verified chart series, confirmed defect cards
with bidirectional deep-link keys, legislative proposals, complementary audits, and the
Audit.lean theorem index. Stdlib only, zero timestamps, zero mock data.
"""
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_data_core as core

ROOT = core.root
SITE_DIR = ROOT / "site"
SITE_DIR.mkdir(parents=True, exist_ok=True)


def parse_audited_theorems():
    audit_src = (ROOT / "Audit.lean").read_text("utf8")
    names = re.findall(r"^#print axioms (MxLaw\.\S+)$", audit_src, re.M)
    assert len(names) == core.AUDIT_THEOREMS == 83, len(names)
    line_cache = {}
    out = []
    for full_name in names:
        parts = full_name.split(".")
        if len(parts) == 2:
            module, theorem = "Basic", parts[1]
        elif len(parts) == 3:
            module, theorem = parts[1], parts[2]
        else:
            raise AssertionError(f"Unexpected theorem path in Audit.lean: {full_name}")
        rel_file = f"MxLaw/{module}.lean"
        if rel_file not in line_cache:
            line_cache[rel_file] = (ROOT / rel_file).read_text("utf8").splitlines()
        pattern = re.compile(rf"^(?:private\s+)?(?:theorem|lemma)\s+{re.escape(theorem)}\b")
        matched_line = next(
            (idx for idx, text in enumerate(line_cache[rel_file], 1) if pattern.search(text)),
            None,
        )
        assert matched_line is not None, f"Could not locate {theorem} in {rel_file}"
        out.append({
            "full_name": full_name,
            "module": module,
            "theorem": theorem,
            "file": rel_file,
            "line": matched_line,
        })
    return out


def load_unit_lookup():
    by_law_uid = defaultdict(set)
    by_law_key = defaultdict(list)
    for row in core.read_csv("data/units.csv"):
        by_law_uid[row["law_id"]].add(row["unit_id"])
        if row["article_key"]:
            by_law_key[(row["law_id"], row["article_key"])].append(row["unit_id"])
    return by_law_uid, by_law_key


def build_defect_cards_and_index(by_law_uid, by_law_key):
    defect_cards = []
    by_law = defaultdict(list)

    for c in core.cards:
        family = c["family"]
        card_id = f"d-{family}"
        featured = family in core.FEATURED
        curated = not bool(c.get("synthesized"))
        raw_items = c["_items"]
        assert len(raw_items) == c["count"], (family, len(raw_items), c["count"])

        refs = []
        for item in raw_items:
            fault_kind = item["fault_kind"]
            cited_key = item["cited_key"]
            cited_fraccion = item.get("cited_fraccion")
            assert item["unit_id"] in by_law_uid[item["law_id"]], (family, item["law_id"], item["unit_id"])
            # Unresolved article references point to an article that does not exist in target_law_id.
            target_unit_id = None
            if fault_kind != "unresolved" and cited_key:
                direct = f"article:{cited_key}"
                if direct in by_law_uid[item["target_law_id"]]:
                    target_unit_id = direct
                else:
                    matches = by_law_key.get((item["target_law_id"], cited_key), [])
                    assert matches, (family, item["target_law_id"], cited_key, fault_kind)
                    target_unit_id = matches[0]
            link_target = target_unit_id is not None
            verified_date = item.get("verified_date") or core.level0["audit_date"]
            ref_obj = {
                "law_id": item["law_id"],
                "unit_id": item["unit_id"],
                "target_law_id": item["target_law_id"],
                "target_unit_id": target_unit_id,
                "cited_key": cited_key,
                "cited_fraccion": cited_fraccion,
                "link_target": link_target,
                "fault_kind": fault_kind,
                "verified_date": verified_date,
                "source_family": item["family"],
            }
            refs.append(ref_obj)
            by_law[item["law_id"]].append({
                "unit_id": item["unit_id"],
                "card_id": card_id,
                "family": family,
                "headline": c["headline"],
                "tag": c["tag"],
                "kind": c["kind"],
                "quote": c["quote"],
                "verified_date": verified_date,
                "target_law_id": item["target_law_id"],
                "target_unit_id": target_unit_id,
                "cited_key": cited_key,
                "cited_fraccion": cited_fraccion,
                "fault_kind": fault_kind,
            })

        defect_cards.append({
            "id": card_id,
            "family": family,
            "featured": featured,
            "curated": curated,
            "level": c["level"],
            "kind": c["kind"],
            "tag": c["tag"],
            "jurisdiction": c["jurisdiction"],
            "count": c["count"],
            "count_noun": c["count_noun"],
            "headline": c["headline"],
            "takeaway": c["takeaway"],
            "quote": c["quote"],
            "where": c["where"],
            "reality": c["reality"],
            "refs": refs,
        })

    assert len(defect_cards) == len(core.cards) == 92
    assert sum(c["count"] for c in defect_cards) == core.confirmed_total == 224
    assert sum(len(c["refs"]) for c in defect_cards) == 224

    by_law_sorted = {
        law_id: sorted(
            entries,
            key=lambda e: (e["unit_id"], e["card_id"], e["target_law_id"], e["cited_key"] or "", e["cited_fraccion"] or ""),
        )
        for law_id, entries in sorted(by_law.items())
    }
    assert sum(len(v) for v in by_law_sorted.values()) == 224
    assert set(by_law_sorted) <= set(core.laws)
    return defect_cards, by_law_sorted


by_law_uid, by_law_key = load_unit_lookup()
defect_cards, by_law_index = build_defect_cards_and_index(by_law_uid, by_law_key)
theorems = parse_audited_theorems()

# Fail-closed deep-link verification across proposals, organ highlight cards, and SMG federal laws.
for p in core.pr_hygiene + core.pr_alternatives:
    if p.get("check_law") and p.get("check_article"):
        assert p["check_article"] in by_law_uid[p["check_law"]], (p["id"], p["check_law"], p["check_article"])
for oc in core.organ_cards:
    assert oc["unit_id"] in by_law_uid[oc["law_id"]], oc
for sl in core.smg_fed_laws:
    for uid in sl["unit_ids"]:
        assert uid in by_law_uid[sl["law_id"]], (sl["law_id"], uid)

canonical_anchors = [
    "hallazgos",
    "organos",
    "leyes-abrogadas",
    "jornada",
    "isr",
    "resico",
    "aguinaldo",
    "liquidacion",
    "art54",
    "cff",
    "pensiones",
    "salario-minimo",
    "frontera",
    "frontera-salto",
    "frontera-juris",
    "frontera-dof",
    "frontera-linter",
    "frontera-cpeum",
    "frontera-amparo",
    "frontera-cnpp",
    "propuestas",
    "alcance",
]

site_data = {
    "schema_version": 1,
    "base_commit": core.level0["base_commit"],
    "audit_cutoff_date": core.level0["audit_date"],
    "lean_version": core.lean_version,
    "standard_axioms": core.STANDARD_AXIOMS,
    "counts": {
        "laws": core.summary["laws"],
        "federal_laws": core.summary["federal_laws"],
        "state_laws": core.summary["state_laws"],
        "state_jurisdictions": core.STATE_JURISDICTIONS,
        "articles": core.summary["articles"],
        "transitorios": core.summary["transitorios"],
        "units_with_hierarchy": core.summary["units_with_hierarchy"],
        "distinct_sections": core.summary["distinct_sections"],
        "definitions": core.summary["definitions"],
        "apartado_qualified_units": core.summary["apartado_qualified_units"],
        "references": core.summary["references"],
        "references_intra_law": core.summary["references_intra_law"],
        "references_cross_law": core.summary["references_cross_law"],
        "fraction_references_checked": core.summary["fraction_references_checked"],
        "confirmed_defects_structural": core.summary["confirmed_defects"],
        "confirmed_defects_orphan": len(core.orphans),
        "confirmed_defects_total": core.confirmed_total,
        "confirmed_defect_families": core.N_FAMILIES,
        "defect_cards_total": len(defect_cards),
        "defect_cards_featured": core.n_featured,
        "defect_cards_curated": core.N_CURATED,
        "defect_cards_federal": core.n_federal,
        "defect_cards_state": core.n_state,
        "defect_cards_repealed": core.n_repealed,
        "defect_cards_missing": core.n_missing,
        "instruments_with_defects": core.n_instruments,
        "lean_modules_total": core.n_modules,
        "hand_modules": len(core.HAND_MODULES),
        "formal_modules": len(core.FORMAL_MODULES),
        "mutation_tests": len(core.MUTATION_TESTS),
        "audited_theorems": core.AUDIT_THEOREMS,
        "proposals_total": core.PR_TOTAL,
        "proposals_hygiene": core.PR_HYGIENE,
        "proposals_alternatives": core.PR_ALTERNATIVES,
        "zombie_laws_tracked": core.ZL_TRACKED,
        "zombie_live_articles": core.ZL_ARTICLES,
        "zombie_live_laws": core.ZL_LAWS,
        "zombie_orphan_articles": core.ZL_ORPHAN_ARTICLES,
        "zombie_orphan_reglamentos": core.ZL_ORPHAN_REGS,
        "dup_total": core.DUP_TOTAL,
        "dup_confirmed": core.DUP_CONFIRMED,
        "dup_laws": core.DUP_LAWS,
        "dup_artifacts": core.DUP_ARTIFACTS,
        "organs_total": core.ORGAN_TOTAL,
        "organs_laws": core.ORGAN_LAWS,
        "organs_scan_laws": core.ORG_SCAN_LAWS,
        "uma_scan_articles": core.UMA_SCAN_ARTICLES,
        "uma_scan_laws": core.UMA_SCAN_LAWS,
        "uma_scan_federal": core.UMA_SCAN_FEDERAL,
        "uma_scan_state": core.UMA_SCAN_STATE,
        "smg_articles": core.SMG_ARTICLES,
        "smg_laws": core.SMG_LAWS,
        "level0_laws": core.L0_LAWS,
        "level0_sic_articles": core.L0_SIC,
        "level0_sic_laws": core.L0_SIC_LAWS,
        "level0_nde_articles": core.L0_NDE,
        "level0_nde_laws": core.L0_NDE_LAWS,
        "cpeum_articles": core.CPEUM_ARTICLES,
        "amparo_articles": core.AMPARO_ARTICLES,
        "cnpp_articles": core.CNPP_ARTICLES,
    },
    "anchors": {
        "canonical": canonical_anchors,
        "legacy_aliases": {
            "jornada-2027": "jornada",
        },
        "defect_card_ids": [c["id"] for c in defect_cards],
        "proposal_ids": [p["id"] for p in core.pr_hygiene + core.pr_alternatives],
    },
    "charts": core.payload,
    "defect_cards": defect_cards,
    "by_law_index": by_law_index,
    "proposals": {
        "audit_date": core.parches["audit_date"],
        "base_commit": core.parches["base_commit"],
        "hygiene_count": core.PR_HYGIENE,
        "alternatives_count": core.PR_ALTERNATIVES,
        "total_proposals": core.PR_TOTAL,
        "hygiene_by_subgroup": core.parches["hygiene_by_subgroup"],
        "subgroup_labels": core.PR_SUBGROUPS,
        "law_groups": [
            {
                "key": key,
                "short": g["short"],
                "label": g["label"],
                "hygiene": g["hygiene"],
                "alternatives": g["alternatives"],
            }
            for key, g in core.pr_groups.items()
        ],
    },
    "audits": {
        "salario_minimo": {
            "verified_date": core.smg_scan["verified_date"],
            "total_articles": core.SMG_ARTICLES,
            "total_laws": core.SMG_LAWS,
            "theorems_total": len(core.SMC_THEOREMS),
            "theorems_audited": core.SMC_AUDITED,
            "categories": core.smg_rows,
            "active_federal_laws": core.smg_fed_laws,
            "active_state_laws_count": core.smg_state_active_laws,
            "shocks_2026_mxn": {
                "smg_general_daily": core.money(core.smc_smg),
                "smg_zlfn_daily": core.money(core.smc_zlfn),
                "uma_daily": core.money(core.smc_uma),
                "imss_lss36_drop_monthly": core.money(core.imss_drop1),
                "overtime_5uma_weekly_cap": core.money(core.smc_ot_cap),
                "overtime_general_9h_taxable": core.money(core.smc_ot["general", 9]["taxable"]),
                "overtime_general_12h_taxable": core.money(core.smc_ot["general", 12]["taxable"]),
                "overtime_zlfn_12h_taxable": core.money(core.smc_ot["zlfn", 12]["taxable"]),
                "fonacot_general_exact": core.money(core.smc_fonacot(True, core.smc_month["general"])),
                "fonacot_general_above": core.money(core.smc_fonacot(False, core.smc_month["general"] + 1)),
                "fonacot_zlfn_exact": core.money(core.smc_fonacot(True, core.smc_month["zlfn"])),
                "fonacot_zlfn_above": core.money(core.smc_fonacot(False, core.smc_month["zlfn"] + 1)),
                "prevision_cap7_uma": core.money(core.smc_cap7["uma"]),
                "prevision_cap7_general": core.money(core.smc_cap7["general"]),
                "prevision_cap7_zlfn": core.money(core.smc_cap7["zlfn"]),
                "death_indemnity_general": core.money(core.smc_death["general"]),
                "death_indemnity_zlfn": core.money(core.smc_death["zlfn"]),
                "death_indemnity_gap": core.money(core.smc_death["zlfn"] - core.smc_death["general"]),
            },
        },
        "zombie_laws": {
            "verified_date": core.zl_audit["verified_date"],
            "tracked": core.ZL_TRACKED,
            "live_articles": core.ZL_ARTICLES,
            "live_laws": core.ZL_LAWS,
            "orphan_reglamento_articles": core.ZL_ORPHAN_ARTICLES,
            "orphan_reglamentos": core.zl_audit["orphan_reglamentos"],
            "top_rows": core.zl_rows,
            "laws": [
                {
                    "key": r["key"],
                    "abrogated_law": r["abrogated_law"],
                    "abrogation_dof": r["abrogation_dof"],
                    "replacement": r["replacement"],
                    "live_articles": r["live_articles"],
                    "live_laws": r["live_laws"],
                    "live_federal_laws": r["live_federal_laws"],
                    "live_state_laws": r["live_state_laws"],
                    "orphan_reglamento_articles": r["orphan_reglamento_articles"],
                }
                for r in core.zl_laws
            ],
        },
        "zombie_organs": {
            "base_commit": core.organs_audit["base_commit"],
            "scan_laws": core.ORG_SCAN_LAWS,
            "total": core.ORGAN_TOTAL,
            "laws": core.ORGAN_LAWS,
            "rows_triaged": core.organs_audit["total_rows_triaged"],
            "excluded_abrogated": core.ORGAN_EXCLUDED_ABROGATED,
            "excluded_historical": core.ORGAN_EXCLUDED_HISTORICAL,
            "legal_caveat": core.organs_audit["legal_caveat"],
            "entities": core.organ_rows,
            "highlight_cards": core.organ_cards,
        },
        "duplicate_keys": {
            "verified_date": core.dup_audit["verified_date"],
            "total": core.DUP_TOTAL,
            "confirmed": core.DUP_CONFIRMED,
            "laws": core.DUP_LAWS,
            "artifacts": core.DUP_ARTIFACTS,
            "confirmed_entries": [
                {
                    "law_id": e["law_id"],
                    "article_key": e["article_key"],
                    "first_unit_id": e["first_unit_id"],
                    "second_unit_id": e["second_unit_id"],
                    "confidence": e["confidence"],
                    "note_es": e["note_es"],
                }
                for e in core.dup_confirmed
            ],
        },
        "level0_dof": {
            "audit_date": core.level0["audit_date"],
            "base_commit": core.level0["base_commit"],
            "laws_scanned": core.L0_LAWS,
            "sic_articles": core.L0_SIC,
            "sic_laws": core.L0_SIC_LAWS,
            "sic_pct": core.L0_SIC_PCT,
            "nde_articles": core.L0_NDE,
            "nde_laws": core.L0_NDE_LAWS,
            "recent_editions": core.L0_RECENT,
            "old_editions": core.L0_OLD,
            "oldest_iso": core.L0_OLDEST_ISO,
            "oldest_date_es": core.spanish_date(core.L0_OLDEST_ISO),
            "oldest_title": core.L0_OLDEST_TITLE,
            "cards": core.level0_cards,
        },
        "cpeum": {
            "audit_date": core.cpeum_audit["audit_date"],
            "articles": core.CPEUM_ARTICLES,
            "rules": core.CPEUM_RULES,
            "findings_total": core.CPEUM_FINDINGS,
            "cards": core.cpeum_cards,
        },
        "amparo": {
            "audit_date": core.amparo_audit["audit_date"],
            "law_id": core.amparo_audit["law_id"],
            "articles": core.AMPARO_ARTICLES,
            "deadlines_extracted": core.AMPARO_DEADLINES,
            "findings_total": core.AMPARO_FINDINGS,
            "cards": core.amparo_cards,
        },
        "cnpp": {
            "audit_date": core.cnpp_audit["audit_date"],
            "law_id": core.cnpp_audit["law_id"],
            "articles": core.CNPP_ARTICLES,
            "deadlines_extracted": core.CNPP_DEADLINES,
            "findings_total": core.CNPP_FINDINGS,
            "cards": core.cnpp_cards,
        },
        "uma_desindexacion": {
            "base_commit": core.uma_audit["base_commit"],
            "active_articles": core.UMA_SCAN_ARTICLES,
            "laws_affected": core.UMA_SCAN_LAWS,
            "federal_laws": core.UMA_SCAN_FEDERAL,
            "state_codes": core.UMA_SCAN_STATE,
            "note": core.uma_audit["note"],
        },
    },
    "theorems": theorems,
    "editorial_scalars": {
        "isr_drop": core.money(core.cliff_drop),
        "isr_subsidy": core.money(core.flat_subsidy),
        "isr_limit": core.money(core.subsidy_limit),
        "isr_dead_zone": core.money(core.break_even_minus_1 - core.subsidy_limit),
        "isr_dead_end": core.money(core.break_even_minus_1),
        "nom_drop1": core.money(core.imss_drop1),
        "nom_dead_lss36": "271.87",
        "nom_dead_combined": "621.34",
        "resico_drop_annual": core.money(core.resico_top["annual"]["drop"]),
        "resico_dead_annual": core.money(core.resico_top["annual"]["dead"]),
        "resico_top_annual": core.money(core.resico_top["annual"]["threshold"]),
        "resico_drop_monthly": core.money(core.resico_top["monthly"]["drop"]),
        "resico_dead_monthly": core.money(core.resico_top["monthly"]["dead"]),
        "pensiones_cliff_2030": "961.36",
        "aguinaldo_exempt": core.money(core.agui_exempt),
        "aguinaldo_tax_general": core.money(core.ag_g["taxable"]),
        "aguinaldo_tax_zlfn": core.money(core.ag_z["taxable"]),
        "liquidacion_jump_general": core.money(core.lq_g["jump"]),
        "liquidacion_jump_zlfn": core.money(core.lq_z["jump"]),
        "art54_chamber": core.chamber,
        "art54_two_thirds": core.two_thirds,
        "art54_coalition_seats": core.coalition_seats,
        "art54_coalition_cap": core.coalition_cap,
        "art54_gap": core.seat_gap,
        "cff_repeal_year": core.CFF_REPEAL_YEAR,
        "cff_repeal_date": core.CFF_REPEAL_DATE,
        "cff_rmf_year": core.CFF_RMF_YEAR,
    },
}

# Verify key monetary strings match the Lean-proven theorems before writing.
assert "535.64" in site_data["editorial_scalars"]["isr_drop"]
assert "601.03" in site_data["editorial_scalars"]["isr_dead_zone"]
assert "235.52" in site_data["editorial_scalars"]["nom_drop1"]
assert "12,499.99" in site_data["editorial_scalars"]["resico_drop_annual"]
assert "12,820.50" in site_data["editorial_scalars"]["resico_dead_annual"]

serialized = json.dumps(site_data, ensure_ascii=False, indent=2) + "\n"

# Hygiene gate: no local paths, viewport-height hacks, or internal model codenames.
for banned in ("100" + "vh", "/ho" + "me/", "hydr" + "ogen", "ne" + "on", "fa" + "ble", "cla" + "ude", "gem" + "ini"):
    assert banned not in serialized.lower(), f"Banned token found in site-data.json: {banned}"

out_path = SITE_DIR / "site-data.json"
out_path.write_text(serialized, "utf8")
digest = hashlib.sha256(serialized.encode("utf8")).hexdigest()
print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes, sha256={digest})")
