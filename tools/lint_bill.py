#!/usr/bin/env python3
"""Mexican Legislative Bill Linter (structural + hygiene + quantitative ripple checker).

Applies a JSON bill patch to the pinned statutory corpus in data/ and reports:
  1. Blast radius: active intra-law and cross-law citations broken by repealing an article/fraccion.
  2. Dangling citations introduced by new or modified article text.
  3. Duplicate article keys introduced by adding an existing article number.
  4. Drafting hygiene on new/modified text:
       - salario minimo indexing (violates 2016 constitutional UMA reform)
       - mentions of extinguished federal organs (COFECE, IFT, INAI, CONEVAL, PGR, Policia Federal)
       - citations to major abrogated federal statutes (CFPP 1934, LFRASP, LFTAIPG, LFMN, COFIPE, LPI, LFRT)
       - digit-vs-word numerical mismatches (e.g. "30 (veinte)")
  5. Cross-statute quantitative ripple checks mirrored from MxLaw/BillLinter.lean
     (e.g. pending LFT Art. 87 30-day aguinaldo bill -> LISR Art. 93 fr. XIV & IMSS SBC impact).

Zero external dependencies (Python 3.11+ stdlib only). Deterministic output.
Not legal advice; structural & mathematical pre-publication check only.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

ROMAN_RE = r"[IVXLCDM]+(?:\s*(?:Bis|Ter|Qu[aá]ter))?"
ART_KEY_RE = r"\d+(?:o\.?|°)?(?:\s*[- ]\s*(?:Bis|Ter|Qu[aá]ter|Quinquies|Sexies|[A-Z]))?"

EXTINCT_ORGANS = [
    ("cofece", re.compile(r"\b(?:COFECE|Comisi[oó]n\s+Federal\s+de\s+Competencia\s+Econ[oó]mica)\b", re.I)),
    ("ift", re.compile(r"\b(?:IFT|Instituto\s+Federal\s+de\s+Telecomunicaciones)\b", re.I)),
    ("inai", re.compile(r"\b(?:INAI|IFAI|Instituto\s+Nacional\s+de\s+Transparencia)\b", re.I)),
    ("coneval", re.compile(r"\b(?:CONEVAL|Consejo\s+Nacional\s+de\s+Evaluaci[oó]n\s+de\s+la\s+Pol[ií]tica\s+de\s+Desarrollo\s+Social)\b", re.I)),
    ("policia_federal", re.compile(r"\bPolic[ií]a\s+Federal(?:\s+Preventiva)?\b", re.I)),
    ("pgr", re.compile(r"\bProcuradur[ií]a\s+General\s+de\s+la\s+Rep[uú]blica\b", re.I)),
    ("cfpp_1934", re.compile(r"\bC[oó]digo\s+Federal\s+de\s+Procedimientos\s+Penales\b", re.I)),
    ("lfrasp_2002", re.compile(r"\bLey\s+Federal\s+de\s+Responsabilidades\s+Administrativas\s+de\s+los\s+Servidores\s+P[uú]blicos\b", re.I)),
    ("lftaipg_2002", re.compile(r"\bLey\s+Federal\s+de\s+Transparencia\s+y\s+Acceso\s+a\s+la\s+Informaci[oó]n\s+P[uú]blica\s+Gubernamental\b", re.I)),
    ("lfmn_1992", re.compile(r"\bLey\s+Federal\s+sobre\s+Metrolog[ií]a\s+y\s+Normalizaci[oó]n\b", re.I)),
    ("cofipe_2008", re.compile(r"\bC[oó]digo\s+Federal\s+de\s+Instituciones\s+y\s+Procedimientos\s+Electorales\b", re.I)),
    ("lpi_1991", re.compile(r"\bLey\s+de\s+la\s+Propiedad\s+Industrial\b", re.I)),
    ("lfrt_1960", re.compile(r"\bLey\s+Federal\s+de\s+Radio\s+y\s+Televisi[oó]n\b", re.I)),
]

SMG_INDEX_RE = re.compile(
    r"\b(?:veces|d[ií]as\s+de)\s+(?:el\s+)?salario\s+m[ií]nimo(?:\s+general)?\b",
    re.I,
)

UNITS_ES = {
    "cero": 0, "un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5,
    "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12,
    "trece": 13, "catorce": 14, "quince": 15, "dieciseis": 16, "diecisiete": 17,
    "dieciocho": 18, "diecinueve": 19, "veinte": 20, "veintiun": 21, "veintiuno": 21,
    "veintiuna": 21, "veintidos": 22, "veintitres": 23, "veinticuatro": 24,
    "veinticinco": 25, "veintiseis": 26, "veintisiete": 27, "veintiocho": 28, "veintinueve": 29,
}
TENS_ES = {
    "treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60,
    "setenta": 70, "ochenta": 80, "noventa": 90,
}
HUNDREDS_ES = {
    "cien": 100, "ciento": 100, "doscientos": 200, "doscientas": 200,
    "trescientos": 300, "trescientas": 300, "cuatrocientos": 400, "cuatrocientas": 400,
    "quinientos": 500, "quinientas": 500, "seiscientos": 600, "seiscientas": 600,
    "setecientos": 700, "setecientas": 700, "ochocientos": 800, "ochocientas": 800,
    "novecientos": 900, "novecientas": 900,
}

DIGITS_THEN_WORDS_RE = re.compile(
    r"(?<![\d.])\$?\s*(\d{1,3}(?:[',]\d{3})+|\d+)(?:\.00)?\s*%?\s*\(([A-Za-zÁÉÍÓÚáéíóúñÑüÜ0-9/\s.,-]{3,90})\)"
)
WORDS_THEN_DIGITS_RE = re.compile(
    r"\b((?:(?:un|uno|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|"
    r"diecis[eé]is|diecisiete|dieciocho|diecinueve|veinte|veinti[uú]no?a?|veintid[oó]s|veintitr[eé]s|"
    r"veinticuatro|veinticinco|veintis[eé]is|veintisiete|veintiocho|veintinueve|treinta|cuarenta|cincuenta|"
    r"sesenta|setenta|ochenta|noventa|cien|ciento|doscient[oa]s|trescient[oa]s|cuatrocient[oa]s|"
    r"quinient[oa]s|seiscient[oa]s|setecient[oa]s|ochocient[oa]s|novecient[oa]s|mil|mill[oó]n|millones|y)\s+){1,6})"
    r"\(\s*\$?\s*(\d{1,3}(?:[',]\d{3})+|\d+)(?:\.00)?\s*%?\s*\)",
    re.I,
)

FRAC_CITE_RE = re.compile(
    rf"fracci[oó]n\s+({ROMAN_RE})\s+del\s+art[ií]culo\s+({ART_KEY_RE})",
    re.I,
)
ART_CITE_RE = re.compile(
    rf"art[ií]culo\s+({ART_KEY_RE})\s+(?:de\s+esta\s+(?:Ley|Constituci[oó]n)|de\s+este\s+(?:C[oó]digo|Reglamento|ordenamiento))",
    re.I,
)


def norm_key(raw: str) -> str:
    s = raw.strip().lower()
    s = re.sub(r"[o°]\.?$", "", s)
    s = re.sub(r"\s+", "-", s)
    s = s.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    return s


def citation_key(law_id: str, raw: str) -> str:
    """Citation key for a bill operation or a citation inside proposed text.

    Strips a parenthetical «(SIC)» the way the corpus already does for trailing
    errata marks, then applies the one numeral erratum whose slug would still
    miss the article: cdmx-codigo-civil prints 2448 E as «2428 (SIC) E».
    """
    key = norm_key(raw).replace("-(sic)", "")
    if law_id == "cdmx-codigo-civil" and key == "2428-e":
        return "2448-e"
    return key


def norm_frac(raw: str) -> str:
    return re.sub(r"\s+", " ", raw.strip().upper())


def parse_spanish_number(words_str: str) -> int | None:
    s = words_str.lower().translate(str.maketrans("áéíóúü", "aeiouu"))
    s = re.sub(
        r"\b(por\s+ciento|porciento|pesos.*|centavos.*|dolares.*|dias.*|horas.*|meses.*|"
        r"anos.*|veces.*|unidades.*|salarios.*|umas?.*|metros.*|kilometros.*|hectareas.*|00/100.*)\b.*$",
        "",
        s,
    ).strip()
    s = re.sub(r"[^a-z\s]", " ", s)
    toks = [t for t in s.split() if t not in ("y", "de")]
    if not toks:
        return None
    total = 0
    cur = 0
    seen = False
    for t in toks:
        if t in UNITS_ES:
            cur += UNITS_ES[t]
            seen = True
        elif t in TENS_ES:
            cur += TENS_ES[t]
            seen = True
        elif t in HUNDREDS_ES:
            cur += HUNDREDS_ES[t]
            seen = True
        elif t == "mil":
            cur = 1 if cur == 0 else cur
            total += cur * 1000
            cur = 0
            seen = True
        elif t in ("millon", "millones"):
            cur = 1 if cur == 0 else cur
            total += cur * 1000000
            cur = 0
            seen = True
        else:
            return None
    return (total + cur) if seen else None


def check_figures_in_text(text: str) -> list[dict]:
    issues = []
    for m in DIGITS_THEN_WORDS_RE.finditer(text):
        w = parse_spanish_number(m.group(2).strip())
        if w is None:
            continue
        num = int(m.group(1).replace(",", "").replace("'", ""))
        if num != w:
            issues.append({
                "kind": "figure_word_mismatch",
                "matched": m.group(0),
                "digits": num,
                "words_value": w,
            })
    for m in WORDS_THEN_DIGITS_RE.finditer(text):
        w = parse_spanish_number(m.group(1).strip())
        if w is None:
            continue
        num = int(m.group(2).replace(",", "").replace("'", ""))
        if num != w:
            issues.append({
                "kind": "figure_word_mismatch",
                "matched": m.group(0),
                "digits": num,
                "words_value": w,
            })
    return issues


def load_corpus():
    laws = {}
    with (DATA_DIR / "laws.csv").open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            laws[r["law_id"]] = r

    # units[(law_id, article_key)] -> list of unit dicts (preserving any duplicates)
    units: dict[tuple[str, str], list[dict]] = {}
    unit_by_id: dict[tuple[str, str], dict] = {}
    with (DATA_DIR / "units.csv").open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            if r["unit_kind"] != "article":
                continue
            u = {
                "law_id": r["law_id"],
                "unit_id": r["unit_id"],
                "article_key": r["article_key"],
                "is_repealed": r["is_repealed"] == "true",
                "fractions": [x for x in r["fractions"].split("|") if x],
                "repealed_fractions": [x for x in r["repealed_fractions"].split("|") if x],
            }
            units.setdefault((r["law_id"], r["article_key"]), []).append(u)
            unit_by_id[(r["law_id"], r["unit_id"])] = u

    # refs_by_target[(target_law_id, cited_key)] -> list of ref dicts
    refs_by_target: dict[tuple[str, str], list[dict]] = {}
    with (DATA_DIR / "references.csv").open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            refs_by_target.setdefault((r["target_law_id"], r["cited_key"]), []).append({
                "law_id": r["law_id"],
                "unit_id": r["unit_id"],
                "target_law_id": r["target_law_id"],
                "cited_key": r["cited_key"],
                "cited_fracciones": [x for x in r["cited_fracciones"].split("|") if x],
                "matched_text": r["matched_text"],
            })

    return laws, units, unit_by_id, refs_by_target


def analyze_aguinaldo_ripple(from_days: int, to_days: int) -> list[dict]:
    """Mirrors MxLaw/BillLinter.lean exact centavo ripple proofs."""
    uma = 11731
    smg_gen = 31504
    smg_zlfn = 44087
    exempt_uma = 30 * uma  # 351930 ($3,519.30)

    def taxable(days: int, w: int) -> int:
        return max(0, days * w - exempt_uma)

    def factor(days: int) -> int:
        return ((365 + days + 3) * 10000) // 365

    def worker_imss(fac: int, g: int) -> int:
        if g <= 945120:
            return 0
        sbc = min((g * fac) // 10000, 8798250)
        return (sbc * 2375) // 100000 + (max(0, sbc - 1055790) * 400) // 100000

    f_before = factor(from_days)
    f_after = factor(to_days)
    tax_gen_before = taxable(from_days, smg_gen)
    tax_gen_after = taxable(to_days, smg_gen)
    tax_zlfn_before = taxable(from_days, smg_zlfn)
    tax_zlfn_after = taxable(to_days, smg_zlfn)
    imss_before = worker_imss(f_before, 945121)
    imss_after = worker_imss(f_after, 945121)
    cap_before = (8798250 * 10000 + f_before - 1) // f_before
    cap_after = (8798250 * 10000 + f_after - 1) // f_after

    return [
        {
            "severity": "high",
            "rule": "cross_statute_tax_ripple",
            "affected_statute": "lisr (art. 93 fr. XIV)",
            "summary": (
                f"Subir el aguinaldo de {from_days} a {to_days} días sin reformar las 30 UMAs exentas ($3,519.30) "
                f"multiplica la base gravable en salario mínimo general de ${tax_gen_before/100:,.2f} a "
                f"${tax_gen_after/100:,.2f} ({tax_gen_after/tax_gen_before:.2f}x; {100*tax_gen_after/(to_days*smg_gen):.1f}% gravado) "
                f"y en ZLFN de ${tax_zlfn_before/100:,.2f} a ${tax_zlfn_after/100:,.2f} "
                f"({100*tax_zlfn_after/(to_days*smg_zlfn):.1f}% gravado). "
                "Nota: art. 96 párrafo 1 LISR impide retener a quien en el mes solo perciba un SMG."
            ),
            "metrics_centavos": {
                "taxable_general_before": tax_gen_before,
                "taxable_general_after": tax_gen_after,
                "taxable_zlfn_before": tax_zlfn_before,
                "taxable_zlfn_after": tax_zlfn_after,
                "universal_taxable_daily_wage_threshold": exempt_uma // to_days + 1,
            },
        },
        {
            "severity": "medium",
            "rule": "cross_statute_imss_sbc_ripple",
            "affected_statute": "lss (arts. 27, 28 y 36)",
            "summary": (
                f"El factor mínimo de integración del SBC (año 1) sube automáticamente de {f_before/10000:.4f} "
                f"a {f_after/10000:.4f}: el precipicio del art. 36 LSS al pasar de $9,451.20 a $9,451.21 se profundiza "
                f"de -${(imss_before - 1)/100:,.2f} a -${(imss_after - 1)/100:,.2f}, y el tope de 25 UMAs se alcanza "
                f"${(cap_before - cap_after)/100:,.2f}/mes antes (${cap_before/100:,.2f} -> ${cap_after/100:,.2f})."
            ),
            "metrics_centavos": {
                "factor_before_10000": f_before,
                "factor_after_10000": f_after,
                "art36_cliff_drop_before": imss_before - 1,
                "art36_cliff_drop_after": imss_after - 1,
                "cap_25_uma_gross_before": cap_before,
                "cap_25_uma_gross_after": cap_after,
            },
        },
    ]


def lint_bill(bill: dict, corpus=None) -> dict:
    laws, units, unit_by_id, refs_by_target = corpus if corpus is not None else load_corpus()
    findings: list[dict] = []

    # Track companion fixes declared in the same bill (e.g. updating a citing article)
    modified_sites = {
        (op["law_id"], f"article:{citation_key(op['law_id'], op['article_key'])}")
        for op in bill["operations"]
        if op["op"] in ("modify_article", "repeal_article")
    }

    for idx, op in enumerate(bill["operations"]):
        kind = op["op"]
        lid = op["law_id"]
        if lid not in laws:
            raise ValueError(f"Operation #{idx}: unknown law_id '{lid}' (not in {len(laws)}-law corpus)")

        if kind == "repeal_article":
            key = citation_key(lid, op["article_key"])
            for r in refs_by_target.get((lid, key), []):
                citing_u = unit_by_id.get((r["law_id"], r["unit_id"]))
                if citing_u and citing_u["is_repealed"]:
                    continue
                if (r["law_id"], r["unit_id"]) in modified_sites:
                    continue
                findings.append({
                    "severity": "error",
                    "rule": "broken_incoming_article_ref",
                    "op_index": idx,
                    "citing_law_id": r["law_id"],
                    "citing_unit_id": r["unit_id"],
                    "target_law_id": lid,
                    "target_article_key": key,
                    "cross_law": r["law_id"] != lid,
                    "matched_text": r["matched_text"],
                    "summary": (
                        f"Derogar {lid} art. {key} rompe la cita vigente en "
                        f"{r['law_id']} {r['unit_id']} («{r['matched_text']}»)."
                    ),
                })

        elif kind == "repeal_fraccion":
            key = citation_key(lid, op["article_key"])
            frac = norm_frac(op["fraccion"])
            for r in refs_by_target.get((lid, key), []):
                if frac not in [norm_frac(f) for f in r["cited_fracciones"]]:
                    continue
                citing_u = unit_by_id.get((r["law_id"], r["unit_id"]))
                if citing_u and citing_u["is_repealed"]:
                    continue
                if (r["law_id"], r["unit_id"]) in modified_sites:
                    continue
                findings.append({
                    "severity": "error",
                    "rule": "broken_incoming_fraccion_ref",
                    "op_index": idx,
                    "citing_law_id": r["law_id"],
                    "citing_unit_id": r["unit_id"],
                    "target_law_id": lid,
                    "target_article_key": key,
                    "target_fraccion": frac,
                    "cross_law": r["law_id"] != lid,
                    "matched_text": r["matched_text"],
                    "summary": (
                        f"Derogar {lid} art. {key} fr. {frac} deja rota la cita vigente en "
                        f"{r['law_id']} {r['unit_id']} («{r['matched_text']}»)."
                    ),
                })

        elif kind in ("add_article", "modify_article", "add_fraccion"):
            key = citation_key(lid, op["article_key"])
            if kind == "add_article" and (lid, key) in units:
                findings.append({
                    "severity": "error",
                    "rule": "duplicate_article_key",
                    "op_index": idx,
                    "law_id": lid,
                    "article_key": key,
                    "summary": f"El artículo {key} ya existe en {lid}; agregarlo crearía clave duplicada.",
                })
            text = op.get("text", "")
            if text:
                # 1. Check UMA desindexacion
                for m in SMG_INDEX_RE.finditer(text):
                    findings.append({
                        "severity": "warning",
                        "rule": "smg_indexing_instead_of_uma",
                        "op_index": idx,
                        "law_id": lid,
                        "article_key": key,
                        "matched_text": m.group(0),
                        "summary": (
                            f"El texto propuesto en {lid} art. {key} indexa a «{m.group(0)}» en lugar de UMA "
                            "(contrario a la desindexación constitucional DOF 2016-01-27)."
                        ),
                    })
                # 2. Check extinguished organs
                for org_key, rx in EXTINCT_ORGANS:
                    for m in rx.finditer(text):
                        findings.append({
                            "severity": "warning",
                            "rule": "extinguished_organ_reference",
                            "op_index": idx,
                            "law_id": lid,
                            "article_key": key,
                            "organ": org_key,
                            "matched_text": m.group(0),
                            "summary": (
                                f"El texto propuesto en {lid} art. {key} menciona al órgano/código extinto "
                                f"«{m.group(0)}» ({org_key})."
                            ),
                        })
                # 3. Check digits vs words
                for fig in check_figures_in_text(text):
                    findings.append({
                        "severity": "error",
                        "rule": "figure_word_mismatch",
                        "op_index": idx,
                        "law_id": lid,
                        "article_key": key,
                        **fig,
                        "summary": (
                            f"Discrepancia número vs. letra en {lid} art. {key}: "
                            f"«{fig['matched']}» ({fig['digits']} != {fig['words_value']})."
                        ),
                    })
                # 4. Check internal citations in proposed text
                for m in FRAC_CITE_RE.finditer(text):
                    cf = norm_frac(m.group(1))
                    ck = citation_key(lid, m.group(2))
                    targets = units.get((lid, ck), [])
                    if not targets:
                        findings.append({
                            "severity": "error",
                            "rule": "introduced_dangling_article",
                            "op_index": idx,
                            "law_id": lid,
                            "article_key": key,
                            "cited_key": ck,
                            "cited_fraccion": cf,
                            "matched_text": m.group(0),
                            "summary": f"La redacción propuesta cita el artículo inexistente {ck} en {lid}.",
                        })
                    else:
                        t = targets[0]
                        if t["is_repealed"]:
                            findings.append({
                                "severity": "error",
                                "rule": "introduced_repealed_article_ref",
                                "op_index": idx,
                                "law_id": lid,
                                "article_key": key,
                                "cited_key": ck,
                                "matched_text": m.group(0),
                                "summary": f"La redacción propuesta cita el artículo derogado {ck} en {lid}.",
                            })
                        elif cf in [norm_frac(x) for x in t["repealed_fractions"]]:
                            findings.append({
                                "severity": "error",
                                "rule": "introduced_repealed_fraccion_ref",
                                "op_index": idx,
                                "law_id": lid,
                                "article_key": key,
                                "cited_key": ck,
                                "cited_fraccion": cf,
                                "matched_text": m.group(0),
                                "summary": f"La redacción propuesta cita la fracción derogada {cf} del art. {ck} en {lid}.",
                            })
                        elif t["fractions"] and cf not in [norm_frac(x) for x in t["fractions"]]:
                            findings.append({
                                "severity": "error",
                                "rule": "introduced_missing_fraccion_ref",
                                "op_index": idx,
                                "law_id": lid,
                                "article_key": key,
                                "cited_key": ck,
                                "cited_fraccion": cf,
                                "matched_text": m.group(0),
                                "summary": f"La redacción propuesta cita la fracción inexistente {cf} del art. {ck} en {lid}.",
                            })
                for m in ART_CITE_RE.finditer(text):
                    ck = citation_key(lid, m.group(1))
                    targets = units.get((lid, ck), [])
                    if not targets:
                        findings.append({
                            "severity": "error",
                            "rule": "introduced_dangling_article",
                            "op_index": idx,
                            "law_id": lid,
                            "article_key": key,
                            "cited_key": ck,
                            "matched_text": m.group(0),
                            "summary": f"La redacción propuesta cita el artículo inexistente {ck} en {lid}.",
                        })
                    elif targets[0]["is_repealed"]:
                        findings.append({
                            "severity": "error",
                            "rule": "introduced_repealed_article_ref",
                            "op_index": idx,
                            "law_id": lid,
                            "article_key": key,
                            "cited_key": ck,
                            "matched_text": m.group(0),
                            "summary": f"La redacción propuesta cita el artículo derogado {ck} en {lid}.",
                        })

        elif kind == "set_parameter":
            if lid == "reforma-laboral" and op.get("parameter") == "aguinaldo_days":
                findings.extend(analyze_aguinaldo_ripple(int(op["from"]), int(op["to"])))

        else:
            raise ValueError(f"Operation #{idx}: unsupported op '{kind}'")

    return {
        "bill_id": bill["bill_id"],
        "title": bill["title"],
        "status": bill.get("status", "draft"),
        "corpus_laws_checked": len(laws),
        "operations_count": len(bill["operations"]),
        "findings_count": len(findings),
        "findings": findings,
    }


def format_report(report: dict) -> str:
    lines = [
        f"=== Linter Legislativo MX | {report['title']} ({report['bill_id']}) ===",
        f"Estatus: {report['status']} | Corpus verificado: {report['corpus_laws_checked']} leyes | "
        f"Operaciones: {report['operations_count']} | Hallazgos: {report['findings_count']}",
    ]
    if not report["findings"]:
        lines.append("  [OK] Cero hallazgos estructurales, de técnica legislativa o de cascada.")
    for i, f in enumerate(report["findings"], 1):
        lines.append(f"  {i}. [{f['severity'].upper()}] ({f['rule']}) {f['summary']}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint a Mexican legislative bill JSON against the 587-law corpus.")
    ap.add_argument("bills", nargs="*", help="Path(s) to bill JSON file(s)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--self-test", action="store_true", help="Run all bills in examples/bills/ and assert expected findings")
    args = ap.parse_args()

    corpus = load_corpus()

    if args.self_test:
        bill_files = sorted((ROOT / "examples/bills").glob("*.json"))
        assert len(bill_files) >= 3, "Expected at least 3 example bills in examples/bills/"
        results = []
        for bf in bill_files:
            bill = json.loads(bf.read_text("utf8"))
            rep = lint_bill(bill, corpus)
            if "expected_min_findings" in bill:
                assert rep["findings_count"] >= bill["expected_min_findings"], (bf.name, rep)
            results.append(rep)
            if not args.json:
                print(format_report(rep))
                print()
        if args.json:
            print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    if not args.bills:
        ap.error("Provide one or more bill JSON files, or pass --self-test.")

    results = []
    for p in args.bills:
        bill = json.loads(Path(p).read_text("utf8"))
        rep = lint_bill(bill, corpus)
        results.append(rep)
        if not args.json:
            print(format_report(rep))
            print()

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
