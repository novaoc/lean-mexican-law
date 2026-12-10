# Generates MxLaw/Gen/*.lean (one module per text), MxLaw.lean, faults/*.csv and summary.json from
# data/*.csv (plus verified statuses from reviews/official_verifications.json if present).
# Expected fault lists are computed here and written into each module as theorem statements;
# `lake build` fails unless the Lean 4 kernel computes the exact same results and verifies
# duplicate completeness, key absence, per-fracción repeal status, and fracción-level existence.
# Usage: python3 tools/generate.py   (standard library only; deterministic output)
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent.parent
data = root / "data"
gen = root / "MxLaw" / "Gen"
verifications_path = root / "reviews" / "official_verifications.json"
dup_audit_path = root / "reviews" / "duplicate_keys_audit.json"
zombie_laws_path = root / "reviews" / "zombie_laws_audit.json"
chunk = 400


def read(name):
    with (data / f"{name}.csv").open(encoding="utf8", newline="") as handle:
        return list(csv.DictReader(handle))


def lean_str(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t") + '"'


def lean_list(items, render, type_name):
    if not items:
        return f"([] : List {type_name})"
    return "[" + ", ".join(render(i) for i in items) + "]"


def module_name(law_id):
    return "L_" + re.sub(r"[^A-Za-z0-9]", "_", law_id)


def norm_frac(text):
    return re.sub(r"\s+", " ", text.strip().rstrip(".")).upper().replace("Á", "A")


def parse_frac_list(raw):
    if not raw:
        return []
    return list(dict.fromkeys(norm_frac(m) for m in raw.split("|") if m.strip()))


def make_ref_key(r):
    return "|".join([r["law_id"], r["unit_id"], r["span_start"] or "radar", r["position_in_span"], r["target_law_id"], r["cited_key"]])


def build_byte_trie_defs(first_map):
    trie = {"val": None, "ch": {}}
    for key, pos in first_map.items():
        cur = trie
        for byte in key.encode("utf8"):
            cur = cur["ch"].setdefault(byte, {"val": None, "ch": {}})
        cur["val"] = pos

    def render(node):
        v = f"(some {node['val']})" if node["val"] is not None else "none"
        if not node["ch"]:
            return f"(ByteTrie.node {v} [])"
        children = ", ".join(f"({b}, {render(sub)})" for b, sub in sorted(node["ch"].items()))
        return f"(ByteTrie.node {v} [{children}])"

    lines = []
    top_items = []
    for idx, (b, sub) in enumerate(sorted(trie["ch"].items())):
        dname = f"trie_{idx}"
        lines.append(f"def {dname} : ByteTrie := {render(sub)}")
        top_items.append(f"({b}, {dname})")
    root_v = f"(some {trie['val']})" if trie["val"] is not None else "none"
    lines.append(f"def keyTrie : ByteTrie := ByteTrie.node {root_v} [{', '.join(top_items)}]")
    return lines


verified_status = {}
verified_entries = []
if verifications_path.exists():
    vdata = json.loads(verifications_path.read_text("utf8"))
    verified_entries = vdata["entries"]
    for entry in verified_entries:
        cf = entry.get("cited_fraccion", "")
        if cf:
            verified_status[(entry["fault_kind"], entry["ref_key"], cf)] = entry["status"]
        else:
            verified_status[(entry["fault_kind"], entry["ref_key"])] = entry["status"]

dup_status = {}
confirmed_gazette_duplicates = 0
if dup_audit_path.exists():
    ddata = json.loads(dup_audit_path.read_text("utf8"))
    for entry in ddata.get("entries", ddata if isinstance(ddata, list) else []):
        dup_status[(entry["law_id"], entry["article_key"], entry["second_unit_id"])] = entry["verdict"]
        if entry["verdict"] == "confirmed_gazette_duplicate":
            confirmed_gazette_duplicates += 1

laws = sorted(read("laws"), key=lambda r: r["law_id"])
definitions_count = len(read("definitions")) if (data / "definitions.csv").exists() else 0
units_by_law = defaultdict(lambda: {"article": [], "transitory": []})
for row in read("units"):
    units_by_law[row["law_id"]][row["unit_kind"]].append(row)
for group in units_by_law.values():
    for kind in group:
        group[kind].sort(key=lambda r: int(r["ordinal"]))

# Printed heading "2428 (SIC) E" in the 2026-08-20 SCJN edition of cdmx-codigo-civil
# sits between 2448 D and 2448 F (three paragraphs: payment, receipts, one-month deposit).
# The «(SIC)» marks the numeral. The citation key is 2448-e; the printed number stays
# on the row so the Level-0 «(SIC)» census still counts the erratum. See CORRECTIONS.md.
cdmx_articles = units_by_law["cdmx-codigo-civil"]["article"]
cdmx_keys = [a["article_key"] for a in cdmx_articles]
art_2448_e = next(a for a in cdmx_articles if a["article_key"] == "2448-e")
idx_2448_e = cdmx_keys.index("2448-e")
assert art_2448_e["unit_id"] == "article:2448-e", art_2448_e
assert art_2448_e["number"] == "2428 (SIC) E", art_2448_e
assert art_2448_e["paragraphs"] == "3" and art_2448_e["is_repealed"] == "false", art_2448_e
assert cdmx_keys[idx_2448_e - 1] == "2448-d" and cdmx_keys[idx_2448_e + 1] == "2448-f", cdmx_keys[idx_2448_e - 1:idx_2448_e + 2]
assert "2428-sic-e" not in cdmx_keys
refs_by_target = defaultdict(list)
for row in read("references"):
    refs_by_target[row["target_law_id"]].append(row)

names = [module_name(law["law_id"]) for law in laws]
assert len(set(names)) == len(names)


def section_path(row):
    parts = [row.get(c, "") for c in ("book_id", "title_id", "chapter_id", "section_id")]
    return "/".join(p for p in parts if p)


def unit_lean(row, key, sec_ref=None):
    fr = parse_frac_list(row["fractions"])
    rfr = parse_frac_list(row.get("repealed_fractions", ""))
    inc = [m for m in row["incisos"].split("|") if m]
    rep_part = (", repealedFracciones := " + lean_list(rfr, lean_str, "String")) if rfr else ""
    sec_part = f", sectionPath := {sec_ref}" if sec_ref else ""
    return ("{ key := " + lean_str(key) + ", repealed := " + row["is_repealed"] +
            ", fracciones := " + lean_list(fr, lean_str, "String") + rep_part +
            ", incisos := " + lean_list(inc, lean_str, "String") +
            ", parrafos := " + row["paragraphs"] + sec_part + " }")


def ref_lean(r):
    pos, site, ckey, cfracs = r
    frac_part = (", citedFracs := " + lean_list(cfracs, lean_str, "String")) if cfracs else ""
    return f"{{ pos := {pos}, site := {lean_str(site)}, citedKey := {lean_str(ckey)}{frac_part} }}"


def chunked_defs(prefix, items, render, type_name):
    lines, parts = [], []
    for start in range(0, len(items), chunk):
        part = f"{prefix}_{start // chunk}"
        lines.append(f"def {part} : List {type_name} := " + lean_list(items[start:start + chunk], render, type_name))
        parts.append(part)
    body = " ++ ".join(parts) if parts else f"([] : List {type_name})"
    lines.append(f"def {prefix} : List {type_name} := {body}")
    return lines


gen.mkdir(parents=True, exist_ok=True)
expected_gen = {f"{n}.lean" for n in names}
for old in gen.glob("*.lean"):
    if old.name not in expected_gen:
        old.unlink()

fault_rows = {"unresolved": [], "repealed_targets": [], "repealed_fracciones": [], "missing_fracciones": [], "duplicate_keys": []}
totals = defaultdict(int)
for law, name in zip(laws, names):
    law_id = law["law_id"]
    articles = units_by_law[law_id]["article"]
    transitorios = units_by_law[law_id]["transitory"]
    keys = [a["article_key"] for a in articles]
    art_frac_sets = [set(parse_frac_list(a["fractions"])) for a in articles]
    art_rep_frac_sets = [set(parse_frac_list(a.get("repealed_fractions", ""))) for a in articles]
    first = {}
    duplicates = []
    for index, key in enumerate(keys):
        if key in first:
            duplicates.append((index, first[key]))
        else:
            first[key] = index

    raw_refs = sorted(
        refs_by_target[law_id],
        key=lambda r: (
            first.get(r["cited_key"], len(keys)),
            r["law_id"], r["unit_id"], r["source"], r["span_start"], r["position_in_span"], r["cited_key"],
        ),
    )
    refs, unresolved, repealed, repealed_fracs, missing_fracs = [], [], [], [], []
    for r in raw_refs:
        site = f"{r['law_id']}/{r['unit_id']}"
        position = first.get(r["cited_key"], len(keys))
        assert (position < len(keys)) == (r["resolved"] == "true"), r
        cited_fracs = parse_frac_list(r.get("cited_fracciones", ""))
        refs.append((position, site, r["cited_key"], cited_fracs))
        if position == len(keys):
            unresolved.append((site, r["cited_key"]))
            fault_rows["unresolved"].append(r)
        elif articles[position]["is_repealed"] == "true":
            repealed.append((site, r["cited_key"]))
            fault_rows["repealed_targets"].append(r)
        elif cited_fracs and art_frac_sets[position]:
            for cf in cited_fracs:
                totals["fraction_references_checked"] += 1
                if cf in art_rep_frac_sets[position]:
                    repealed_fracs.append((site, r["cited_key"], cf))
                    fault_rows["repealed_fracciones"].append({
                        **r,
                        "cited_fraccion": cf,
                        "repealed_fracciones": "|".join(sorted(art_rep_frac_sets[position])),
                    })
                elif cf not in art_frac_sets[position]:
                    missing_fracs.append((site, r["cited_key"], cf))
                    fault_rows["missing_fracciones"].append({
                        **r,
                        "cited_fraccion": cf,
                        "available_fracciones": "|".join(sorted(art_frac_sets[position])),
                    })

    for later, earlier in duplicates:
        fault_rows["duplicate_keys"].append({"law_id": law_id, "article_key": keys[later], "unit_id": articles[later]["unit_id"],
                                             "first_unit_id": articles[earlier]["unit_id"], "position": later, "first_position": earlier})

    pair = lambda p: f"({lean_str(p[0])}, {lean_str(p[1])})"
    triple = lambda p: f"({lean_str(p[0])}, {lean_str(p[1])}, {lean_str(p[2])})"
    unres_keys = sorted(set(k for _, k in unresolved))
    sec_paths = []
    sec_index = {}
    for u in articles + transitorios:
        sp = section_path(u)
        if sp and sp not in sec_index:
            sec_index[sp] = f"h_{len(sec_paths)}"
            sec_paths.append(sp)
    sec_defs = [f"def h_{i} : String := {lean_str(sp)}" for i, sp in enumerate(sec_paths)]
    sec_list_expr = "[" + ", ".join(f"h_{i}" for i in range(len(sec_paths))) + "]" if sec_paths else "([] : List String)"
    art_items = [(a, k, sec_index.get(section_path(a))) for a, k in zip(articles, keys)]
    tr_items = [(t, t["number"], sec_index.get(section_path(t))) for t in transitorios]
    edition = law.get("edition_published_at", "") or ""
    lines = [
        "-- Generated by tools/generate.py from data/*.csv. Do not edit by hand.",
        f"-- {law['short_title'] or law['title']} ({law_id})",
        "import MxLaw.Basic",
        "",
        "set_option maxRecDepth 100000",
        "",
        f"namespace MxLaw.Gen.{name}",
        "open MxLaw",
        "",
        *sec_defs,
        *chunked_defs("articles", art_items, lambda p: unit_lean(*p), "MxLaw.Unit"),
        *chunked_defs("transitorios", tr_items, lambda p: unit_lean(*p), "MxLaw.Unit"),
        f"def law : Law := {{ id := {lean_str(law_id)}, edition := {lean_str(edition)}, sections := {sec_list_expr}, articles := articles, transitorios := transitorios }}",
        *chunked_defs("refs", refs, ref_lean, "MxLaw.Ref"),
        *build_byte_trie_defs(first),
        "",
        "/-- Single-pass O(N + M) kernel check of resolution, repealed articles, repealed fracciones, and missing fracciones. -/",
        f"theorem scan_eq : scanRefs articles refs = {{ misplaced := {lean_list(unresolved, pair, '(String × String)')}, repealed := {lean_list(repealed, pair, '(String × String)')}, repealedFracs := {lean_list(repealed_fracs, triple, '(String × String × String)')}, missingFracs := {lean_list(missing_fracs, triple, '(String × String × String)')} }} := by decide +kernel",
        "/-- Completeness of `duplicate_keys` and soundness of `keyTrie` (see `MxLaw.duplicates_complete`). -/",
        f"theorem dups_complete_eq : scanDups keyTrie.lookup articles = some {lean_list(duplicates, lambda d: f'({d[0]}, {d[1]})', '(Nat × Nat)')} := by decide +kernel",
        "/-- Every unresolved key maps to `none` in `keyTrie` and therefore occurs nowhere in `articles` (see `MxLaw.absent_of_scanDups`). -/",
        f"theorem unresolved_absent : ({lean_list(unres_keys, lean_str, 'String')} : List String).all (fun k => (keyTrie.lookup k).isNone) = true := by decide +kernel",
        "/-- Every listed `(later, earlier)` pair genuinely carries the same article key (see `MxLaw.isDuplicate_sound`). -/",
        f"theorem duplicates_sound : ({lean_list(duplicates, lambda d: f'({d[0]}, {d[1]})', '(Nat × Nat)')} : List (Nat × Nat)).all (isDuplicate (keys law)) = true := by decide +kernel",
        "",
        f"end MxLaw.Gen.{name}",
        "",
    ]
    out_path = gen / f"{name}.lean"
    content = "\n".join(lines)
    if not out_path.exists() or out_path.read_text("utf8") != content:
        out_path.write_text(content, "utf8")
    totals["laws"] += 1
    totals["federal_laws" if law.get("level") == "federal" else "state_laws"] += 1
    totals["articles"] += len(articles)
    totals["transitorios"] += len(transitorios)
    totals["units_with_hierarchy"] += sum(1 for u in articles + transitorios if section_path(u))
    totals["distinct_sections"] += len(sec_paths)
    totals["apartado_qualified_units"] += sum(1 for u in articles if any(":" in m for m in parse_frac_list(u["fractions"])))
    totals["fracciones"] += sum(len([m for m in parse_frac_list(u["fractions"]) if ":" not in m]) for u in articles + transitorios)
    totals["repealed_fracciones_defined"] += sum(len([m for m in parse_frac_list(u.get("repealed_fractions", "")) if ":" not in m]) for u in articles + transitorios)
    totals["incisos"] += sum(len([m for m in u["incisos"].split("|") if m]) for u in articles + transitorios)
    totals["parrafos"] += sum(int(u["paragraphs"]) for u in articles + transitorios)
    totals["references"] += len(refs)
    totals["references_intra_law"] += sum(1 for r in raw_refs if r["law_id"] == r["target_law_id"])
    totals["references_cross_law"] += sum(1 for r in raw_refs if r["law_id"] != r["target_law_id"])
    totals["unresolved"] += len(unresolved)
    totals["repealed_targets"] += len(repealed)
    totals["repealed_fracciones"] += len(repealed_fracs)
    totals["missing_fracciones"] += len(missing_fracs)
    totals["duplicate_keys"] += len(duplicates)

handwritten_modules = ["MxLaw.Basic", "MxLaw.Jornada2027", "MxLaw.IsrTarifas", "MxLaw.ImssNomina2026", "MxLaw.Resico", "MxLaw.AguinaldoPtu2026", "MxLaw.LiquidacionLft", "MxLaw.Art54Pluris", "MxLaw.CffArt81_82", "MxLaw.ErrorDeSaltoScjn", "MxLaw.JurisprudenciaLaboral", "MxLaw.BillLinter", "MxLaw.CpeumAuditoria", "MxLaw.PensionesLss2030", "MxLaw.AmparoAuditoria", "MxLaw.CnppAuditoria", "MxLaw.ParchesVerificados", "MxLaw.Mutation", "MxLaw.SalarioMinimoCascada", "MxLaw.RentaCdmx"]
root_imports = [f"import {m}" for m in handwritten_modules] + [f"import MxLaw.Gen.{n}" for n in names]
(root / "MxLaw.lean").write_text("\n".join(root_imports) + "\n", "utf8")

ref_columns = ["ref_key", "law_id", "unit_id", "target_law_id", "cited_key", "matched_text", "correction", "extracted_target_law_id", "extracted_cited_key", "relation", "confidence_tier", "pattern_id",
               "source", "span_start", "span_end", "resolved_unit_id"]
for kind, rows in fault_rows.items():
    path = root / "faults" / f"{kind}.csv"
    if kind == "duplicate_keys":
        columns = list(rows[0]) + ["status"]
    elif kind == "repealed_fracciones":
        columns = ref_columns + ["cited_fraccion", "repealed_fracciones", "status"]
    elif kind == "missing_fracciones":
        columns = ref_columns + ["cited_fraccion", "available_fracciones", "status"]
    else:
        columns = ref_columns + ["status"]
    # Sort fault rows deterministically by ref_key (and cited_fraccion when present)
    if kind != "duplicate_keys":
        enriched = []
        for row in rows:
            rk = make_ref_key(row)
            cf = row.get("cited_fraccion", "")
            status = verified_status.get((kind, rk, cf), verified_status.get((kind, rk), "unverified"))
            enriched.append({**row, "ref_key": rk, "status": status})
        enriched.sort(key=lambda r: (r["ref_key"], r.get("cited_fraccion", "")))
        with path.open("w", encoding="utf8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(columns)
            for row in enriched:
                writer.writerow([row.get(c, "") for c in columns])
    else:
        with path.open("w", encoding="utf8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(columns)
            for row in rows:
                st = dup_status.get((row["law_id"], row["article_key"], row["unit_id"]), "unverified")
                writer.writerow([row.get(c, "") for c in columns[:-1]] + [st])

confirmed = [e for e in verified_entries if e["status"] == "confirmed_defect"]
confirmed_path = root / "faults" / "confirmed_defects.csv"
conf_cols = ["ref_key", "fault_kind", "family", "law_id", "unit_id", "target_law_id", "cited_key", "cited_fraccion", "title", "summary", "citing_quote", "target_finding", "official_dates", "verified_date", "verified_by"]
with confirmed_path.open("w", encoding="utf8", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(conf_cols)
    for e in sorted(confirmed, key=lambda x: (x["family"], x["ref_key"], x.get("cited_fraccion", ""))):
        writer.writerow([
            e["ref_key"], e["fault_kind"], e["family"], e["law_id"], e["unit_id"], e["target_law_id"], e["cited_key"],
            e.get("cited_fraccion", ""), e["title"], e["summary"], e["citing_quote"], e["target_finding"], " | ".join(e["official_dates"]),
            e["verified_date"], e["verified_by"],
        ])

totals["references_prepass"] = sum(len([r for r in v if r["source"] == "prepass"]) for v in refs_by_target.values())
totals["references_radar_links"] = totals["references"] - totals["references_prepass"]
totals["cross_law_unresolved"] = sum(1 for r in fault_rows["unresolved"] if r["law_id"] != r["target_law_id"])
totals["cross_law_repealed_targets"] = sum(1 for r in fault_rows["repealed_targets"] if r["law_id"] != r["target_law_id"])
totals["cross_law_repealed_fracciones"] = sum(1 for r in fault_rows["repealed_fracciones"] if r["law_id"] != r["target_law_id"])
totals["cross_law_missing_fracciones"] = sum(1 for r in fault_rows["missing_fracciones"] if r["law_id"] != r["target_law_id"])
totals["definitions"] = definitions_count
totals["confirmed_gazette_duplicates"] = confirmed_gazette_duplicates
if zombie_laws_path.exists():
    zdata = json.loads(zombie_laws_path.read_text("utf8"))
    totals["zombie_law_active_articles"] = zdata.get("total_live_articles", 0)
    totals["zombie_law_distinct_laws"] = zdata.get("total_distinct_live_laws", 0)
totals["confirmed_defects"] = len(confirmed)
totals["confirmed_defect_families"] = len({e["family"] for e in confirmed})
(root / "summary.json").write_text(json.dumps(dict(sorted(totals.items())), indent=1) + "\n", "utf8")
print(json.dumps(dict(sorted(totals.items()))))
