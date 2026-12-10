# Deterministically builds docs/index.html (GitHub Pages ready): a Spanish, reader-first page of
# confirmed findings and formal proofs from Mexican Law in Lean 4. Stdlib only, zero mock data.
# Every number on the page comes from summary.json, data/laws.csv, faults/confirmed_defects.csv,
# reviews/official_verifications.json, reviews/uma_desindexacion_audit.json, reviews/parches_legislativos.json,
# reviews/zombie_organs_audit.json, reviews/level0_dof_audit.json, reviews/cpeum_audit.json,
# reviews/cpeum_rules.jsonl, reviews/amparo_audit.json, reviews/cnpp_audit.json,
# reviews/zombie_laws_audit.json, reviews/duplicate_keys_audit.json,
# reviews/salario_minimo_260_leyes.json or the eighteen formal Lean
# modules (ten statutory analyses that each have a hallazgo, the CDMX rent-cap module,
# two of SCJN jurisprudence, the bill linter, the audits of the
# Constitution, of the Ley de Amparo and of the Código Nacional de Procedimientos Penales, and the
# verified patch proposals); a changed field or count crashes the build instead of drifting.
# v11: the Level-1 corpus of 758 laws (462 federal, 296 state constitutions, codes and everyday laws).
# reviews/zombie_organs_audit.json was triaged on the earlier 587-law snapshot and keeps its own total.
# v12: Level-1 closure. Every confirmed family gets a card: the curated ones below, and the rest are
# written from the fields of reviews/official_verifications.json, so a new confirmed family needs no
# copy here. Adds the abrogated laws still cited, the confirmed gazette duplicates, the mutation
# tests (MxLaw/Mutation.lean) and the axiom audit (Audit.lean, tools/audit.sh).
# v13: Hallazgo 10, the minimum-wage cascade (MxLaw/SalarioMinimoCascada.lean and
# reviews/salario_minimo_260_leyes.json), and the level-0 forensics rerun on all 758 laws.
import csv
import datetime
import difflib
import html
import itertools
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent.parent
docs_dir = root / "docs"
docs_dir.mkdir(parents=True, exist_ok=True)


def read_csv(rel):
    with (root / rel).open(encoding="utf8", newline="") as handle:
        return list(csv.DictReader(handle))


def spanish_list(parts):
    return ", ".join(parts[:-1]) + " y " + parts[-1]


summary = json.loads((root / "summary.json").read_text("utf8"))
laws = {r["law_id"]: r for r in read_csv("data/laws.csv")}
verifications = json.loads((root / "reviews/official_verifications.json").read_text("utf8"))["entries"]

# ---------------------------------------------------------------------------------------------
# Hallazgo 1: confirmed defects only, grouped by family
# ---------------------------------------------------------------------------------------------

fam_groups = defaultdict(list)
for e in verifications:
    if e["status"] == "confirmed_defect":
        fam_groups[e["family"]].append(e)

EDITORIAL_ORDER = [
    "cpeum_art79_repealed_95_ii",
    "guanajuato_constitucion_art66_art85_ii",
    "lfce_art138_repealed_12_xxii",
    "lgdnna_nonexistent_art_157",
    "cff_82_orphan_sanctions",
    "campeche_constitucion_art71_57bis",
    "rlopsrm_art61_missing_lopsrm_37_iii",
    "risat_art31_missing_12_xlv",
    "lissfam_stale_lisr_77_v",
    "guardia_nacional_outdated_numbering",
    "rlfppi_lfppi_405",
    "ags_cp_nonexistent_163_ter",
    "edomex_cp_art9_stale_crimes",
    "cdmx_cp_71ter_stale_tortura",
    "cdmx_cp_art76_repealed_259_iv",
    "coahuila_cp_art286_repealed_284_vii",
    "colima_cp_119_stale_calumnia",
    "state_cc_marriage_nullity_repealed_fracs",
    "puebla_cc_missing_frac_off_by_one",
    "oaxaca_cc_art102_repealed_100_iii",
    "jalisco_cc_art653sexies_missing_648_iii",
    "tabasco_cf_art50bis_missing_42_ix",
    "zacatecas_cf_art271_missing_272_iii",
    "sonora_cf_art173_missing_194_iii",
    "cdmx_cpc_art59_repealed_62_iv",
    "colima_cpc_art441_repealed_429_viii",
    "durango_cc_art323_repealed_262_ii",
    "queretaro_cc_art405_repealed_386_iii",
    "tabasco_cpc_art30_repealed_81_v",
    "tlaxcala_cpc_art565_repealed_554_ii",
    "nayarit_cpc_art352_missing_68_viii",
    "colima_movilidad_art305_279_vii",
    "sinaloa_hacienda_muni_art19_15_ii",
    "rlisr_stale_lisr",
    "rliva_stale_liva_5e",
    "rlan_stale_lan_27",
    "rglv_stale_lgv_175_177",
    "rlgs_publicidad_art100_repealed_86",
    "rlfprh_art120a_repealed_107_viii",
    "lvgc_stale_102_103",
    "sonora_cc_family_split",
    "hidalgo_cc_family_split",
    "lge_to_cpeum",
    "sonora_constitucion_to_cpeum",
    "tabasco_constitucion_art_61",
    "cff_to_lisr",
    "ley_reglamentaria_de_las_fracciones_i_y_ii_del_articulo_105_de_la_constitucion_p_to_cpeum",
    "rlisr_to_lisr",
    "ley_organica_de_la_procuraduria_de_la_defensa_del_contribuyente_to_cff",
]
# the curated families of the Level-1 closure: citations to the federal Constitution, between tax
# statutes and inside a state constitution
V12_FAMILIES = EDITORIAL_ORDER[42:]
# the order of the featured view; every other card follows in EDITORIAL_ORDER, then the synthesized ones
FEATURED_ORDER = (
    EDITORIAL_ORDER[:2] + V12_FAMILIES[:3] + EDITORIAL_ORDER[2:3] + V12_FAMILIES[3:4] + EDITORIAL_ORDER[3:5]
    + V12_FAMILIES[4:5] + EDITORIAL_ORDER[5:11]
)
FEATURED = set(FEATURED_ORDER)
# Families shown inside another family's card: the same regulation citing a second batch of repealed
# articles, and two state revenue laws with the same defect. Counts stay per reference.
CARD_MERGE = {
    "rlan_lan_34_35_2025": "rlan_stale_lan_27",
    "rlgv_fideicomiso_2020": "rglv_stale_lgv_175_177",
    "sonora_hacienda_art83_69_iv": "sinaloa_hacienda_muni_art19_15_ii",
    # the same repealed target cited from a second instrument, or a second repealed target of the same citing text
    "ley_reglamentaria_del_articulo_3_de_la_constitucion_politica_de_los_estados_unid_to_cpeum": "lge_to_cpeum",
    "tamaulipas_constitucion_to_cpeum": "sonora_constitucion_to_cpeum",
    "tabasco_constitucion_art_69": "tabasco_constitucion_art_61",
    "cff_to_liva": "cff_to_lisr",
}
# the Level-1 expansion to state constitutions and everyday laws, and to regulation-to-statute citations
L1_FAMILIES = EDITORIAL_ORDER[1:2] + EDITORIAL_ORDER[5:6] + EDITORIAL_ORDER[10:11] + EDITORIAL_ORDER[31:33]

# The cited target was repealed, or it never existed: one filter each (fault_kind of generate.py).
FAULT_GROUP = {
    "repealed_targets": "repealed",
    "repealed_fracciones": "repealed",
    "unresolved": "missing",
    "missing_fracciones": "missing",
}
NUMBER_WORD = {2: "Dos", 8: "Ocho"}
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
# the twelve single-reference state families confirmed for this edition
V4_FAMILIES = EDITORIAL_ORDER[19:31]

# {n} = confirmed references in the family ({n_word} spelled out), {units} = distinct citing articles, {states} and
# {y0}/{y1} = jurisdictions and first/last repeal year of a multi-state family (all computed).
# {date}/{month_year}/{year} = the single official date of a family (repeal, or the consolidated text checked).
# "quote_law" picks which law's citing quote the card shows when the first entry is not the clearest.
# "evidence" lists the official dates a card states in words; each must appear in the verification
# entries of its family, so a changed finding crashes the build.
EDITORIAL_COPY = {
    "cpeum_art79_repealed_95_ii": {
        "tag": "Fracción derogada",
        "headline": "La Constitución exige al titular de la Auditoría Superior cumplir un requisito derogado en 2024",
        "takeaway": "El artículo 79 pide a quien encabece la Auditoría Superior de la Federación cumplir las fracciones I, II, IV, V y VI del artículo 95. La reforma judicial de septiembre de 2024 derogó la fracción II.",
        "where": "Constitución Política de los Estados Unidos Mexicanos, art. 79",
        "reality": "Fracción II del art. 95 derogada en el DOF del 15 de septiembre de 2024.",
    },
    "guanajuato_constitucion_art66_art85_ii": {
        "tag": "Fracción derogada",
        "headline": "La Constitución de Guanajuato repite el error de la federal: exige al auditor superior un requisito derogado en 2025",
        "takeaway": "El artículo 66 pide a quien encabece la Auditoría Superior del Estado cumplir las fracciones I, II, V y VI del artículo 85. La reforma judicial local de agosto de 2025 derogó la fracción II, como la reforma federal de 2024 derogó la que cita el artículo 79 de la Constitución federal.",
        "where": "Constitución Política del Estado Libre y Soberano de Guanajuato, art. 66",
        "reality": "Fracción II del art. 85 derogada en el Periódico Oficial del 15 de agosto de 2025.",
    },
    "campeche_constitucion_art71_57bis": {
        "tag": "Artículo inexistente",
        "headline": "La Constitución de Campeche fija la entrega del presupuesto con el plazo de un artículo 57 bis que no existe",
        "takeaway": "La fracción XXXV del artículo 71 ordena al Ejecutivo presentar las iniciativas de Ley de Ingresos y de Presupuesto de Egresos en el plazo del artículo 57 bis. La Constitución pasa del artículo 57 al 58, y el plazo del 19 de noviembre está en el artículo 54 Bis.",
        "where": "Constitución Política del Estado de Campeche, art. 71, fracción XXXV",
        "reality": "No existe un artículo 57 bis en el texto consolidado al {date}. El plazo presupuestal está en el art. 54 Bis.",
    },
    "rlfppi_lfppi_405": {
        "tag": "Reglamento desactualizado",
        "headline": "El reglamento de propiedad industrial regula un dictamen técnico cuyo artículo se derogó en {month_year}",
        "takeaway": "Los artículos 182 y 183 del reglamento regulan el dictamen técnico del Instituto Mexicano de la Propiedad Industrial previsto en el artículo 405 de la ley. Ese artículo se derogó el {date} y el reglamento no se ha ajustado.",
        "where": "Reglamento de la Ley Federal de Protección a la Propiedad Industrial, arts. 182 y 183",
        "reality": "Art. 405 de la Ley Federal de Protección a la Propiedad Industrial derogado en el DOF del {date}.",
    },
    "colima_movilidad_art305_279_vii": {
        "tag": "Fracción inexistente",
        "headline": "La Ley de Movilidad de Colima exceptúa una fracción VII que su artículo 279 no tiene",
        "takeaway": "El artículo 305 hace una excepción con la fracción VII del artículo 279 para los permisos emergentes. Ese artículo termina en la fracción V.",
        "where": "Ley de Movilidad Sustentable para el Estado de Colima, art. 305",
        "reality": "El art. 279 va de la fracción I a la V en el texto consolidado al {date}.",
    },
    "sinaloa_hacienda_muni_art19_15_ii": {
        "tag": "Fracciones derogadas",
        "headline": "{states_word} leyes de hacienda estatales calculan impuestos con fracciones derogadas en 1979 y 2016",
        "takeaway": "En Sinaloa, el artículo 19 de la Ley de Hacienda Municipal fija el plazo para pagar el impuesto de las fracciones I y II del artículo 15, y la fracción II se derogó en 2016. En Sonora, el artículo 83 de la Ley de Hacienda niega deducciones a los ingresos de la fracción IV del artículo 69, derogada en 1979.",
        "where": "Ley de Hacienda Municipal del Estado de Sinaloa, art. 19, y Ley de Hacienda del Estado de Sonora, art. 83",
        "reality": "Fracción II del art. 15 de Sinaloa derogada en el Periódico Oficial del 13 de diciembre de 2016. Fracción IV del art. 69 de Sonora derogada en el Boletín Oficial del 31 de diciembre de 1979.",
        "quote_law": "sinaloa-ley-de-hacienda-municipal",
    },
    "lfce_art138_repealed_12_xxii": {
        "tag": "Fracción derogada",
        "headline": "La ley de competencia ordena consultar y revisar sus guías técnicas conforme a una fracción derogada en 2025",
        "takeaway": "El artículo 138 remite {n_word} veces al artículo 12, fracción XXII: para la consulta pública de las guías técnicas y para su revisión cada cinco años. La reforma de julio de 2025 derogó esa fracción.",
        "where": "Ley Federal de Competencia Económica, art. 138",
        "reality": "Fracción XXII del art. 12 derogada en el DOF del 16 de julio de 2025.",
    },
    "rlopsrm_art61_missing_lopsrm_37_iii": {
        "tag": "Fracción inexistente",
        "headline": "El reglamento de obras públicas cita la fracción III de un artículo que ahora solo tiene dos",
        "takeaway": "El artículo 61 del reglamento remite a la fracción III del artículo 37 de la Ley de Obras Públicas. La reforma de abril de 2025 digitalizó las licitaciones y dejó ese artículo con las fracciones I y II.",
        "where": "Reglamento de la Ley de Obras Públicas y Servicios Relacionados con las Mismas, art. 61",
        "reality": "Art. 37 de la ley reformado en el DOF del 16 de abril de 2025. Solo contiene las fracciones I y II.",
    },
    "risat_art31_missing_12_xlv": {
        "tag": "Fracción inexistente",
        "headline": "El Reglamento Interior del SAT delega una fracción XLV que su artículo 12 no tiene",
        "takeaway": "El artículo 31 asigna a la Administración General de Hidrocarburos las facultades de las fracciones VI, XLIII y XLV del artículo 12. Ese artículo termina en la fracción XLIV.",
        "where": "Reglamento Interior del Servicio de Administración Tributaria, art. 31",
        "reality": "El art. 12 va de la fracción I a la XLIV en el reglamento publicado en el DOF el 24 de agosto de 2015.",
    },
    "rlgs_publicidad_art100_repealed_86": {
        "tag": "Fracciones derogadas",
        "headline": "El reglamento de publicidad sanitaria exenta de aviso a tres supuestos que ya no existen",
        "takeaway": "El artículo 100 libera de aviso a la publicidad del artículo 86, fracciones II, III y V. Las tres fracciones se derogaron: dos en 2006 y una en 2014.",
        "where": "Reglamento de la Ley General de Salud en Materia de Publicidad, art. 100",
        "reality": "Fracciones II y V derogadas en el DOF del 6 de abril de 2006. Fracción III derogada en el DOF del 14 de febrero de 2014.",
    },
    "rlfprh_art120a_repealed_107_viii": {
        "tag": "Fracción derogada",
        "headline": "El reglamento de presupuesto remite a una fracción derogada en 2009",
        "takeaway": "El artículo 120-A regula el registro de los adeudos de ejercicios fiscales anteriores conforme al artículo 107, fracción VIII, del propio reglamento. Esa fracción se derogó en 2009.",
        "where": "Reglamento de la Ley Federal de Presupuesto y Responsabilidad Hacendaria, art. 120-A",
        "reality": "Fracción VIII del art. 107 derogada en el DOF del 4 de septiembre de 2009.",
    },
    "cdmx_cp_art76_repealed_259_iv": {
        "tag": "Fracción derogada",
        "headline": "El catálogo de delitos culposos de la Ciudad de México incluye una fracción derogada en 2021",
        "takeaway": "El artículo 76 cita {n_word} veces la fracción IV del artículo 259, sobre el ejercicio ilegal del servicio público. La fracción se derogó en junio de 2021.",
        "where": "Código Penal para el Distrito Federal, art. 76",
        "reality": "Fracción IV del art. 259 derogada en la Gaceta Oficial del 7 de junio de 2021.",
    },
    "coahuila_cp_art286_repealed_284_vii": {
        "tag": "Fracción derogada",
        "headline": "El Código Penal de Coahuila cita una modalidad de robo derogada en 2020",
        "takeaway": "El artículo 286 remite a las fracciones I, II, V, VI, VII y VIII del artículo 284. La fracción VII, sobre el robo en paraje solitario, se derogó en febrero de 2020.",
        "where": "Código Penal de Coahuila de Zaragoza, art. 286",
        "reality": "Fracción VII del art. 284 derogada en el Periódico Oficial del 28 de febrero de 2020.",
    },
    "state_cc_marriage_nullity_repealed_fracs": {
        "tag": "Fracciones derogadas",
        "headline": "{states_word} códigos civiles estatales conservan acciones de nulidad matrimonial por impedimentos derogados",
        "takeaway": "En {states}, {units} artículos regulan quién puede pedir la nulidad del matrimonio por un impedimento que el propio código ya derogó.",
        "where": "Códigos civiles de {states_n} estados, {units} artículos",
        "reality": "Fracciones derogadas en los periódicos oficiales de cada estado entre {y0} y {y1}.",
        "quote_law": "guerrero-codigo-civil",
    },
    "puebla_cc_missing_frac_off_by_one": {
        "tag": "Fracciones inexistentes",
        "headline": "El Código Civil de Puebla cita fracciones que sus artículos 31 y 298 no tienen",
        "takeaway": "El artículo 415 remite a la fracción XI del artículo 298, que regula el concubinato y solo tiene cuatro fracciones. Los artículos 717 y 718 citan la fracción IX del artículo 31, que termina en la VIII.",
        "where": "Código Civil para el Estado Libre y Soberano de Puebla, arts. 415, 717 y 718",
        "reality": "El art. 298 tiene cuatro fracciones y el art. 31, ocho. Los impedimentos para el matrimonio están en el art. 299.",
    },
    "oaxaca_cc_art102_repealed_100_iii": {
        "tag": "Fracción derogada",
        "headline": "El Código Civil de Oaxaca pide ratificar a los testigos de una fracción derogada en {month_year}",
        "takeaway": "El artículo 102 regula la ratificación de las declaraciones de los testigos previstos en la fracción III del artículo 100. Esa fracción se derogó el {date} y la remisión sigue en el texto vigente.",
        "where": "Código Civil para el Estado de Oaxaca, art. 102",
        "reality": "Fracción III del art. 100 derogada en el Periódico Oficial del {date}.",
    },
    "jalisco_cc_art653sexies_missing_648_iii": {
        "tag": "Fracción inexistente",
        "headline": "El Código Civil de Jalisco regula la autotutela con una fracción III que su artículo 648 no tiene",
        "takeaway": "El artículo 653-Sexies impone obligaciones al tutor de la fracción III del artículo 648. Ese artículo solo tiene las fracciones I y II, y la autotutela está en la I.",
        "where": "Código Civil del Estado de Jalisco, art. 653-Sexies",
        "reality": "El art. 648 solo contiene las fracciones I y II en el texto consolidado al {date}.",
    },
    "tabasco_cf_art50bis_missing_42_ix": {
        "tag": "Fracción inexistente",
        "headline": "El Código Fiscal de Tabasco remite a una fracción IX que su artículo 42 no tiene",
        "takeaway": "El artículo 50-Bis habla de las facultades de comprobación de la fracción IX del artículo 42. El artículo 42 de Tabasco termina en la fracción VIII; la fracción IX existe en el artículo 42 del Código Fiscal de la Federación.",
        "where": "Código Fiscal del Estado de Tabasco, art. 50-Bis",
        "reality": "El art. 42 va de la fracción I a la VIII en el texto consolidado al {date}.",
    },
    "zacatecas_cf_art271_missing_272_iii": {
        "tag": "Fracción inexistente",
        "headline": "El Código Fiscal de Zacatecas cita una fracción III que se publicó como «II (SIC)»",
        "takeaway": "El artículo 271 remite al acta de la fracción III del artículo 272. Ese artículo se publicó con las fracciones I, II y una segunda «II (SIC)» en el lugar de la III.",
        "where": "Código Fiscal del Estado de Zacatecas y sus Municipios, art. 271",
        "reality": "El art. 272 enumera «I», «II» y «II (SIC)» en el texto consolidado al {date}.",
    },
    "sonora_cf_art173_missing_194_iii": {
        "tag": "Fracción inexistente",
        "headline": "El Código Fiscal de Sonora fija un plazo conforme a una fracción III que no existe",
        "takeaway": "El artículo 173 remite al plazo para proponer comprador de la fracción III del artículo 194. Ese artículo solo tiene las fracciones I y II, y la propuesta de comprador está en la I.",
        "where": "Código Fiscal del Estado de Sonora, art. 173",
        "reality": "El art. 194 solo contiene las fracciones I y II en el texto consolidado al {date}.",
    },
    "cdmx_cpc_art59_repealed_62_iv": {
        "tag": "Fracción derogada",
        "headline": "El código procesal civil de la Ciudad de México corrige a testigos y peritos conforme a una fracción derogada en {year}",
        "takeaway": "El artículo 59 ordena corregir a testigos y peritos en los términos de la fracción IV del artículo 62. Esa fracción se derogó en {month_year}.",
        "where": "Código de Procedimientos Civiles para el Distrito Federal, art. 59",
        "reality": "Fracción IV del art. 62 derogada en la Gaceta Oficial del {date}.",
    },
    "colima_cpc_art441_repealed_429_viii": {
        "tag": "Fracción derogada",
        "headline": "El código procesal civil de Colima declara inapelables las resoluciones de una fracción derogada en {year}",
        "takeaway": "El artículo 441 declara inapelables las resoluciones dictadas en los casos de la fracción VIII del artículo 429. Esa fracción se derogó en {month_year}.",
        "where": "Código de Procedimientos Civiles para el Estado de Colima, art. 441",
        "reality": "Fracción VIII del art. 429 derogada en el Periódico Oficial del {date}.",
    },
    "durango_cc_art323_repealed_262_ii": {
        "tag": "Fracción derogada",
        "headline": "El Código Civil de Durango conserva una excepción ligada a una causal de divorcio derogada en {year}",
        "takeaway": "El artículo 323 mantiene una excepción para los efectos de la fracción II del artículo 262, que enumeraba causales de divorcio. Esa fracción se derogó en {month_year}.",
        "where": "Código Civil del Estado de Durango, art. 323",
        "reality": "Fracción II del art. 262 derogada en el Periódico Oficial del {date}.",
    },
    "queretaro_cc_art405_repealed_386_iii": {
        "tag": "Fracción derogada",
        "headline": "El Código Civil de Querétaro remite a un supuesto de adopción derogado en {year}",
        "takeaway": "El artículo 405 remite a las fracciones II y III del artículo 386, sobre el consentimiento para la adopción. La fracción III se derogó en {month_year}.",
        "where": "Código Civil del Estado de Querétaro, art. 405",
        "reality": "Fracción III del art. 386 derogada en el Periódico Oficial del {date}.",
    },
    "tabasco_cpc_art30_repealed_81_v": {
        "tag": "Fracción derogada",
        "headline": "El código procesal civil de Tabasco ordena proceder conforme a una fracción derogada en {year}",
        "takeaway": "El artículo 30 ordena proceder en la forma que indica la fracción V del artículo 81. Esa fracción se derogó en {month_year}.",
        "where": "Código de Procedimientos Civiles para el Estado de Tabasco, art. 30",
        "reality": "Fracción V del art. 81 derogada en el Periódico Oficial del {date}.",
    },
    "tlaxcala_cpc_art565_repealed_554_ii": {
        "tag": "Fracción derogada",
        "headline": "El código procesal civil de Tlaxcala fija plazos para un supuesto derogado en {year}",
        "takeaway": "El artículo 565 ordena al tribunal fijar el término en el caso de la fracción II del artículo 554. La Ley Orgánica del Poder Judicial del estado derogó esa fracción en {month_year}.",
        "where": "Código de Procedimientos Civiles para el Estado Libre y Soberano de Tlaxcala, art. 565",
        "reality": "Fracción II del art. 554 derogada por un transitorio de la Ley Orgánica del Poder Judicial, Periódico Oficial del {date}.",
    },
    "nayarit_cpc_art352_missing_68_viii": {
        "tag": "Fracción inexistente",
        "headline": "El código procesal civil de Nayarit condiciona los lanzamientos a una fracción VIII que no existe",
        "takeaway": "El artículo 352 regula el lanzamiento en las sentencias de la fracción VIII del artículo 68. Ese artículo termina en la fracción IV.",
        "where": "Código de Procedimientos Civiles para el Estado de Nayarit, art. 352",
        "reality": "El art. 68 va de la fracción I a la IV en el texto consolidado al {date}.",
    },
    "lgdnna_nonexistent_art_157": {
        "tag": "Artículo inexistente",
        "headline": "La ley de derechos de la niñez sanciona conforme a su artículo 157, pero termina en el 154",
        "takeaway": "El artículo 135 Ter regula el Registro Nacional de Obligaciones Alimentarias y castiga los informes falsos u omitidos sobre los ingresos del deudor con base en un artículo que no existe.",
        "where": "Ley General de los Derechos de Niñas, Niños y Adolescentes, art. 135 Ter",
        "reality": "La ley consta de 154 artículos. El 135 Ter se adicionó en el DOF del 8 de mayo de 2023.",
    },
    "lissfam_stale_lisr_77_v": {
        "tag": "Fracción inexistente",
        "headline": "La exención fiscal del seguro militar apunta a una fracción que ya no existe en la Ley del ISR",
        "takeaway": "El artículo 94 exenta del ISR la suma asegurada con base en el artículo 77, fracción V, de la LISR. Desde 2014, ese artículo regula la cuenta de utilidad fiscal neta (CUFIN) de las empresas y solo tiene tres fracciones.",
        "where": "Ley del ISSFAM, art. 94",
        "reality": "Las exenciones pasaron al art. 93 de la LISR publicada en el DOF el 11 de diciembre de 2013.",
    },
    "guardia_nacional_outdated_numbering": {
        "tag": "Artículos inexistentes",
        "headline": "El reglamento de la Guardia Nacional cita los artículos 100 a 105 de una ley que ahora tiene 96",
        "takeaway": "El reglamento de 2019 remite {n} veces a los artículos 100, 103, 104 y 105 «de la Ley». La nueva Ley de la Guardia Nacional, de julio de 2025, termina en el artículo 96.",
        "where": "Reglamento de la Ley de la Guardia Nacional, arts. 19, 23, 33 y 259",
        "reality": "Nueva ley publicada en el DOF el 16 de julio de 2025, con 96 artículos.",
    },
    "ags_cp_nonexistent_163_ter": {
        "tag": "Artículo inexistente",
        "headline": "El Código Penal de Aguascalientes ordena a los jueces aplicar un artículo que no existe",
        "takeaway": "El artículo 163-A, reformado en enero de 2024, remite al artículo 163 Ter. El capítulo se numera 163-A, 163-B, 163-C y 164.",
        "where": "Código Penal para el Estado de Aguascalientes, art. 163-A",
        "reality": "No existe un artículo 163 Ter. Los criterios de sanción están en el 163-B.",
    },
    "edomex_cp_art9_stale_crimes": {
        "tag": "Delitos derogados",
        "headline": "El catálogo de delitos graves del Estado de México cita un artículo de feminicidio derogado en 2016",
        "takeaway": "El artículo 9 se reformó el 4 de febrero de 2026. Aún remite al feminicidio del artículo 242 Bis, que pasó al 281 en 2016, y a seis artículos derogados en 2017.",
        "where": "Código Penal del Estado de México, art. 9",
        "reality": "Art. 242 Bis derogado el 14 de marzo de 2016. Arts. 129 a 131, 136, 137 y 140 derogados el 30 de mayo de 2017.",
    },
    "cdmx_cp_71ter_stale_tortura": {
        "tag": "Delito derogado",
        "headline": "El Código Penal de la Ciudad de México remite a los artículos de tortura derogados en 2012",
        "takeaway": "El artículo 71 Ter se reformó en 2021 y todavía menciona la tortura de los artículos 294 y 295. Ambos se derogaron en 2012 y desde 2017 la tortura se rige por una ley general.",
        "where": "Código Penal para el Distrito Federal, art. 71 Ter",
        "reality": "Arts. 294 a 298 derogados en la Gaceta Oficial del 6 de junio de 2012.",
    },
    "colima_cp_119_stale_calumnia": {
        "tag": "Delito derogado",
        "headline": "El Código Penal de Colima, reformado en 2025, todavía lista la calumnia del artículo 222",
        "takeaway": "El artículo 119 enumera los delitos de querella necesaria y aún incluye la calumnia del artículo 222, derogado en 2018.",
        "where": "Código Penal para el Estado de Colima, art. 119",
        "reality": "Art. 222 derogado por el Decreto 536, Periódico Oficial del 29 de septiembre de 2018.",
    },
    "rlisr_stale_lisr": {
        "tag": "Reglamento desactualizado",
        "headline": "El Reglamento del ISR se apoya en artículos de la ley derogados en 2020 y 2021",
        "takeaway": "Los artículos 133, 141 y 186 del reglamento invocan el artículo 84 de la LISR y el 111, que regulaba el Régimen de Incorporación Fiscal.",
        "where": "Reglamento de la Ley del ISR, arts. 133, 141 y 186",
        "reality": "Art. 84 derogado en el DOF del 8 de diciembre de 2020. Art. 111 derogado en el DOF del 12 de noviembre de 2021, con un transitorio para quienes ya tributaban en ese régimen.",
    },
    "rliva_stale_liva_5e": {
        "tag": "Reglamento desactualizado",
        "headline": "El Reglamento del IVA, sin reformas desde 2014, cita un artículo derogado en 2021",
        "takeaway": "Los artículos 1 y 22-B del reglamento remiten al artículo 5o.-E de la Ley del IVA, que desapareció junto con el Régimen de Incorporación Fiscal.",
        "where": "Reglamento de la Ley del IVA, arts. 1 y 22-B",
        "reality": "Art. 5o.-E derogado en el DOF del 12 de noviembre de 2021, con efectos desde el 1 de enero de 2022.",
    },
    "rlan_stale_lan_27": {
        "tag": "Reglamento desactualizado",
        "headline": "El Reglamento de Aguas Nacionales aplica artículos de la ley derogados en 2004 y 2025",
        "takeaway": "Los artículos 46 a 49 del reglamento regulan las concesiones de agua con base en las fracciones II, III y V del artículo 27 de la Ley de Aguas Nacionales, derogado en 2004. Los artículos 66 y 72 regulan la transmisión de derechos de agua conforme a los artículos 34 y 35, derogados en la reforma hídrica de diciembre de 2025.",
        "where": "Reglamento de la Ley de Aguas Nacionales, arts. 46 a 49, 66 y 72",
        "reality": "Art. 27 de la LAN derogado en el DOF del 29 de abril de 2004. Arts. 34 y 35 derogados en el DOF del 11 de diciembre de 2025.",
    },
    "rglv_stale_lgv_175_177": {
        "tag": "Reglamento desactualizado",
        "headline": "El Reglamento de la Ley General de Víctimas organiza una Junta Directiva suprimida en 2017 y un fideicomiso extinguido en 2020",
        "takeaway": "Los artículos 29 y 32 del reglamento regulan la Junta Directiva con base en los artículos 175, 176 y 177 de la ley, derogados en enero de 2017. Los artículos 72, 74 y 75 ordenan constituir y operar el fideicomiso del Fondo de Ayuda conforme a los artículos 135, 137 y 138, derogados con la extinción de fideicomisos de noviembre de 2020.",
        "where": "Reglamento de la Ley General de Víctimas, arts. 29, 32, 72, 74 y 75",
        "reality": "Arts. 175 a 177 de la LGV derogados en el DOF del 3 de enero de 2017. Arts. 135, 137 y 138 derogados en el DOF del 6 de noviembre de 2020.",
    },
    "lvgc_stale_102_103": {
        "tag": "Artículos derogados",
        "headline": "La Ley de Vías Generales de Comunicación, reformada en 2025, cita artículos derogados en 1993",
        "takeaway": "La fracción X del artículo 29 se reformó en julio de 2025. Aún vincula la caducidad de las concesiones con los artículos 102 y 103, derogados 32 años antes.",
        "where": "Ley de Vías Generales de Comunicación, art. 29, fracción X",
        "reality": "Arts. 102 y 103 derogados por un transitorio de la Ley de Caminos, Puentes y Autotransporte Federal, DOF del 22 de diciembre de 1993.",
    },
    "sonora_cc_family_split": {
        "tag": "Código dividido",
        "headline": "El Código Civil de Sonora conserva {n} remisiones a artículos de familia derogados",
        "takeaway": "Cuando Sonora trasladó el derecho de familia a su Código de Familia (Ley 261), {units} artículos del Código Civil quedaron apuntando a la numeración anterior.",
        "where": "Código Civil para el Estado de Sonora, {units} artículos",
        "reality": "Libro de familia derogado por la Ley 261, Boletín Oficial del 15 de octubre de 2009, vigente desde el 1 de abril de 2011.",
    },
    "hidalgo_cc_family_split": {
        "tag": "Código dividido",
        "headline": "El Código Civil de Hidalgo conserva {n} remisiones a artículos derogados, la mayoría desde 1983",
        "takeaway": "Hidalgo separó el derecho de familia de su Código Civil en 1983, pero dejó {units} artículos vigentes apuntando a la numeración derogada.",
        "where": "Código Civil para el Estado de Hidalgo, {units} artículos",
        "reality": "Artículos de familia derogados desde el Periódico Oficial del 8 de noviembre de 1983. El art. 2476 se derogó en 2017.",
    },
    "lge_to_cpeum": {
        "tag": "Fracción derogada",
        "headline": "Dos leyes educativas se apoyan en una fracción del artículo 3o. constitucional derogada en 2024",
        "takeaway": "El artículo 111 de la Ley General de Educación y los artículos 3, 31 y 43 de la ley reglamentaria de mejora continua de la educación remiten a la fracción IX del artículo 3o. de la Constitución, que creaba el sistema y el organismo de mejora continua. La reforma que extinguió a MEJOREDU derogó esa fracción.",
        "where": "Ley General de Educación, art. 111; Ley Reglamentaria del Artículo 3o. de la Constitución en Materia de Mejora Continua de la Educación, arts. 3, 31 y 43",
        "reality": "Fracción IX del art. 3o. constitucional derogada en el DOF del 20 de diciembre de 2024.",
        "evidence": ["article:3o fr. IX: (DEROGADA, D.O.F. 20 DE DICIEMBRE DE 2024)"],
    },
    "sonora_constitucion_to_cpeum": {
        "tag": "Fracción derogada",
        "headline": "Las constituciones de Sonora y Tamaulipas invocan una fracción de la Constitución federal derogada en 2019",
        "takeaway": "El artículo 64 de la Constitución de Sonora y el 91 de la de Tamaulipas facultan a sus autoridades con sujeción a la fracción XV del artículo 73 de la Constitución federal, sobre la antigua Guardia Nacional. Esa fracción se derogó con la reforma que creó la Guardia Nacional actual.",
        "where": "Constitución Política del Estado de Sonora, art. 64; Constitución Política del Estado de Tamaulipas, art. 91",
        "reality": "Fracción XV del art. 73 constitucional derogada en el DOF del 26 de marzo de 2019.",
        "evidence": ["article:73 fr. XV: (DEROGADA, D.O.F. 26 DE MARZO DE 2019)"],
    },
    "tabasco_constitucion_art_61": {
        "tag": "Artículos derogados",
        "headline": "La Constitución de Tabasco remite a dos de sus propios artículos, derogados en 2018 y 2024",
        "takeaway": "El artículo 36 faculta al Congreso local para expedir la ley reglamentaria del artículo 61, derogado en diciembre de 2024. El artículo 72, reformado en 2023, remite a los encargos del artículo 69, derogado desde 2018.",
        "where": "Constitución Política del Estado Libre y Soberano de Tabasco, arts. 36 y 72",
        "reality": "Art. 61 derogado en el Periódico Oficial del 16 de diciembre de 2024. Art. 69 derogado en el del 13 de octubre de 2018.",
        "evidence": ["el art. 61 fue derogado (P.O. 16/12/2024)", "el art. 69 fue derogado (P.O. 13/10/2018)", "reformado P.O. 04/11/2023"],
    },
    "cff_to_lisr": {
        "tag": "Artículos derogados",
        "headline": "El Código Fiscal remite a cinco artículos del ISR y a una fracción del IVA que ya se derogaron",
        "takeaway": "Los artículos 36 Bis y 81 del Código citan los artículos 59, 63, 66 y 68 de la Ley del ISR, del régimen opcional para grupos de sociedades, derogados en noviembre de 2026. El artículo 81 cita además la fracción VIII del artículo 29 de la Ley del IVA, derogada en 2002, y los artículos 83 y 84 conservan la remisión al artículo 84 de la Ley del ISR, derogado en 2020.",
        "where": "Código Fiscal de la Federación, arts. 36 Bis, 81, 83 y 84",
        "reality": "Arts. 59, 63, 66 y 68 de la LISR derogados en el DOF del 13 de noviembre de 2026. Art. 84 de la LISR, en el del 8 de diciembre de 2020. Fracción VIII del art. 29 de la LIVA, en el del 30 de diciembre de 2002.",
        "quote_unit": "article:81",
        "quote_key": "66",
        "evidence": ["(DEROGADO, D.O.F. 13 DE NOVIEMBRE DE 2026)", "(DEROGADO, D.O.F. 8 DE DICIEMBRE DE 2020)", "article:29 fr. VIII: (DEROGADA, D.O.F. 30 DE DICIEMBRE DE 2002)"],
    },
    "ley_reglamentaria_de_las_fracciones_i_y_ii_del_articulo_105_de_la_constitucion_p_to_cpeum": {
        "tag": "Fracción derogada",
        "headline": "La ley de las controversias constitucionales fija un plazo a partir de una fracción derogada en 2005",
        "takeaway": "El artículo 21 de la Ley Reglamentaria del Artículo 105 constitucional da sesenta días para demandar en los conflictos de límites «distintos de los previstos en el artículo 73, fracción IV», de la Constitución. Esa fracción se derogó en 2005.",
        "where": "Ley Reglamentaria de las Fracciones I y II del Artículo 105 de la Constitución, art. 21",
        "reality": "Fracción IV del art. 73 constitucional derogada en el DOF del 8 de diciembre de 2005.",
        "evidence": ["article:73 fr. IV: (DEROGADA, D.O.F. 8 DE DICIEMBRE DE 2005)"],
    },
    "rlisr_to_lisr": {
        "tag": "Reglamento desactualizado",
        "headline": "El Reglamento del ISR regula a las sociedades integradoras con cuatro artículos de la ley derogados en 2026",
        "takeaway": "Los artículos 20 y 97 del reglamento remiten a los artículos 61, 63, 68 y 69 de la Ley del ISR, del régimen opcional para grupos de sociedades. Los cuatro se derogaron en noviembre de 2026.",
        "where": "Reglamento de la Ley del ISR, arts. 20 y 97",
        "reality": "Arts. 61, 63, 68 y 69 de la LISR derogados en el DOF del 13 de noviembre de 2026.",
        "evidence": ["Artículo 61. (DEROGADO, D.O.F. 13 DE NOVIEMBRE DE 2026)", "Artículo 69. (DEROGADO, D.O.F. 13 DE NOVIEMBRE DE 2026)"],
    },
    "ley_organica_de_la_procuraduria_de_la_defensa_del_contribuyente_to_cff": {
        "tag": "Artículo derogado",
        "headline": "La ley de la PRODECON ordena valorar pruebas conforme a un artículo del Código Fiscal derogado en 2005",
        "takeaway": "El artículo 21 de la Ley Orgánica de la Procuraduría de la Defensa del Contribuyente remite a «los artículos 130 y 234 del Código Fiscal de la Federación». El 234 se derogó cuando el juicio contencioso pasó a la Ley Federal de Procedimiento Contencioso Administrativo.",
        "where": "Ley Orgánica de la Procuraduría de la Defensa del Contribuyente, art. 21",
        "reality": "Art. 234 derogado por el segundo transitorio de la Ley Federal de Procedimiento Contencioso Administrativo, DOF del 1 de diciembre de 2005.",
        "evidence": ["SEGUNDO TRANSITORIO DE LA LEY FEDERAL DE PROCEDIMIENTO CONTENCIOSO ADMINISTRATIVO, D.O.F. 1 DE DICIEMBRE DE 2005"],
    },
}

# ---------------------------------------------------------------------------------------------
# Hallazgo 8: CFF arts. 81-82, parsed from the Lean module that proves the orphan sanctions
# (MxLaw/CffArt81_82.lean: art81Fractions, art82Brackets, exact_orphan_sanctions)
# ---------------------------------------------------------------------------------------------

cff_src = (root / "MxLaw/CffArt81_82.lean").read_text("utf8")
art81 = [(m, rep == "true") for m, rep in re.findall(r'\{ marker := "([IVXL]+)", repealed := (true|false) \}', cff_src)]
brackets = [
    {"fraction": frac, "unit": unit, "lo": int(lo), "hi": int(hi), "targets": re.findall(r'"([IVXL]+)"', targets)}
    for frac, unit, lo, hi, targets in re.findall(
        r'art82Fraction := "([IVXL]+)".*?unit := BracketUnit\.(\w+), minVal := (\d+), maxVal := (\d+), targetArt81 := \[([^\]]*)\]',
        cff_src,
    )
]
repealed_81 = {m for m, rep in art81 if rep}
orphan_brackets = [b for b in brackets if repealed_81 & set(b["targets"])]
assert len(art81) == 46 and len(brackets) == 59, (len(art81), len(brackets))
assert [b["fraction"] for b in orphan_brackets] == ["XIII", "XV"], orphan_brackets
assert all(b["unit"] == "mxnCentavos" and b["targets"] == [b["fraction"]] for b in orphan_brackets)

# DOF 2013-12-09 repeal and RMF 2026 Anexo 5 amounts, per the module docstring of CffArt81_82.lean.
CFF_REPEAL_YEAR, CFF_RMF_YEAR = 2013, 2026
CFF_REPEAL_DATE = "9 de diciembre de 2013"
assert "9 December 2013" in cff_src and "RMF 2026 Anexo 5" in cff_src
cff_years = CFF_RMF_YEAR - CFF_REPEAL_YEAR


def pesos(centavos):
    assert centavos % 100 == 0, centavos
    return f"${centavos // 100:,}"


orphans = {b["fraction"]: {"lo": pesos(b["lo"]), "hi": pesos(b["hi"])} for b in orphan_brackets}
cff_tiles = []
for marker, rep in art81:
    n_brackets = sum(marker in b["targets"] for b in brackets)
    state = "orphan" if marker in orphans else ("repealed" if rep else "active")
    assert (state == "active") == (not rep) and (state == "repealed") == (rep and n_brackets == 0), marker
    assert state != "active" or n_brackets > 0, marker
    cff_tiles.append({"m": marker, "s": state, "n": n_brackets})
cff_counts = {s: sum(t["s"] == s for t in cff_tiles) for s in ("active", "repealed", "orphan")}

# ---------------------------------------------------------------------------------------------
# Hallazgo 2: jornada 2026-2030, parsed from MxLaw/Jornada2027.lean
# ---------------------------------------------------------------------------------------------

jornada_src = (root / "MxLaw/Jornada2027.lean").read_text("utf8")


def lean_year_table(name):
    block = re.search(rf"def {name} : TransitionYear → HalfHours\n((?:  \| \.y\d{{4}} => \d+.*\n)+)", jornada_src).group(1)
    table = {int(y): int(v) for y, v in re.findall(r"\.y(\d{4}) => (\d+)", block)}
    assert all(v % 2 == 0 for v in table.values()), table
    return {y: v // 2 for y, v in table.items()}


ordinary = lean_year_table("segundoWeeklyOrdinary")
cuarto = lean_year_table("cuartoWeeklyOvertime")
literal_66 = int(re.search(r"def art66LiteralWeekly : HalfHours := (\d+)", jornada_src).group(1)) // 2
years = sorted(ordinary)
assert years == [2026, 2027, 2028, 2029, 2030] and sorted(cuarto) == years
reform_years = years[1:]
# 2026 is the pre-reform year: the reformed art. 66 enters into force on 2027-01-01, so both
# readings share the transitorio Cuarto figure there.
literal_path = [cuarto[2026]] + [literal_66] * len(reform_years)
ambiguous_years = [y for y in reform_years if cuarto[y] != literal_66]
assert ambiguous_years == [2027, 2028, 2029] and cuarto[2030] == literal_66

# Witness weeks of art68_threshold_ambiguity_2027/_2028/_2029 (overtime hours in each schedule).
WITNESS_OVERTIME = {2027: 10, 2028: 12, 2029: 12}
for y, ot in WITNESS_OVERTIME.items():
    assert f"witness{y}Overtime{ot}h" in jornada_src, (y, ot)
# art58_distribution_ambiguity_2027: 4x10 h + 6 h gives 8 h or 0 h of overtime.
assert "totalOvertime w .y2027 .dailyCapBinds = 16" in jornada_src
assert "totalOvertime w .y2027 .agreementRedistributes = 0" in jornada_src


def overtime_pay(hours, double_cap):
    return 2 * min(hours, double_cap) + 3 * max(hours - double_cap, 0)


def spread_pct(y):
    # transitorio Séptimo divisors: daily wage / 8 against seven daily wages / weekly cap
    return f"{(7 * 8 / ordinary[y] - 1) * 100:.1f}"


JORNADA_COPY = {
    2027: {
        "lead": "2027, primer año de la reforma.",
        "callout": "En una semana de 56 horas (46 ordinarias y 10 extra), las dos lecturas del artículo 68 difieren en una hora de salario. Esa misma semana arroja tres bases distintas de cotización ante el IMSS, según cómo se interprete el artículo 27, fracción IX, de la Ley del Seguro Social.",
        "pay": "La décima hora extra se paga al triple si rige el tope de 9 horas del transitorio Cuarto, o al doble si prevalece el de 12 del artículo 66.",
    },
    2028: {
        "lead": "2028, la brecha en el pago se duplica.",
        "callout": "La semana ordinaria baja a 44 horas y el tope transitorio sube a 10. En una semana con 12 horas extra, ambas lecturas se separan por dos horas de salario.",
        "pay": "Las horas extra 11 y 12 se pagan al triple con el tope transitorio de 10 horas, o al doble con el límite de 12 del artículo 66.",
    },
    2029: {
        "lead": "2029, último año de transición.",
        "callout": "La semana ordinaria baja a 42 horas y el tope transitorio sube a 11. Solo la duodécima hora extra queda en disputa, pero sigue pagándose distinto según la lectura.",
        "pay": "La hora extra número 12 se paga al triple con el tope transitorio de 11 horas, o al doble con el límite de 12.",
    },
    2030: {
        "lead": "2030, las dos lecturas coinciden.",
        "callout": "El tope transitorio alcanza las 12 horas —el mismo límite que fija el artículo 66. Lean demuestra que, para cualquier horario posible, ambas lecturas pagan exactamente lo mismo.",
        "pay": "Sin brecha. El transitorio Cuarto y el artículo 66 fijan el mismo tope de 12 horas, así que cualquier semana se paga igual.",
    },
}

jornada = {}
for y in reform_years:
    ot = WITNESS_OVERTIME.get(y, literal_66)
    pay_a, pay_b = overtime_pay(ot, cuarto[y]), overtime_pay(ot, literal_66)
    jornada[str(y)] = {**JORNADA_COPY[y], "ot": ot, "pay_a": pay_a, "pay_b": pay_b, "spread": spread_pct(y)}
# README / theorem statements: +1, +2, +1 hourly wages in 2027-2029, none in 2030.
assert [jornada[str(y)]["pay_a"] - jornada[str(y)]["pay_b"] for y in reform_years] == [1, 2, 1, 0]
assert [jornada[str(y)]["spread"] for y in reform_years] == ["21.7", "27.3", "33.3", "40.0"]

# ---------------------------------------------------------------------------------------------
# Hallazgo 3: ISR 2026 and the Subsidio para el Empleo, parsed from MxLaw/IsrTarifas.lean
# (bracketAt, subsidio_empleo_cliff_2026, dead_zone_theorem_2026, subsidy_effective_zero_tax_band,
# rmf_2026_b9_b10_micro_cliff). The model below mirrors the Lean definitions in integer centavos
# and must reproduce every value the kernel proved.
# ---------------------------------------------------------------------------------------------

isr_src = (root / "MxLaw/IsrTarifas.lean").read_text("utf8")


def lean_nat(src, name):
    return int(re.search(rf"^def {name} : \w+ := (\d+)$", src, re.M).group(1))


isr_brackets = [
    {"lower": int(lo), "upper": None if up == "none" else int(up.split()[1]), "fee": int(fee), "bps": int(bps)}
    for lo, up, fee, bps in re.findall(
        r"\{ lower := (\d+),\s+upper := (none|some \d+),\s+fixedFee := (\d+),\s+rateBps := (\d+) \}", isr_src
    )
]
assert len(isr_brackets) == 11 and isr_brackets[0]["lower"] == 1 and isr_brackets[-1]["upper"] is None
assert all(a["upper"] + 1 == b["lower"] for a, b in zip(isr_brackets, isr_brackets[1:]))

subsidy_limit = lean_nat(isr_src, "subsidyLimit2026")
flat_subsidy = lean_nat(isr_src, "flatSubsidy2026")
break_even_minus_1 = lean_nat(isr_src, "breakEvenMinus1")
first_break_even = lean_nat(isr_src, "firstBreakEven")
zero_tax_ceiling = lean_nat(isr_src, "zeroTaxCeiling2026")
assert (subsidy_limit, flat_subsidy) == (1149266, 53565), (subsidy_limit, flat_subsidy)
assert (break_even_minus_1, first_break_even, zero_tax_ceiling) == (1209369, 1209370, 822283)


def isr_bracket(g):
    return next(b for b in isr_brackets if b["lower"] <= g and (b["upper"] is None or g <= b["upper"]))


def isr_scaled(g):
    b = isr_bracket(g)
    return 10000 * b["fee"] + (g - b["lower"]) * b["bps"]


def isr_tariff(g):
    return isr_scaled(g) // 10000


def isr_subsidy(g):
    return flat_subsidy if 1 <= g <= subsidy_limit else 0


def isr_withheld(g):
    return max(isr_tariff(g) - isr_subsidy(g), 0)


def net_pay(g):
    return g - isr_withheld(g)


step_gross = subsidy_limit + 1
# each tuple: the statement as the Lean kernel checked it, and the same value from the model above
ISR_PROVEN = [
    ("grossIsrCentavos 1149266 = 89141", isr_tariff(subsidy_limit)),
    ("subsidy2026 1149266 = 53565", isr_subsidy(subsidy_limit)),
    ("netIsrWithSubsidy 1149266 = 35576", isr_withheld(subsidy_limit)),
    ("netPayWithSubsidy 1149266 = 1113690", net_pay(subsidy_limit)),
    ("grossIsrCentavos 1149267 = 89141", isr_tariff(step_gross)),
    ("subsidy2026 1149267 = 0", isr_subsidy(step_gross)),
    ("netIsrWithSubsidy 1149267 = 89141", isr_withheld(step_gross)),
    ("netPayWithSubsidy 1149267 = 1060126", net_pay(step_gross)),
    ("netPayWithSubsidy 1149266 - netPayWithSubsidy 1149267 = 53564", net_pay(subsidy_limit) - net_pay(step_gross)),
    ("breakEvenMinus1 - subsidyLimit2026 = 60103", break_even_minus_1 - subsidy_limit),
    ("netPayWithSubsidy (breakEvenMinus1 + 1) = 1113690", net_pay(first_break_even)),
    ("netIsrWithSubsidy (zeroTaxCeiling2026 + 1) = 1", isr_withheld(zero_tax_ceiling + 1)),
    ("grossIsrCentavos (upperOf ⟨8, by decide⟩) = 3700967", isr_tariff(isr_brackets[8]["upper"])),
    ("grossIsrCentavos (bracketAt ⟨9, by decide⟩).lower = 3700969", isr_tariff(isr_brackets[9]["lower"])),
    ("netPayArt96 14188066 = 10487099", isr_brackets[8]["upper"] - isr_tariff(isr_brackets[8]["upper"])),
    ("netPayArt96 14188067 = 10487098", isr_brackets[9]["lower"] - isr_tariff(isr_brackets[9]["lower"])),
]
for statement, value in ISR_PROVEN:
    assert statement in isr_src, statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
for theorem in ("dead_zone_theorem_2026", "subsidy_effective_zero_tax_band", "pure_art96_net_pay_almost_monotone"):
    assert f"theorem {theorem}" in isr_src, theorem

cliff_drop = net_pay(subsidy_limit) - net_pay(step_gross)
dead_zone = break_even_minus_1 - subsidy_limit
assert first_break_even == break_even_minus_1 + 1 and step_gross == 1149267
assert net_pay(break_even_minus_1) < net_pay(subsidy_limit) == net_pay(first_break_even)
assert isr_withheld(zero_tax_ceiling) == 0 and isr_tariff(zero_tax_ceiling) == flat_subsidy

micro_lo, micro_hi = isr_brackets[8]["upper"], isr_brackets[9]["lower"]
assert (micro_lo, micro_hi) == (14188066, 14188067)
# cuota fija of the tenth bracket if the ninth were continued exactly, in 1/10000 of a centavo
micro_exact_scaled = 10000 * isr_brackets[8]["fee"] + (micro_hi - isr_brackets[8]["lower"]) * isr_brackets[8]["bps"]
assert micro_exact_scaled == 37009681200 and isr_brackets[9]["fee"] == 3700969
assert "DOF 2025-12-28" in isr_src and "RMF 2026 Anexo 8" in isr_src and "Feb–Dec 2026" in isr_src


def money(centavos):
    return f"${centavos // 100:,}.{centavos % 100:02d}"


assert micro_exact_scaled % 100 == 0
micro_exact = f"${micro_exact_scaled // 10**6:,}.{micro_exact_scaled % 10**6 // 100:04d}"
assert [money(v) for v in (subsidy_limit, flat_subsidy, net_pay(subsidy_limit), net_pay(step_gross), cliff_drop)] == [
    "$11,492.66", "$535.65", "$11,136.90", "$10,601.26", "$535.64"]
assert [money(v) for v in (dead_zone, first_break_even, zero_tax_ceiling, micro_lo, micro_hi)] == [
    "$601.03", "$12,093.70", "$8,222.83", "$141,880.66", "$141,880.67"]
assert (money(isr_brackets[9]["fee"]), micro_exact) == ("$37,009.69", "$37,009.6812")

# Chart window: $10,800 to $12,400 gross lies inside one bracket, so the net-pay line is straight
# between the plotted points (up to centavo truncation).
ISR_X0, ISR_X1, ISR_XSTEP = 1080000, 1240000, 40000
ISR_Y0, ISR_Y1, ISR_YSTEP = 1040000, 1150000, 20000
assert isr_bracket(ISR_X0) is isr_bracket(ISR_X1)
isr_points = {
    name: {"g": g, "net": net_pay(g)}
    for name, g in (("start", ISR_X0), ("top", subsidy_limit), ("bottom", step_gross), ("be", first_break_even), ("end", ISR_X1))
}
assert all(ISR_Y0 < pt["net"] < ISR_Y1 for pt in isr_points.values()), isr_points

ISR_PRESETS = [
    ("cero", "Cero ISR", zero_tax_ceiling,
     "Hasta {g}, el ISR queda en cero.",
     "El subsidio de {subsidy} cubre completo el impuesto que marca la tarifa. Un centavo más arriba empieza la retención."),
    ("tope", "Tope", subsidy_limit,
     "{g}, el último sueldo con subsidio.",
     "La tarifa marca {tariff} de ISR y el subsidio lo baja a {withheld}. Quedan {net} netos."),
    ("escalon", "Escalón", step_gross,
     "{g}, un centavo más.",
     "El subsidio desaparece y se retienen los {tariff} completos. Quedan {net} netos: {drop} menos por ganar un centavo más."),
    ("equilibrio", "Equilibrio", first_break_even,
     "{g}, el punto de equilibrio.",
     "Es el primer sueldo que vuelve a dejar {net} netos. Todos los sueldos intermedios, una franja de {dead}, dejan menos que el tope."),
]
isr_presets = {}
for key, name, g, lead, callout in ISR_PRESETS:
    fmt = {
        "g": money(g), "tariff": money(isr_tariff(g)), "subsidy": money(isr_subsidy(g)),
        "withheld": money(isr_withheld(g)), "net": money(net_pay(g)),
        "drop": money(cliff_drop), "dead": money(dead_zone),
    }
    isr_presets[key] = {
        "gc": g, "netc": net_pay(g), "pill": f"{name} ({fmt['g']})",
        "lead": lead.format(**fmt), "callout": callout.format(**fmt),
        **{k: fmt[k] for k in ("g", "tariff", "subsidy", "withheld", "net")},
    }
ISR_DEFAULT = "escalon"

ISR_LABELS = {
    "cap": f"Tope: {money(subsidy_limit)}", "top": f"{money(net_pay(subsidy_limit))} netos",
    "bottom": f"{money(net_pay(step_gross))} netos", "drop": f"−{money(cliff_drop)}", "sub": "por ganar $0.01 más",
    "dead": f"Zona muerta: {money(dead_zone)} de sueldo bruto", "dead_short": money(dead_zone),
    "be": money(first_break_even),
}

# ---------------------------------------------------------------------------------------------
# Hallazgo 3, second view: worker IMSS quotas on top of ISR, parsed from MxLaw/ImssNomina2026.lean
# (workerImssMonthlyFromGross, realNetPayMonthly, lss_art36_smg_cliff_2026, lss_art36_dead_zone_2026,
# combined_subsidio_cliff_2026, combined_subsidio_dead_zone_2026, cap_25_uma_marginal_zero).
# ---------------------------------------------------------------------------------------------

imss_src = (root / "MxLaw/ImssNomina2026.lean").read_text("utf8")
uma_daily = lean_nat(imss_src, "umaDaily2026")
smg_daily = lean_nat(imss_src, "smgDaily2026")
month_days = lean_nat(imss_src, "monthDays")
integration_bps = lean_nat(imss_src, "minIntegrationFactorBps")
# worker rates in 1/100000 of the contribution base (LSS arts. 25, 106, 107, 147 and 168)
imss_base_parts = [lean_nat(imss_src, n) for n in ("emWorkerRate", "gmPensionWorkerRate", "ivWorkerRate", "cesantiaVejezWorkerRate")]
imss_base_rate = sum(imss_base_parts)
imss_excess_rate = lean_nat(imss_src, "excess3UmaWorkerRate")
assert (uma_daily, smg_daily, month_days, integration_bps) == (11731, 31504, 30, 10493)
assert (imss_base_parts, imss_base_rate, imss_excess_rate) == ([250, 375, 625, 1125], 2375, 400)
assert "def baseWorkerRate : Nat := emWorkerRate + gmPensionWorkerRate + ivWorkerRate + cesantiaVejezWorkerRate" in imss_src
assert "250 + 375 + 625 + 1125 = 2375 ∧ 2375 + 400 = 2775" in imss_src
for definition in ("def threeUmaDaily2026 : Centavos := 3 * umaDaily2026", "def cap25UmaDaily2026 : Centavos := 25 * umaDaily2026",
                   "def smgMonthly30 : Centavos := monthDays * smgDaily2026", "open MxLaw.IsrTarifas",
                   "min (g * minIntegrationFactorBps / 10000) (monthDays * cap25UmaDaily2026)",
                   "g - netIsrWithSubsidy g - workerImssMonthlyFromGross g"):
    assert definition in imss_src, definition
smg_monthly = month_days * smg_daily
three_uma_monthly = month_days * 3 * uma_daily
cap_sbc_monthly = month_days * 25 * uma_daily
assert (smg_monthly, three_uma_monthly, cap_sbc_monthly) == (945120, 1055790, 8798250)


def sbc_monthly(g):
    return min(g * integration_bps // 10000, cap_sbc_monthly)


def worker_imss(g):
    if g <= smg_monthly:
        return 0
    sbc = sbc_monthly(g)
    return sbc * imss_base_rate // 100000 + max(sbc - three_uma_monthly, 0) * imss_excess_rate // 100000


def real_net(g):
    return g - isr_withheld(g) - worker_imss(g)


smg_step = smg_monthly + 1
imss_max = worker_imss(10 * cap_sbc_monthly)
imss_cap_gross = 8384876
imss_be1, imss_be2 = 972308, 1211401
IMSS_PROVEN = [
    ("maxWorkerImss30 = 239927", imss_max),
    ("netIsrWithSubsidy 945120 = 13365", isr_withheld(smg_monthly)),
    ("workerImssMonthlyFromGross 945120 = 0", worker_imss(smg_monthly)),
    ("realNetPayMonthly 945120 = 931755", real_net(smg_monthly)),
    ("netIsrWithSubsidy 945121 = 13365", isr_withheld(smg_step)),
    ("workerImssMonthlyFromGross 945121 = 23553", worker_imss(smg_step)),
    ("realNetPayMonthly 945121 = 908203", real_net(smg_step)),
    ("realNetPayMonthly 945120 - realNetPayMonthly 945121 = 23552", real_net(smg_monthly) - real_net(smg_step)),
    ("realNetPayMonthly 972308 = 931755", real_net(imss_be1)),
    ("972307 - 945120 = 27187", imss_be1 - 1 - smg_monthly),
    ("netIsrWithSubsidy 1149266 = 35576", isr_withheld(subsidy_limit)),
    ("workerImssMonthlyFromGross 1149266 = 29240", worker_imss(subsidy_limit)),
    ("realNetPayMonthly 1149266 = 1084450", real_net(subsidy_limit)),
    ("netIsrWithSubsidy 1149267 = 89141", isr_withheld(step_gross)),
    ("workerImssMonthlyFromGross 1149267 = 29240", worker_imss(step_gross)),
    ("realNetPayMonthly 1149267 = 1030886", real_net(step_gross)),
    ("realNetPayMonthly 1149266 - realNetPayMonthly 1149267 = 53564", real_net(subsidy_limit) - real_net(step_gross)),
    ("realNetPayMonthly 1211401 = 1084450", real_net(imss_be2)),
    ("1211400 - 1149266 = 62134", imss_be2 - 1 - subsidy_limit),
]
for statement, value in IMSS_PROVEN:
    assert statement in imss_src, statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
for theorem in ("lss_art36_dead_zone_2026", "combined_subsidio_dead_zone_2026", "cap_25_uma_marginal_zero", "two_cliffs_in_2026_payroll"):
    assert f"theorem {theorem}" in imss_src, theorem
# the two universally quantified dead zones, re-checked centavo by centavo against the model
assert "945121 ≤ g → g ≤ 972307 → realNetPayMonthly g < realNetPayMonthly 945120" in imss_src
assert "1149267 ≤ g → g ≤ 1211400 → realNetPayMonthly g < realNetPayMonthly 1149266" in imss_src
assert all(real_net(g) < real_net(smg_monthly) for g in range(smg_step, imss_be1))
assert all(real_net(g) < real_net(subsidy_limit) for g in range(step_gross, imss_be2))
# 25-UMA ceiling: the contribution base stops growing at exactly this gross
assert "(h₁ : 8384876 ≤ g₁)" in imss_src and "∀ g : Nat, 8384876 ≤ g → workerImssMonthlyFromGross g = 239927" in imss_src
assert sbc_monthly(imss_cap_gross) == cap_sbc_monthly > sbc_monthly(imss_cap_gross - 1)
assert worker_imss(imss_cap_gross) == imss_max

imss_drop1 = real_net(smg_monthly) - real_net(smg_step)
imss_drop2 = real_net(subsidy_limit) - real_net(step_gross)
imss_dead1 = imss_be1 - 1 - smg_monthly
imss_dead2 = imss_be2 - 1 - subsidy_limit
assert imss_drop2 == cliff_drop and imss_dead2 > dead_zone


def ppm10_pct(rate):
    return f"{rate // 1000}.{rate % 1000:03d}%"


def bps_factor(bps):
    return f"{bps // 10000}.{bps % 10000:04d}"


assert [money(v) for v in (uma_daily, smg_daily, smg_monthly, imss_max, imss_cap_gross)] == [
    "$117.31", "$315.04", "$9,451.20", "$2,399.27", "$83,848.76"]
assert [ppm10_pct(r) for r in (imss_base_rate, imss_excess_rate, imss_base_rate + imss_excess_rate)] == ["2.375%", "0.400%", "2.775%"]
assert bps_factor(integration_bps) == "1.0493"
assert [money(v) for v in (smg_step, real_net(smg_monthly), real_net(smg_step), worker_imss(smg_step), imss_drop1, imss_dead1, imss_be1 - 1, imss_be1)] == [
    "$9,451.21", "$9,317.55", "$9,082.03", "$235.53", "$235.52", "$271.87", "$9,723.07", "$9,723.08"]
assert [money(v) for v in (real_net(subsidy_limit), real_net(step_gross), isr_withheld(subsidy_limit), isr_withheld(step_gross),
                           worker_imss(step_gross), imss_drop2, imss_dead2, imss_be2 - 1, imss_be2)] == [
    "$10,844.50", "$10,308.86", "$355.76", "$891.41", "$292.40", "$535.64", "$621.34", "$12,114.00", "$12,114.01"]

# Chart window: $9,200 to $12,400 gross lies inside one ISR bracket. Net pay is straight between the
# plotted points; the only bend is where the contribution base passes three UMAs and the 0.400% applies.
NOM_X0, NOM_X1, NOM_XSTEP = 920000, 1240000, 40000
NOM_Y0, NOM_Y1, NOM_YSTEP = 860000, 1140000, 40000
assert isr_bracket(NOM_X0) is isr_bracket(NOM_X1)
nom_kink = -(-three_uma_monthly * 10000 // integration_bps)
assert sbc_monthly(nom_kink) >= three_uma_monthly > sbc_monthly(nom_kink - 1)
nom_order = [("start", NOM_X0), ("top1", smg_monthly), ("bottom1", smg_step), ("be1", imss_be1), ("kink", nom_kink),
             ("top2", subsidy_limit), ("bottom2", step_gross), ("be2", imss_be2), ("end", NOM_X1)]
assert [g for _, g in nom_order] == sorted(g for _, g in nom_order)
nom_points = {name: {"g": g, "net": real_net(g)} for name, g in nom_order}
assert all(NOM_Y0 < pt["net"] < NOM_Y1 for pt in nom_points.values()), nom_points

NOM_PRESETS = [
    ("smg", "SMG", smg_monthly,
     "{g}, el salario mínimo de 30 días.",
     "A quien gana el salario mínimo no se le descuenta cuota del IMSS: el artículo 36 de la Ley del Seguro Social la carga completa al patrón. Después de {isr} de ISR quedan {net} de bolsillo."),
    ("imss", "Escalón IMSS", smg_step,
     "{g}, un centavo arriba del mínimo.",
     "El patrón deja de cubrir la cuota obrera y al trabajador se le descuentan {imss}. Quedan {net} de bolsillo: {drop1} menos por ganar un centavo más. Lean demuestra que ningún sueldo hasta {dead1_end} deja más que el salario mínimo."),
    ("subsidio", "Escalón Subsidio", step_gross,
     "{g}, el escalón del subsidio.",
     "El subsidio al empleo desaparece y el ISR sube de {isr_before} a {isr}; la cuota del IMSS sigue en {imss}. Quedan {net} de bolsillo, {drop2} menos. Con el IMSS, la zona muerta crece de {dead_isr} a {dead2} y llega hasta {dead2_end}."),
    ("tope", "Tope 25 UMAs", imss_cap_gross,
     "{g}, el tope de 25 UMA.",
     "Desde este sueldo la base de cotización deja de crecer: la cuota obrera se queda en {imss} al mes, por alto que sea el sueldo."),
]
nom_presets = {}
for key, name, g, lead, callout in NOM_PRESETS:
    fmt = {
        "g": money(g), "isr": money(isr_withheld(g)), "imss": money(worker_imss(g)), "net": money(real_net(g)),
        "isr_before": money(isr_withheld(g - 1)), "drop1": money(imss_drop1), "drop2": money(imss_drop2),
        "dead1_end": money(imss_be1 - 1), "dead2_end": money(imss_be2 - 1),
        "dead_isr": money(dead_zone), "dead2": money(imss_dead2),
    }
    nom_presets[key] = {
        "gc": g, "netc": real_net(g), "pill": f"{name} ({fmt['g']})",
        "lead": lead.format(**fmt), "callout": callout.format(**fmt),
        **{k: fmt[k] for k in ("g", "isr", "imss", "net")},
    }
NOM_DEFAULT = "imss"
assert [v["pill"] for v in nom_presets.values()] == [
    "SMG ($9,451.20)", "Escalón IMSS ($9,451.21)", "Escalón Subsidio ($11,492.67)", "Tope 25 UMAs ($83,848.76)"]

ISR_VIEWS = {
    "isr": {
        "title": "Sueldo neto mensual después de ISR y subsidio al empleo, según el sueldo bruto",
        "note": "Pesos mensuales con la tarifa y el subsidio vigentes de febrero a diciembre de 2026. Esta vista solo descuenta ISR; la vista «Nómina real» resta además la cuota obrera del IMSS.",
        "aria": f"Sueldo neto mensual para sueldos brutos de {ISR_X0 // 100:,} a {ISR_X1 // 100:,} pesos. El neto sube hasta {money(net_pay(subsidy_limit))} con un bruto de {money(subsidy_limit)}, cae a {money(net_pay(step_gross))} con un centavo más y no se recupera hasta un bruto de {money(first_break_even)}.",
    },
    "nomina": {
        "title": "Sueldo de bolsillo mensual después de ISR, subsidio al empleo y cuota obrera del IMSS",
        "note": f"La cuota obrera es de {ppm10_pct(imss_base_rate)} del salario base de cotización, más {ppm10_pct(imss_excess_rate)} sobre lo que exceda de tres UMA ({ppm10_pct(imss_base_rate + imss_excess_rate)} en total). El salario base se calcula con el factor de integración mínimo del primer año de trabajo ({bps_factor(integration_bps)}), que suma aguinaldo y prima vacacional de ley. UMA 2026: {money(uma_daily)} diarios. Salario mínimo general: {money(smg_daily)} diarios, {money(smg_monthly)} por 30 días. Con el tope de 25 UMA, la cuota máxima es de {money(imss_max)} al mes desde un sueldo bruto de {money(imss_cap_gross)}.",
        "aria": f"Sueldo de bolsillo mensual para sueldos brutos de {NOM_X0 // 100:,} a {NOM_X1 // 100:,} pesos, con dos escalones. Al pasar de {money(smg_monthly)} a {money(smg_step)} el neto cae {money(imss_drop1)} y no se recupera hasta {money(imss_be1)}. Al pasar de {money(subsidy_limit)} a {money(step_gross)} cae {money(imss_drop2)} y no se recupera hasta {money(imss_be2)}.",
    },
}
nom_cliffs = [
    {"top": "top1", "bottom": "bottom1", "be": "be1", "drop": f"−{money(imss_drop1)}", "dead": money(imss_dead1),
     "range": f"{money(smg_step)} a {money(imss_be1 - 1)}"},
    {"top": "top2", "bottom": "bottom2", "be": "be2", "drop": f"−{money(imss_drop2)}", "dead": money(imss_dead2),
     "range": f"{money(step_gross)} a {money(imss_be2 - 1)}"},
]

# ---------------------------------------------------------------------------------------------
# Hallazgo 4: RESICO personas físicas, parsed from MxLaw/Resico.lean
# (resico_monthly_four_cliffs, resico_annual_four_cliffs, resico_monthly_top_dead_zone,
# resico_annual_top_dead_zone, resico_lumpiness_penalty, resico_vs_art152_low_expense_advantage,
# resico_vs_art152_high_expense_crossover). The rate applies to the whole revenue, not to the excess.
# ---------------------------------------------------------------------------------------------

resico_src = (root / "MxLaw/Resico.lean").read_text("utf8")
resico_ceiling = {
    int(y): int(v)
    for y, v in re.findall(r"^  \| \.y(\d{4}) => (\d+)$", re.search(r"def resicoCeiling : ResicoYear → Centavos\n((?:  \|.*\n)+)", resico_src).group(1), re.M)
}
assert resico_ceiling == {2026: 350000000, 2027: 500000000}, resico_ceiling
assert "DOF `2026-11-13`" in resico_src and "effective `2027-01-01`" in resico_src
RESICO_DOF_DATE = "13 de noviembre de 2026"


def resico_table(period):
    block = re.search(
        rf"def resico{period}RateBps \(yr : ResicoYear\) \(g : Centavos\) : BasisPoints :=\n  if g = 0 then 0\n"
        r"((?:  else if g ≤ \d+ then \d+\n)+)  else if g ≤ resicoCeiling yr then (\d+)\n  else 0\n", resico_src)
    bands = [(int(up), int(bps)) for up, bps in re.findall(r"g ≤ (\d+) then (\d+)", block.group(1))]
    assert f"def resico{period}Tax (yr : ResicoYear) (g : Centavos) : Centavos :=\n  (g * resico{period}RateBps yr g) / 10000" in resico_src
    assert f"def resico{period}Net (yr : ResicoYear) (g : Centavos) : Centavos :=\n  g - resico{period}Tax yr g" in resico_src
    return bands, int(block.group(2))


resico_bands = {}
resico_bands["annual"], resico_top_bps = resico_table("Annual")
resico_bands["monthly"], monthly_top_bps = resico_table("Monthly")
assert resico_bands["annual"] == [(30000000, 100), (60000000, 110), (100000000, 150), (250000000, 200)]
assert resico_bands["monthly"] == [(2500000, 100), (5000000, 110), (8333333, 150), (20833333, 200)]
assert resico_top_bps == monthly_top_bps == 250


def resico_bps(period, g):
    # every amount handled here is positive and under both ceilings
    assert 0 < g <= resico_ceiling[2026], g
    return next((bps for up, bps in resico_bands[period] if g <= up), resico_top_bps)


def resico_tax(period, g):
    return g * resico_bps(period, g) // 10000


def resico_net(period, g):
    return g - resico_tax(period, g)


def bps_pct(bps):
    return f"{bps / 100:g}%"


def has_statement(src, statement):
    # the statement as written in a theorem, with its number complete (not a prefix of a longer one)
    return re.search(re.escape(statement) + r"(?!\d)", src) is not None


RESICO_LEAN = {"annual": "Annual", "monthly": "Monthly"}
resico_cliffs = {}
for period, lean_name in RESICO_LEAN.items():
    resico_cliffs[period] = []
    for (g, bps), bps_next in zip(resico_bands[period], [b for _, b in resico_bands[period][1:]] + [resico_top_bps]):
        drop = resico_net(period, g) - resico_net(period, g + 1)
        for statement, value in (
            (f"resico{lean_name}Tax yr {g} = ", resico_tax(period, g)),
            (f"resico{lean_name}Tax yr {g + 1} = ", resico_tax(period, g + 1)),
            (f"resico{lean_name}Net yr {g} = ", resico_net(period, g)),
            (f"resico{lean_name}Net yr {g + 1} = ", resico_net(period, g + 1)),
            (f"resico{lean_name}Net yr {g} - resico{lean_name}Net yr {g + 1} = ", drop),
        ):
            assert has_statement(resico_src, f"{statement}{value}"), (statement, value)
        resico_cliffs[period].append({"g": g, "drop": drop, "from": bps_pct(bps), "to": bps_pct(bps_next)})
assert [money(c["g"]) + " −" + money(c["drop"]) for c in resico_cliffs["monthly"]] == [
    "$25,000.00 −$24.99", "$50,000.00 −$199.99", "$83,333.33 −$416.66", "$208,333.33 −$1,041.66"]
assert [money(c["g"]) + " −" + money(c["drop"]) for c in resico_cliffs["annual"]] == [
    "$300,000.00 −$299.99", "$600,000.00 −$2,399.99", "$1,000,000.00 −$4,999.99", "$2,500,000.00 −$12,499.99"]
assert [(c["from"], c["to"]) for c in resico_cliffs["annual"]] == [("1%", "1.1%"), ("1.1%", "1.5%"), ("1.5%", "2%"), ("2%", "2.5%")]

resico_top = {}
for period, lean_name, dead_expected in (("annual", "annual", 1282050), ("monthly", "monthly", 106837)):
    threshold = lean_nat(resico_src, f"{lean_name}TopThreshold")
    break_even = lean_nat(resico_src, f"{lean_name}TopBreakEven")
    assert threshold == resico_bands[period][-1][0]
    dead = break_even - 1 - threshold
    assert f"({lean_name}TopBreakEven - 1 - {lean_name}TopThreshold = {dead})" in resico_src and dead == dead_expected
    assert f"theorem resico_{lean_name}_top_dead_zone" in resico_src
    assert f"{threshold + 1} ≤ g ∧ g ≤ {break_even - 1} →" in resico_src
    target = resico_net(period, threshold)
    assert has_statement(resico_src, f"resico{RESICO_LEAN[period]}Net yr {lean_name}TopBreakEven = {target}")
    # the universally quantified dead zone, re-checked centavo by centavo against the model
    assert all(resico_net(period, g) < target for g in range(threshold + 1, break_even))
    assert resico_net(period, break_even) == target
    resico_top[period] = {"threshold": threshold, "be": break_even, "dead": dead, "drop": resico_cliffs[period][-1]["drop"]}
assert [money(resico_top[p][k]) for p in ("annual", "monthly") for k in ("dead", "be")] == [
    "$12,820.50", "$2,512,820.51", "$1,068.37", "$209,401.71"]

# resico_lumpiness_penalty: same annual revenue and annual ISR, different provisional payments
steady_months, steady_each = map(int, re.search(r"def steadyMonthlySchedule : List Centavos :=\n  List\.replicate (\d+) (\d+)\n", resico_src).groups())
lumpy_one, lumpy_zero_months = map(int, re.search(r"def lumpyMonthlySchedule : List Centavos :=\n  (\d+) :: List\.replicate (\d+) 0\n", resico_src).groups())
assert (steady_months, steady_each, lumpy_one, lumpy_zero_months) == (12, 2000000, 24000000, 11)
lumpy_revenue = steady_months * steady_each
assert lumpy_revenue == lumpy_one and 1 + lumpy_zero_months == steady_months
steady_provisional = steady_months * resico_tax("monthly", steady_each)
lumpy_provisional = resico_tax("monthly", lumpy_one)
lumpy_annual_tax = resico_tax("annual", lumpy_revenue)
for statement, value in (
    ("annualProvisionalMonthlyTax yr steadyMonthlySchedule = 240000", steady_provisional),
    ("annualProvisionalMonthlyTax yr lumpyMonthlySchedule = 600000", lumpy_provisional),
    ("resicoAnnualTax yr (listSum lumpyMonthlySchedule) = 240000", lumpy_annual_tax),
    ("annualProvisionalMonthlyTax yr steadyMonthlySchedule = 360000", lumpy_provisional - steady_provisional),
):
    assert statement in resico_src, statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
assert "2 * annualProvisionalMonthlyTax yr lumpyMonthlySchedule =\n      5 * annualProvisionalMonthlyTax yr steadyMonthlySchedule" in resico_src
assert 2 * lumpy_provisional == 5 * steady_provisional
LUMPY_RATIO = "2.5×"

# LISR art. 152 annual tariff (RMF 2026 Anexo 8), for the comparison with the general regime
art152_brackets = [
    {"lower": int(lo), "upper": None if up == "none" else int(up.split()[1]), "fee": int(fee), "bps": int(bps)}
    for lo, up, fee, bps in re.findall(
        r"\{ lower := (\d+),\s+upper := (none|some \d+),\s+fixedFee := (\d+),\s+rateBps := (\d+) \}", resico_src
    )
]
assert len(art152_brackets) == 11 and art152_brackets[0]["lower"] == 1 and art152_brackets[-1]["upper"] is None
assert all(a["upper"] + 1 == b["lower"] for a, b in zip(art152_brackets, art152_brackets[1:]))


def art152_tax(profit):
    b = next(b for b in art152_brackets if b["lower"] <= profit and (b["upper"] is None or profit <= b["upper"]))
    return (10000 * b["fee"] + (profit - b["lower"]) * b["bps"]) // 10000


def resico_cap_tax(year):
    # at the ceiling the top rate applies to the whole revenue (resicoAnnualTax .y2026 350000000 = 8750000)
    return resico_ceiling[year] * resico_top_bps // 10000


resico_vs = {}
for year, revenue in resico_ceiling.items():
    low_expenses, high_expenses = revenue * 20 // 100, revenue * 90 // 100
    saves = art152_tax(revenue - low_expenses) - resico_cap_tax(year)
    costs = resico_cap_tax(year) - art152_tax(revenue - high_expenses)
    for statement in (
        f"resicoAnnualTax .y{year} {revenue} = {resico_cap_tax(year)}",
        f"art152AnnualTax ({revenue} - {low_expenses}) = {art152_tax(revenue - low_expenses)}",
        f"art152AnnualTax ({revenue} - {low_expenses}) - resicoAnnualTax .y{year} {revenue} = {saves}",
        f"art152AnnualTax ({revenue} - {high_expenses}) = {art152_tax(revenue - high_expenses)}",
        f"resicoAnnualTax .y{year} {revenue} - art152AnnualTax ({revenue} - {high_expenses}) = {costs}",
    ):
        assert has_statement(resico_src, statement), statement
    resico_vs[year] = {"saves": saves, "costs": costs}
assert [money(resico_vs[y][k]) for k in ("saves", "costs") for y in (2026, 2027)] == [
    "$729,743.11", "$1,100,243.11", "$35,400.10", "$39,226.14"]
assert "resico_vs_art152_low_expense_advantage" in resico_src and "resico_vs_art152_high_expense_crossover" in resico_src
assert resico_vs[2027]["saves"] // 10**6 == 110
RESICO_SAVES_MILLIONS = f"{resico_vs[2027]['saves'] // 10**6 // 100}.{resico_vs[2027]['saves'] // 10**6 % 100:02d}"

# Zoomed chart windows around the highest step of each table (inside the 2% and 2.5% bands only).
RESICO_WINDOWS = {
    "annual": (248500000, 252000000, 500000, 243000000, 246000000, 500000),
    "monthly": (20650000, 21050000, 50000, 20200000, 20550000, 50000),
}
RESICO_COPY = {
    "annual": {
        "tab": "Escalón anual en $2.5M",
        "title": "Ingreso neto anual después del ISR de RESICO, según los ingresos facturados en el año",
        "sub": "por facturar $0.01 más",
        "unit": "de ingresos",
        "what": "ISR anual",
        "span": "en el año",
        "noun": "ingreso anual",
    },
    "monthly": {
        "tab": "Escalón mensual en $208k",
        "title": "Ingreso neto mensual después del pago provisional de RESICO, según los ingresos del mes",
        "sub": "por facturar $0.01 más",
        "unit": "de ingresos",
        "what": "pago provisional",
        "span": "en el mes",
        "noun": "ingreso mensual",
    },
}
resico_views = {}
for period, (x0, x1, xstep, y0, y1, ystep) in RESICO_WINDOWS.items():
    t, copy = resico_top[period], RESICO_COPY[period]
    top, step, be = t["threshold"], t["threshold"] + 1, t["be"]
    assert resico_bands[period][-2][0] < x0 < top < be < x1 <= resico_ceiling[2026]
    points = {name: {"g": g, "net": resico_net(period, g)} for name, g in (("start", x0), ("top", top), ("bottom", step), ("be", be), ("end", x1))}
    assert all(y0 < pt["net"] < y1 for pt in points.values()), points
    last = resico_cliffs[period][-1]
    resico_views[period] = {
        "x0": x0, "x1": x1, "xstep": xstep, "y0": y0, "y1": y1, "ystep": ystep, **points,
        "labels": {
            "cap": f"Límite de {last['from']}: {money(top)}", "top": f"{money(points['top']['net'])} netos",
            "top_short": money(points["top"]["net"]),
            "bottom": f"{money(points['bottom']['net'])} netos", "drop": f"−{money(t['drop'])}", "sub": copy["sub"],
            "dead": f"Zona muerta: {money(t['dead'])} {copy['unit']}", "dead_short": money(t["dead"]), "be": money(be),
        },
        "title": copy["title"],
        "callout": (
            f"<strong>La tasa se aplica al total, no al excedente.</strong> Al facturar {money(step)} {copy['span']}, la tasa pasa de "
            f"{last['from']} a {last['to']} sobre todos los ingresos: el {copy['what']} sube de {money(resico_tax(period, top))} a "
            f"{money(resico_tax(period, step))} y quedan {money(t['drop'])} menos. Lean demuestra que todo {copy['noun']} entre "
            f"{money(step)} y {money(be - 1)} deja menos que facturar exactamente {money(top)}."
        ),
        "aria": (
            f"Ingreso neto para ingresos de {x0 // 100:,} a {x1 // 100:,} pesos. El neto sube hasta {money(points['top']['net'])} con "
            f"ingresos de {money(top)}, cae a {money(points['bottom']['net'])} con un centavo más y no se recupera hasta {money(be)}."
        ),
    }
RESICO_DEFAULT = "annual"

# ---------------------------------------------------------------------------------------------
# Hallazgo 7: CPEUM art. 54 fr. V, parsed from MxLaw/Art54Pluris.lean
# (coalition_per_party_supermajority, coalition_per_coalition_cap,
# coalition_vs_party_supermajority_divergence, coalition_bonus_scales_with_party_count)
# ---------------------------------------------------------------------------------------------

a54_src = (root / "MxLaw/Art54Pluris.lean").read_text("utf8")
chamber = lean_nat(a54_src, "chamberSize")
two_thirds = lean_nat(a54_src, "supermajorityThreshold")
party_max = lean_nat(a54_src, "maxSeatsPerParty")
margin_pct = lean_nat(a54_src, "overrepMarginPct")
assert (chamber, two_thirds, party_max, margin_pct) == (500, 334, 300, 8)
assert 3 * two_thirds >= 2 * chamber > 3 * (two_thirds - 1)
margin_seats = chamber * margin_pct // 100
assert margin_seats == 40 and "(500 * partyVne + 40 * vne) / vne" in a54_src

witness = {
    name: {"votes": int(v), "seats": int(mr) + int(rp)}
    for name, v, mr, rp in re.findall(r"^def witness(\w+) : PartyAllocation := ⟨(\d+), (\d+), (\d+)⟩$", a54_src, re.M)
}
assert sorted(witness) == ["A", "B", "C", "Opposition"], sorted(witness)
vne = sum(w["votes"] for w in witness.values())
assert vne == 1000 and sum(w["seats"] for w in witness.values()) == chamber


def overrep_cap(votes):
    return (chamber * votes + margin_seats * vne) // vne


coalition = [dict(witness[k], name=k) for k in "ABC"]
for party in coalition:
    assert (party["votes"] * 100) % vne == 0
    party["pct"] = party["votes"] * 100 // vne
    party["cap"] = overrep_cap(party["votes"])
    assert party["seats"] <= party["cap"] and party["seats"] <= party_max, party
coalition_votes = sum(p["votes"] for p in coalition)
coalition_seats = sum(p["seats"] for p in coalition)
coalition_cap = overrep_cap(coalition_votes)
assert (coalition_votes * 100) % vne == 0
coalition_pct = coalition_votes * 100 // vne
seat_gap = coalition_seats - coalition_cap
assert (coalition_votes, coalition_pct, coalition_seats, coalition_cap, seat_gap) == (540, 54, 334, 310, 24)
assert coalition_seats >= two_thirds > coalition_cap
assert [(p["pct"], p["seats"], p["cap"]) for p in coalition] == [(41, 220, 245), (8, 60, 80), (5, 54, 65)]
for statement in ("/ 1000 = 310", "- 310 ≥ 24", "40 * 3 = 120", "≥ supermajorityThreshold",
                  "takes no position on which interpretation is legally"):
    assert statement in a54_src, statement
assert margin_seats * len(coalition) == 120

# ---------------------------------------------------------------------------------------------
# Hallazgo 5: aguinaldo, prima vacacional and PTU 2026, parsed from MxLaw/AguinaldoPtu2026.lean
# (uma_drift_aguinaldo_2026, aguinaldo_taxable_for_all_above_smg, prima_vacacional_uma_threshold,
# ptu_new_hire_vs_senior_divergence, ptu_cap_monotone_in_history). The model mirrors the Lean
# definitions in integer centavos and must reproduce every value the kernel proved.
# ---------------------------------------------------------------------------------------------

agui_src = (root / "MxLaw/AguinaldoPtu2026.lean").read_text("utf8")
uma, smg, smg_zlfn = (lean_nat(agui_src, name) for name in ("uma2026", "smgGeneral2026", "smgZlfn2026"))
assert (uma, smg, smg_zlfn) == (11731, 31504, 44087), (uma, smg, smg_zlfn)
for definition in (
    "def aguinaldoExemptUma : Centavos := 30 * uma2026",
    "def aguinaldoExemptLiteralGeneral : Centavos := 30 * smgGeneral2026",
    "def aguinaldoExemptLiteralZlfn : Centavos := 30 * smgZlfn2026",
    "def ptuPrimaExemptUma : Centavos := 15 * uma2026",
    "def minAguinaldo (dailyWage : Centavos) : Centavos := 15 * dailyWage",
    "def taxablePart (amount exempt : Centavos) : Centavos := amount - exempt",
    "def minPrimaVacacional (dailyWage : Centavos) (years : Nat) : Centavos :=\n  (dailyWage * vacationDays years) / 4",
    "def threeMonthsSalary (monthlySalary : Centavos) : Centavos := 3 * monthlySalary",
    "def avg3Years (p1 p2 p3 : Centavos) : Centavos := (p1 + p2 + p3) / 3",
    "  max (threeMonthsSalary monthlySalary) (avg3Years p1 p2 p3)",
    "  min uncapped (ptuCap monthlySalary p1 p2 p3)",
    "vacationDays 1 = 12", "vacationDays 5 = 20",
    "LISR Art. 96 ¶1 prohibits monthly ISR *withholding*", "INEGI UMA 2026", "CONASAMI SMG 2026",
    "theorem aguinaldo_taxable_for_all_above_smg", "theorem prima_vacacional_uma_threshold",
    "theorem ptu_new_hire_vs_senior_divergence", "theorem ptu_cap_monotone_in_history",
):
    assert definition in agui_src, definition
AGUI_DAYS, AGUI_EXEMPT_UNITS, PRIMA_EXEMPT_UNITS = 15, 30, 15
agui_exempt = AGUI_EXEMPT_UNITS * uma
prima_exempt = PRIMA_EXEMPT_UNITS * uma
VACATION_DAYS = {1: 12, 5: 20}


def taxable_part(amount, exempt):
    # Nat subtraction saturates at zero
    return max(amount - exempt, 0)


def min_prima_vacacional(wage, year):
    return wage * VACATION_DAYS[year] // 4


agui = {}
for zone, lean_wage, lean_literal, wage in (
    ("general", "smgGeneral2026", "aguinaldoExemptLiteralGeneral", smg),
    ("zlfn", "smgZlfn2026", "aguinaldoExemptLiteralZlfn", smg_zlfn),
):
    amount, literal = AGUI_DAYS * wage, AGUI_EXEMPT_UNITS * wage
    days_covered = agui_exempt // wage
    for statement in (
        f"minAguinaldo {lean_wage} = {amount}",
        f"{lean_literal} = {literal}",
        f"taxablePart (minAguinaldo {lean_wage}) aguinaldoExemptUma = {taxable_part(amount, agui_exempt)}",
        f"taxablePart (minAguinaldo {lean_wage}) {lean_literal} = {taxable_part(amount, literal)}",
        f"({days_covered} * {lean_wage} < aguinaldoExemptUma ∧ aguinaldoExemptUma < {days_covered + 1} * {lean_wage})",
    ):
        assert has_statement(agui_src, statement), statement
    agui[zone] = {"wage": wage, "amount": amount, "literal": literal, "taxable": taxable_part(amount, agui_exempt), "days": days_covered}
assert has_statement(agui_src, f"aguinaldoExemptUma = {agui_exempt}") and has_statement(agui_src, f"ptuPrimaExemptUma = {prima_exempt}")
assert [money(v) for v in (uma, smg, smg_zlfn, agui_exempt, prima_exempt)] == ["$117.31", "$315.04", "$440.87", "$3,519.30", "$1,759.65"]
assert [money(agui[z][k]) for z in ("general", "zlfn") for k in ("amount", "taxable", "literal")] == [
    "$4,725.60", "$1,206.30", "$9,451.20", "$6,613.05", "$3,093.75", "$13,226.10"]
assert (agui["general"]["days"], agui["zlfn"]["days"]) == (11, 7)
# 30 UMA measured in days of the general minimum wage, to one decimal
agui_days_tenths = (10 * agui_exempt + smg // 2) // smg
assert agui_days_tenths == 112
AGUI_DAYS_GENERAL = f"{agui_days_tenths // 10}.{agui_days_tenths % 10}"

# universally quantified thresholds: the first daily wage with a taxable base, re-checked against the model
agui_floor = 23463
assert f"{agui_floor} ≤ w → 0 < taxablePart (minAguinaldo w) aguinaldoExemptUma" in agui_src
assert taxable_part(AGUI_DAYS * (agui_floor - 1), agui_exempt) == 0 < taxable_part(AGUI_DAYS * agui_floor, agui_exempt)
assert f"smgGeneral2026 ≤ w → {agui['general']['taxable']} ≤ taxablePart (minAguinaldo w) aguinaldoExemptUma" in agui_src
assert agui_floor < smg
prima_floor = {1: 58656, 5: 35194}
for year, floor in prima_floor.items():
    assert f"{floor} ≤ w → 0 < taxablePart (minPrimaVacacional w {year}) ptuPrimaExemptUma" in agui_src, year
    assert taxable_part(min_prima_vacacional(floor - 1, year), prima_exempt) == 0 < taxable_part(min_prima_vacacional(floor, year), prima_exempt)
assert [money(agui_floor), money(prima_floor[1]), money(prima_floor[5])] == ["$234.63", "$586.56", "$351.94"]
prima_ratio_cents = (100 * prima_floor[5] + smg // 2) // smg
assert prima_ratio_cents == 112
PRIMA_RATIO = f"{prima_ratio_cents // 100}.{prima_ratio_cents % 100:02d}"

ptu_sal, ptu_uncapped, *ptu_history = map(int, re.search(
    r"let sal : Centavos := (\d+)\n\s+let uncapped : Centavos := (\d+)\n\s+let newHirePtu := cappedPtu uncapped sal 0 0 0\n"
    r"\s+let seniorPtu := cappedPtu uncapped sal (\d+) (\d+) (\d+)\n", agui_src).groups())


def capped_ptu(uncapped, salary, history):
    return min(uncapped, max(3 * salary, sum(history) // 3))


ptu_new, ptu_senior = capped_ptu(ptu_uncapped, ptu_sal, [0, 0, 0]), capped_ptu(ptu_uncapped, ptu_sal, ptu_history)
ptu_average = sum(ptu_history) // 3
for statement in (f"newHirePtu = {ptu_new}", f"seniorPtu = {ptu_senior}", f"seniorPtu - newHirePtu = {ptu_senior - ptu_new}"):
    assert has_statement(agui_src, statement), statement
assert ptu_new == 3 * ptu_sal and ptu_senior == ptu_average < ptu_uncapped
assert [pesos(v) for v in (ptu_sal, ptu_uncapped, ptu_new, ptu_senior, ptu_senior - ptu_new)] == [
    "$20,000", "$90,000", "$60,000", "$85,000", "$25,000"]
ptu_gap = ptu_senior - ptu_new

ag_g, ag_z = agui["general"], agui["zlfn"]
AGUI_SCALE, PTU_SCALE = 1400000, 10000000
assert ag_z["literal"] < AGUI_SCALE and ptu_uncapped < PTU_SCALE


def agui_row(name, z):
    return {
        "title": [[name, None, True], [money(z["amount"]), None, True], ["de aguinaldo mínimo, 15 días de salario mínimo", None, False]],
        "track": z["literal"],
        "segs": [[0, agui_exempt, "sage"], [agui_exempt, z["amount"], "rose"]],
        "below": [[f"{money(agui_exempt)} exentos", "sage", True], [f"{money(z['taxable'])} gravados", "rose", True]],
        "mark": {"v": z["literal"], "text": f"30 salarios mínimos: {money(z['literal'])}", "small": f"Texto literal, 30 salarios mínimos: {money(z['literal'])}"},
    }


agui_views = {
    "uma": {
        "tab": "Aguinaldo en UMA",
        "title": "Aguinaldo mínimo de quien gana el salario mínimo, frente a la exención de 30 UMA",
        "note": (
            f"Pesos de 2026: UMA de {money(uma)} diarios (INEGI) y salario mínimo de {money(smg)}, o {money(smg_zlfn)} en la Zona Libre de la "
            "Frontera Norte (CONASAMI). El artículo 96, primer párrafo, de la Ley del ISR impide retener el impuesto a quien en el mes solo "
            "percibe un salario mínimo general; la prueba mide la base gravable del artículo 93, fracción XIV, no la retención."
        ),
        "callout": (
            f"<strong>Las 30 UMA cubren {AGUI_DAYS_GENERAL} días de salario mínimo, no 30.</strong> Lean demuestra que todo salario desde "
            f"{money(agui_floor)} diarios, menos que el salario mínimo, deja una parte del aguinaldo de ley fuera de la exención. "
            f"En la frontera norte, las 30 UMA no alcanzan ni {ag_z['days'] + 1} días de salario."
        ),
        "aria": (
            f"Dos barras. En la zona general, el aguinaldo mínimo de {money(ag_g['amount'])} tiene {money(agui_exempt)} exentos y "
            f"{money(ag_g['taxable'])} gravados. En la frontera norte, el aguinaldo de {money(ag_z['amount'])} tiene {money(agui_exempt)} "
            f"exentos y {money(ag_z['taxable'])} gravados. Con 30 salarios mínimos, la exención sería de {money(ag_g['literal'])} y "
            f"{money(ag_z['literal'])}."
        ),
        "seed": 501,
        "chart": {"max": AGUI_SCALE, "step": 200000, "rows": [agui_row("Zona general", ag_g), agui_row("Frontera norte", ag_z)]},
    },
    "ptu": {
        "tab": "Tope de PTU",
        "title": f"Reparto de utilidades de dos trabajadores con el mismo sueldo de {pesos(ptu_sal)} al mes",
        "note": (
            "Pesos. El artículo 127, fracción VIII, de la Ley Federal del Trabajo limita el reparto al monto más favorable para el "
            "trabajador entre tres meses de salario y el promedio de la participación recibida en los últimos tres años."
        ),
        "callout": (
            f"<strong>Mismo sueldo, mismas utilidades, {pesos(ptu_gap)} de diferencia.</strong> Con {pesos(ptu_sal)} al mes y una "
            f"participación de {pesos(ptu_uncapped)} antes del tope, un trabajador recién ingresado recibe {pesos(ptu_new)}: sus tres meses "
            f"de salario. Un compañero que promedió {pesos(ptu_average)} de utilidades en los últimos tres años recibe {pesos(ptu_senior)}. "
            "Lean demuestra además que un mejor historial nunca reduce el reparto."
        ),
        "aria": (
            f"Dos barras. El trabajador recién ingresado recibe {pesos(ptu_new)} y el trabajador con historial, {pesos(ptu_senior)}. "
            f"A los dos les correspondían {pesos(ptu_uncapped)} antes del tope."
        ),
        "seed": 541,
        "chart": {
            "max": PTU_SCALE, "step": 2000000,
            "mark": {"v": ptu_uncapped, "text": f"Participación sin tope: {pesos(ptu_uncapped)}", "small": f"Sin tope: {pesos(ptu_uncapped)}"},
            "rows": [
                {
                    "title": [["Recién ingresado", None, True], [pesos(ptu_new), "blue", True], ["sin utilidades en años anteriores", None, False]],
                    "track": ptu_uncapped, "segs": [[0, ptu_new, "blue"]],
                    "below": [["Tope: tres meses de salario", None, False]],
                    "bracket": {"a": ptu_new, "b": ptu_senior, "text": f"+{pesos(ptu_gap)} con historial", "small": f"+{pesos(ptu_gap)}"},
                },
                {
                    "title": [["Con historial", None, True], [pesos(ptu_senior), "sage", True], [f"promedió {pesos(ptu_average)} en tres años", None, False]],
                    "track": ptu_uncapped, "segs": [[0, ptu_senior, "sage"]],
                    "below": [["Tope: promedio de los últimos tres años", None, False]],
                },
            ],
        },
    },
}
AGUI_DEFAULT = "uma"

# ---------------------------------------------------------------------------------------------
# Hallazgo 6: prima de antigüedad, severance exemption and back pay, parsed from MxLaw/LiquidacionLft.lean
# (voluntary_resignation_15yr_cliff_general/_zlfn, prima_antiguedad_general_exempt_vs_zlfn_taxable,
# art48_backpay_cap_vs_uncapped, severance_uma_erosion_2026)
# ---------------------------------------------------------------------------------------------

liq_src = (root / "MxLaw/LiquidacionLft.lean").read_text("utf8")
assert tuple(lean_nat(liq_src, name) for name in ("uma2026", "smgGeneral2026", "smgZlfn2026")) == (uma, smg, smg_zlfn)
for definition in (
    "def zoneSmg : WageZone → Centavos\n  | .general => smgGeneral2026\n  | .zlfn => smgZlfn2026\n",
    "def primaCapDaily (z : WageZone) : Centavos :=\n  2 * zoneSmg z\n",
    "def cappedPrimaDaily (z : WageZone) (dailyWage : Centavos) : Centavos :=\n  min dailyWage (primaCapDaily z)\n",
    "  | .voluntaryResignation =>\n    if years < 15 then 0 else 12 * years * cappedPrimaDaily z dailyWage\n",
    "  | .unjustifiedDismissal => 12 * years * cappedPrimaDaily z dailyWage\n",
    "def backPayArt48 (monthlySalary : Centavos) (months : Nat) : Centavos :=\n  min months 12 * monthlySalary + ((months - 12) * 15 * monthlySalary * 2) / 100\n",
    "def severanceExemptUma (years : Nat) : Centavos :=\n  90 * uma2026 * years\n",
    "def severanceExemptLiteral (z : WageZone) (years : Nat) : Centavos :=\n  90 * zoneSmg z * years\n",
    "theorem prima_antiguedad_cap_universal", "theorem prima_antiguedad_general_exempt_vs_zlfn_taxable",
    "theorem art48_backpay_cap_vs_uncapped", "theorem severance_uma_erosion_2026",
    "(∀ w y : Nat, primaAntiguedad .general .unjustifiedDismissal w y ≤ severanceExemptUma y)",
    "(∀ sal m : Nat, m ≤ 12 → backPayArt48 sal m = m * sal)",
):
    assert definition in liq_src, definition
LIQ_CLIFF, LIQ_YEARS, PRIMA_DAYS, SEVERANCE_UNITS = 15, 20, 12, 90
severance_exempt = SEVERANCE_UNITS * uma


def prima_resignation(cap, years):
    # at or above the daily cap of two minimum wages (LFT art. 486)
    return 0 if years < LIQ_CLIFF else PRIMA_DAYS * years * cap


liq = {}
for zone, wage in (("general", smg), ("zlfn", smg_zlfn)):
    cap = 2 * wage
    jump, per_year, literal = prima_resignation(cap, LIQ_CLIFF), PRIMA_DAYS * cap, SEVERANCE_UNITS * wage
    for statement in (
        f"primaAntiguedad .{zone} .voluntaryResignation w {LIQ_CLIFF - 1} = {prima_resignation(cap, LIQ_CLIFF - 1)}",
        f"({cap} ≤ w → primaAntiguedad .{zone} .voluntaryResignation w {LIQ_CLIFF} = {jump})",
        f"{PRIMA_DAYS} * y * {cap} = {per_year} * y",
        f"severanceExemptLiteral .{zone} 1 = {literal}",
        f"severanceExemptLiteral .{zone} 1 - severanceExemptUma 1 = {literal - severance_exempt}",
    ):
        assert has_statement(liq_src, statement), statement
    liq[zone] = {"cap": cap, "jump": jump, "per_year": per_year, "literal": literal, "erosion": literal - severance_exempt,
                 "vals": [prima_resignation(cap, y) for y in range(LIQ_YEARS + 1)]}
lq_g, lq_z = liq["general"], liq["zlfn"]
assert has_statement(liq_src, f"severanceExemptUma 1 = {severance_exempt}")
zlfn_excess = lq_z["per_year"] - severance_exempt
assert lq_g["per_year"] <= severance_exempt < lq_z["per_year"]
assert f"primaAntiguedad .zlfn .unjustifiedDismissal w y - severanceExemptUma y = {zlfn_excess} * y" in liq_src
assert f"{lq_z['cap']} ≤ w → 1 ≤ y →" in liq_src
assert [money(liq[z][k]) for z in ("general", "zlfn") for k in ("cap", "jump", "per_year", "literal", "erosion")] == [
    "$630.08", "$113,414.40", "$7,560.96", "$28,353.60", "$17,795.70",
    "$881.74", "$158,713.20", "$10,580.88", "$39,678.30", "$29,120.40"]
assert (money(severance_exempt), money(zlfn_excess)) == ("$10,557.90", "$22.98")
assert all(v == 0 for z in liq.values() for v in z["vals"][:LIQ_CLIFF]) and lq_z["vals"][LIQ_YEARS] == 21161760


def back_pay(salary, months):
    return min(months, 12) * salary + max(months - 12, 0) * 15 * salary * 2 // 100


bp_salary, bp_months = 1500000, 24
bp_capped, bp_full = back_pay(bp_salary, bp_months), bp_months * bp_salary
bp_base = 12 * bp_salary
for statement in (
    f"backPayArt48 {bp_salary} {bp_months} = {bp_capped}",
    f"{bp_months} * {bp_salary} = {bp_full}",
    f"{bp_months} * {bp_salary} - backPayArt48 {bp_salary} {bp_months} = {bp_full - bp_capped}",
):
    assert has_statement(liq_src, statement), statement
assert all(back_pay(bp_salary, m) == m * bp_salary for m in range(13))
assert [pesos(v) for v in (bp_salary, bp_capped, bp_full, bp_full - bp_capped, bp_base)] == [
    "$15,000", "$234,000", "$360,000", "$126,000", "$180,000"]
bp_cut = bp_full - bp_capped
assert bp_cut * 100 == 35 * bp_full
BP_CUT_PCT = 35
# after month 12 each month adds 2% of 15 monthly salaries
BP_EXTRA_PCT = 15 * 2

LIQ_Y1, LIQ_YSTEP, SEVERANCE_SCALE = 24000000, 4000000, 1400000
assert lq_z["vals"][LIQ_YEARS] < LIQ_Y1 and lq_z["per_year"] < SEVERANCE_SCALE
liq_views = {
    "step": {
        "tab": "Escalón de 15 años",
        "title": "Prima de antigüedad al renunciar, según los años de servicio cumplidos",
        "note": (
            f"Pesos de 2026, para un salario diario igual o mayor al tope de dos salarios mínimos: {money(lq_g['cap'])} en la zona general y "
            f"{money(lq_z['cap'])} en la Zona Libre de la Frontera Norte. En un despido, la prima se paga desde el primer año "
            "(artículos 162 y 486 de la Ley Federal del Trabajo)."
        ),
        "callout": (
            f"<strong>Un día más de antigüedad vale {money(lq_g['jump'])}.</strong> Quien renuncia con {LIQ_CLIFF - 1} años cumplidos no recibe "
            f"prima de antigüedad, sin importar su salario. Al cumplir {LIQ_CLIFF} recibe de golpe los {LIQ_CLIFF} años completos, "
            f"{PRIMA_DAYS * LIQ_CLIFF} días de salario topado: {money(lq_g['jump'])} en la zona general y {money(lq_z['jump'])} en la frontera norte."
        ),
        "aria": (
            f"La prima de antigüedad por renuncia es de cero pesos del año 1 al {LIQ_CLIFF - 1}. En el año {LIQ_CLIFF} salta a "
            f"{money(lq_g['jump'])} en la zona general y a {money(lq_z['jump'])} en la frontera norte, y después sube cada año."
        ),
        "chart": {
            "years": LIQ_YEARS, "cliff": LIQ_CLIFF, "y1": LIQ_Y1, "ystep": LIQ_YSTEP,
            "zones": [
                {"name": "Frontera norte", "tint": "rose", "vals": lq_z["vals"], "jump": f"+{money(lq_z['jump'])}"},
                {"name": "Zona general", "tint": "blue", "vals": lq_g["vals"], "jump": f"+{money(lq_g['jump'])}"},
            ],
            "sub": "por un día más de antigüedad",
            "zero": f"Renunciar con {LIQ_CLIFF - 1} años o menos: $0 de prima",
            "zero_small": [f"Hasta {LIQ_CLIFF - 1} años:", "$0 al renunciar"],
        },
    },
    "cruce": {
        "tab": "Cruce fiscal ZLFN y salarios caídos",
        "title": "Prima de antigüedad topada por cada año de servicio, frente a la exención de 90 UMA",
        "note": (
            "Pesos de 2026. La comparación con las 90 UMA considera solo la prima de antigüedad (artículo 93, fracción XIII, de la Ley del "
            f"ISR). Después del mes 12, el artículo 48 de la Ley Federal del Trabajo paga un interés de 2% mensual sobre 15 meses de salario."
        ),
        "callout": (
            "<strong>La misma prima queda exenta en el país y gravada en la frontera.</strong> En la zona general, la prima topada de "
            f"{money(lq_g['per_year'])} por año cabe siempre en las 90 UMA exentas. En la Zona Libre de la Frontera Norte (ZLFN) suma "
            f"{money(lq_z['per_year'])} y las rebasa por {money(zlfn_excess)} cada año de servicio. Aparte, en un juicio de {bp_months} "
            f"meses, el tope del artículo 48 paga {pesos(bp_capped)} de salarios caídos en lugar de {pesos(bp_full)}."
        ),
        "charts": [
            {
                "aria": (
                    f"Dos barras frente a la exención de {money(severance_exempt)} por año. En el resto del país la prima topada es de "
                    f"{money(lq_g['per_year'])}, toda exenta. En la frontera norte es de {money(lq_z['per_year'])}: {money(zlfn_excess)} quedan gravados."
                ),
                "seed": 601, "max": SEVERANCE_SCALE, "step": 200000,
                "mark": {"v": severance_exempt, "text": f"Exención de 90 UMA: {money(severance_exempt)}", "small": f"90 UMA: {money(severance_exempt)}"},
                "rows": [
                    {
                        "title": [["Resto del país", None, True], [money(lq_g["per_year"]), "sage", True], ["por año de servicio", None, False]],
                        "segs": [[0, lq_g["per_year"], "sage"]],
                        "after": {"v": lq_g["per_year"], "text": "100% exenta", "small": "exenta", "tint": "sage"},
                        "below": [[f"12 días con tope de {money(lq_g['cap'])} diarios", None, False]],
                    },
                    {
                        "title": [["Frontera norte", None, True], [money(lq_z["per_year"]), "rose", True], ["por año de servicio", None, False]],
                        "segs": [[0, severance_exempt, "sage"], [severance_exempt, lq_z["per_year"], "rose"]],
                        "after": {"v": lq_z["per_year"], "text": f"+{money(zlfn_excess)} al año gravables", "small": f"+{money(zlfn_excess)}", "tint": "rose"},
                        "below": [[f"12 días con tope de {money(lq_z['cap'])} diarios", None, False]],
                    },
                ],
            },
            {
                "aria": (
                    f"Dos barras. Sin tope, {bp_months} meses de salarios caídos suman {pesos(bp_full)}. Con el tope del artículo 48 suman "
                    f"{pesos(bp_capped)}: {pesos(bp_cut)} menos."
                ),
                "seed": 641, "max": bp_full, "step": 6000000,
                "rows": [
                    {
                        "title": [["Sin tope", None, True], [pesos(bp_full), None, True], [f"{bp_months} meses de salario completo", None, False]],
                        "segs": [[0, bp_full, "stone"]],
                        "below": [["Regla anterior a la reforma de 2012", None, False]],
                    },
                    {
                        "title": [["Con el tope del artículo 48", None, True], [pesos(bp_capped), "sage", True]],
                        "segs": [[0, bp_base, "sage"], [bp_base, bp_capped, "ochre"]],
                        "below": [["12 meses de salario", "sage", True], ["más intereses", "ochre", True]],
                        "bracket": {"a": bp_capped, "b": bp_full, "text": f"−{pesos(bp_cut)} (−{BP_CUT_PCT}%)", "small": f"−{pesos(bp_cut)}"},
                    },
                ],
            },
        ],
    },
}
LIQ_DEFAULT = "step"
LIQ_SUBTITLE = f"Salarios caídos en un juicio de {bp_months} meses, con un sueldo de {pesos(bp_salary)} al mes"
assert "2012 Reform" in liq_src

# ---------------------------------------------------------------------------------------------
# Apartado especial («Frontera judicial y origen oficial»), bloque A: the «error de salto» criterion
# of SCJN P./J. 90/99 against the four regimes above, parsed from MxLaw/ErrorDeSaltoScjn.lean
# (pure_art96_satisfies_on_clean_range_and_unique_rounding_micro_cliff, subsidio_empleo_2026_has_jump_error,
# imss_nomina_2026_has_two_distinct_jump_errors, resico_violates_no_jump_error_all_years,
# marginal_bracket_structure_prevents_jump_error, whole_base_rate_jump_forces_jump_error).
# The module only restates drops proved in IsrTarifas, ImssNomina2026 and Resico, so every witness
# below is rebuilt from the models of Hallazgos 3 and 4.
# ---------------------------------------------------------------------------------------------

salto_src = (root / "MxLaw/ErrorDeSaltoScjn.lean").read_text("utf8")
for needle in (
    "- **CPEUM Art. 31 fr. IV** (*principios de proporcionalidad y equidad tributarias*).",
    "- **SCJN Pleno Jurisprudencia `P./J. 90/99`** (Registro digital `193366`, Novena Época):",
    "SON VIOLATORIAS DE LOS PRINCIPIOS DE\n  PROPORCIONALIDAD Y EQUIDAD TRIBUTARIOS.»*",
    "def SatisfiesNoJumpError (net : Nat → Nat) (lo : Nat) : Prop :=\n  ∀ x y : Nat, lo ≤ x → x < y → net x ≤ net y\n",
    "def HasJumpError (net : Nat → Nat) (lo : Nat) : Prop :=\n  ∃ x y : Nat, lo ≤ x ∧ x < y ∧ net y < net x\n",
    "theorem no_jump_error_iff_not_has_jump",
    "theorem pure_art96_satisfies_on_clean_range_and_unique_rounding_micro_cliff",
    "theorem subsidio_empleo_2026_has_jump_error",
    "theorem imss_nomina_2026_has_two_distinct_jump_errors",
    "theorem resico_violates_no_jump_error_all_years (yr : MxLaw.Resico.ResicoYear) :",
    "def exactMarginalNetScaled (t r₁ r₂ g : Nat) : Nat :=\n  if g ≤ t then 10000 * g - r₁ * g\n  else 10000 * g - (r₁ * t + r₂ * (g - t))\n",
    "def wholeBaseNetScaled (t r₁ r₂ g : Nat) : Nat :=\n  if g ≤ t then 10000 * g - r₁ * g\n  else 10000 * g - r₂ * g\n",
    "theorem marginal_bracket_structure_prevents_jump_error (t r₁ r₂ : Nat)\n    (hr₁ : r₁ < 10000) (hr₂ : r₂ < 10000) :\n"
    "    SatisfiesNoJumpError (exactMarginalNetScaled t r₁ r₂) 0 := by",
    "theorem whole_base_rate_jump_forces_jump_error (t r₁ r₂ : Nat)\n    (hr : r₁ < r₂) (hr₂ : r₂ ≤ 10000) (hgap : 10000 < (r₂ - r₁) * t) :\n"
    "    HasJumpError (wholeBaseNetScaled t r₁ r₂) 0 := by",
    "refine ⟨t, t + 1, Nat.zero_le t, Nat.lt_succ_self t, ?_⟩",
    "is a **judicial (Level-4) judgment**, not an automated legal advice\ndetermination.",
):
    assert needle in salto_src, needle
SALTO_TESIS, SALTO_REGISTRO = "P./J. 90/99", "193366"
(rt_m_threshold, rt_m_drop), (rt_a_threshold, rt_a_drop) = ((resico_top[p]["threshold"], resico_top[p]["drop"]) for p in ("monthly", "annual"))


def net_art96(g):
    return g - isr_tariff(g)


# LISR art. 96 alone: of the ten changes of bracket, only the ninth loses a centavo
art96_boundaries = [b["upper"] for b in isr_brackets[:-1]]
art96_drops = [net_art96(g) - net_art96(g + 1) for g in art96_boundaries]
assert [d > 0 for d in art96_drops] == [i == 8 for i in range(10)], art96_drops
assert art96_drops[8] == 1 and art96_boundaries[8] == micro_lo and all(b["bps"] < 10000 for b in isr_brackets)
art96_clean = sum(d <= 0 for d in art96_drops)
assert art96_clean == 9
for statement in (
    f"MxLaw.IsrTarifas.netPayArt96 {micro_lo} = {net_art96(micro_lo)}",
    f"MxLaw.IsrTarifas.netPayArt96 {micro_hi} = {net_art96(micro_hi)}",
    f"MxLaw.IsrTarifas.netPayArt96 {micro_lo} - MxLaw.IsrTarifas.netPayArt96 {micro_hi} = {art96_drops[8]}",
    f"(∀ x y : Nat, 1 ≤ x → x < y → y ≤ {micro_lo} →\n      MxLaw.IsrTarifas.netPayArt96 x ≤ MxLaw.IsrTarifas.netPayArt96 y)",
    f"MxLaw.IsrTarifas.netPayArt96 y < MxLaw.IsrTarifas.netPayArt96 x →\n      x = {micro_lo} ∧ y = {micro_hi})",
    f"(1 ≤ {subsidy_limit} ∧ {subsidy_limit} < {step_gross} ∧",
    f"MxLaw.IsrTarifas.netPayWithSubsidy {subsidy_limit} - MxLaw.IsrTarifas.netPayWithSubsidy {step_gross} = {cliff_drop}",
    f"(1 ≤ {smg_monthly} ∧ {smg_monthly} < {smg_step} ∧",
    f"MxLaw.ImssNomina2026.realNetPayMonthly {smg_monthly} - MxLaw.ImssNomina2026.realNetPayMonthly {smg_step} = {imss_drop1}",
    f"MxLaw.ImssNomina2026.realNetPayMonthly {subsidy_limit} - MxLaw.ImssNomina2026.realNetPayMonthly {step_gross} = {imss_drop2}",
    f"1 ≤ {rt_m_threshold} ∧ {rt_m_threshold} < {rt_m_threshold + 1} ∧",
    f"MxLaw.Resico.resicoMonthlyNet yr {rt_m_threshold} - MxLaw.Resico.resicoMonthlyNet yr {rt_m_threshold + 1} = {rt_m_drop}",
    f"1 ≤ {rt_a_threshold} ∧ {rt_a_threshold} < {rt_a_threshold + 1} ∧",
    f"MxLaw.Resico.resicoAnnualNet yr {rt_a_threshold} - MxLaw.Resico.resicoAnnualNet yr {rt_a_threshold + 1} = {rt_a_drop}",
):
    assert has_statement(salto_src, statement), statement
assert "For both `ResicoYear.y2026` and `ResicoYear.y2027`" in salto_src and sorted(resico_ceiling) == [2026, 2027]


def marginal_net_scaled(t, r1, r2, g):
    return 10000 * g - r1 * g if g <= t else 10000 * g - (r1 * t + r2 * (g - t))


def whole_base_net_scaled(t, r1, r2, g):
    return 10000 * g - r1 * g if g <= t else 10000 * g - r2 * g


# Each of the eight RESICO steps meets the hypotheses of whole_base_rate_jump_forces_jump_error, and the
# same threshold and rates under a marginal tariff do not lose income (marginal_bracket_structure_prevents_jump_error).
resico_steps_checked = 0
for period, bands in resico_bands.items():
    for (t, r1), r2 in zip(bands, [b for _, b in bands[1:]] + [resico_top_bps]):
        assert r1 < r2 <= 10000 and 10000 < (r2 - r1) * t, (period, t)
        assert whole_base_net_scaled(t, r1, r2, t + 1) < whole_base_net_scaled(t, r1, r2, t), (period, t)
        assert marginal_net_scaled(t, r1, r2, t) <= marginal_net_scaled(t, r1, r2, t + 1), (period, t)
        resico_steps_checked += 1
assert resico_steps_checked == 8

SALTO_LOG_TENTHS = 62
salto_rows = [
    {
        "group": {"text": "Tarifa marginal: la tasa nueva solo grava el excedente", "small": "Tarifa marginal, sobre el excedente", "tint": "sage"},
        "name": "ISR puro, artículo 96", "design": "sin subsidio ni cuotas",
        "lo": micro_lo, "drop": art96_drops[8],
        "steps": {"n": len(art96_boundaries), "bad": 8, "text": f"{art96_clean} de {len(art96_boundaries)} cambios de renglón sin salto; el único es un redondeo de la cuota fija",
                  "small": f"{art96_clean} de {len(art96_boundaries)} sin salto"},
    },
    {
        "group": {"text": "Monto o tasa que cambia sobre el total", "small": "Monto o tasa sobre el total", "tint": "rose"},
        "name": "Nómina con cuota del IMSS", "design": "artículo 36 de la Ley del Seguro Social: por encima del salario mínimo, la cuota obrera se cobra completa",
        "lo": smg_monthly, "drop": imss_drop1,
    },
    {"name": "Subsidio al empleo 2026", "design": "descuento fijo que desaparece completo", "lo": subsidy_limit, "drop": cliff_drop},
    {"name": "RESICO, pago mensual", "design": f"la tasa pasa de {resico_cliffs['monthly'][-1]['from']} a {resico_cliffs['monthly'][-1]['to']} sobre el ingreso total", "lo": rt_m_threshold, "drop": rt_m_drop},
    {"name": "RESICO, cálculo anual", "design": f"la tasa pasa de {resico_cliffs['annual'][-1]['from']} a {resico_cliffs['annual'][-1]['to']} sobre el ingreso total", "lo": rt_a_threshold, "drop": rt_a_drop},
]
assert [(money(r["lo"]), money(r["lo"] + 1), "−" + money(r["drop"])) for r in salto_rows] == [
    ("$141,880.66", "$141,880.67", "−$0.01"), ("$9,451.20", "$9,451.21", "−$235.52"), ("$11,492.66", "$11,492.67", "−$535.64"),
    ("$208,333.33", "$208,333.34", "−$1,041.66"), ("$2,500,000.00", "$2,500,000.01", "−$12,499.99")]
assert [r["drop"] for r in salto_rows] == [1, 23552, 53564, 104166, 1249999]
# the log scale starts at one centavo and ends just past the largest drop
assert max(r["drop"] for r in salto_rows) ** 10 < 10 ** SALTO_LOG_TENTHS < (10 * max(r["drop"] for r in salto_rows)) ** 10
salto_chart = {
    "log_tenths": SALTO_LOG_TENTHS,
    "ticks": [{"k": k, "text": money(10**k) if k < 2 else pesos(10**k)} for k in range(SALTO_LOG_TENTHS // 10 + 1)],
    "rows": [
        {**{k: r[k] for k in ("name", "design", "drop") if k in r}, "group": r.get("group"), "steps": r.get("steps"),
         "value": "−" + money(r["drop"]), "witness": f"de {money(r['lo'])} a {money(r['lo'] + 1)}", "witness_small": f"{money(r['lo'])} → {money(r['lo'] + 1)}"}
        for r in salto_rows
    ],
}
SALTO_ARIA = (
    "Caída del ingreso neto por un centavo más de ingreso, en escala logarítmica. "
    + spanish_list([f"{r['name']}: {money(r['drop'])}" for r in salto_rows]) + "."
)

# ---------------------------------------------------------------------------------------------
# Apartado especial, bloque B: binding labour and social-security jurisprudence against the literal
# text, parsed from MxLaw/JurisprudenciaLaboral.lean (art48_readings_agree_up_to_13_months,
# art48_compound_ge_simple, art48_scjn_vs_compound_witnesses_15k,
# art48_compound_overtakes_uncapped_at_month_118, issste_2026_cap_divergence,
# issste_uma_cap_universal_impact). The model below mirrors the Lean definitions in integer centavos.
# ---------------------------------------------------------------------------------------------

juris_src = (root / "MxLaw/JurisprudenciaLaboral.lean").read_text("utf8")
juris_flat = re.sub(r"\s+", " ", juris_src)
assert tuple(lean_nat(juris_src, name) for name in ("uma2026", "smgGeneral2026", "smgZlfn2026")) == (uma, smg, smg_zlfn)
for needle in (
    "def backPayScjnSimple (monthlySal months : Nat) : Centavos :=\n  if months ≤ 12 then months * monthlySal\n"
    "  else 12 * monthlySal + ((months - 12) * 15 * monthlySal * 2) / 100\n",
    "def compoundMonthly (base : Centavos) : Nat → Centavos\n  | 0 => base\n  | k + 1 =>\n      let prev := compoundMonthly base k\n"
    "      prev + (prev * 2) / 100\n",
    "def backPayLiteralCompound (monthlySal months : Nat) : Centavos :=\n  if months ≤ 12 then months * monthlySal\n  else\n"
    "    let base0 := 15 * monthlySal\n    12 * monthlySal + (compoundMonthly base0 (months - 12) - base0)\n",
    "def backPayUncapped (monthlySal months : Nat) : Centavos :=\n  months * monthlySal\n",
    "theorem art48_readings_agree_up_to_13_months :\n    ∀ sal m : Nat, m ≤ 13 → backPayScjnSimple sal m = backPayLiteralCompound sal m := by",
    "theorem art48_compound_ge_simple :\n    ∀ pesos m : Nat,\n      backPayScjnSimple (100 * pesos) m ≤ backPayLiteralCompound (100 * pesos) m := by",
    "theorem art48_scjn_vs_compound_witnesses_15k", "theorem art48_compound_overtakes_uncapped_at_month_118",
    "def isssteCapDailyUma : Centavos := 10 * uma2026\n", "def isssteCapDailySmg : Centavos := 10 * smgGeneral2026\n",
    "def issstePensionDailyUma (dailyWage : Centavos) : Centavos := min dailyWage isssteCapDailyUma\n",
    "def issstePensionDailySmg (dailyWage : Centavos) : Centavos := min dailyWage isssteCapDailySmg\n",
    "theorem issste_2026_cap_divergence", "theorem issste_uma_cap_universal_impact",
    "(w ≤ isssteCapDailyUma → issstePensionDailyUma w = issstePensionDailySmg w) ∧",
    "(isssteCapDailyUma < w → issstePensionDailyUma w < issstePensionDailySmg w) ∧",
):
    assert needle in juris_src, needle
for needle in (
    "**Statutory text (reformed DOF `2012-11-30`):**",
    "**SCJN Segunda Sala Jurisprudencia `2a./J. 28/2016 (10a.)` (Registro digital `2011180`):**",
    "**SCJN Segunda Sala Jurisprudencia `2a./J. 165/2016 (10a.)` (Registro digital `2013286`):**",
    "does **not** mean monthly compound interest",
    "**SCJN Segunda Sala Jurisprudencia `2a./J. 30/2021 (10a.)` (Contradicción de Tesis `200/2020`, Registro digital `2023299`):**",
    "DEBE CUANTIFICARSE CON BASE EN EL VALOR DE LA UNIDAD DE MEDIDA Y ACTUALIZACIÓN (UMA) Y NO EN EL SALARIO MÍNIMO.",
    "Constitutional UMA de-indexation reform (DOF `2016-01-27`)",
    "does not calculate individual case awards",
):
    assert needle in juris_flat, needle


def bp_simple(salary, months):
    return months * salary if months <= 12 else 12 * salary + (months - 12) * 15 * salary * 2 // 100


def compound_monthly(base, k):
    for _ in range(k):
        base += base * 2 // 100
    return base


def bp_compound(salary, months):
    if months <= 12:
        return months * salary
    base0 = 15 * salary
    return 12 * salary + (compound_monthly(base0, months - 12) - base0)


def bp_uncapped(salary, months):
    return months * salary


JL_SALARY, JL_M0, JL_M1, JL_CROSS, JL_FIVE_YEARS = bp_salary, 12, 120, 118, 60
JL_PICKS = [24, 36, 60, 118]
assert JL_SALARY == 1500000 and JL_SALARY % 100 == 0
jl = {m: {"simple": bp_simple(JL_SALARY, m), "compound": bp_compound(JL_SALARY, m), "uncapped": bp_uncapped(JL_SALARY, m)} for m in range(JL_M1 + 1)}
for m in (24, 36, 60):
    for statement in (
        f"backPayScjnSimple {JL_SALARY} {m} = {jl[m]['simple']}",
        f"backPayLiteralCompound {JL_SALARY} {m} = {jl[m]['compound']}",
        f"backPayLiteralCompound {JL_SALARY} {m} - backPayScjnSimple {JL_SALARY} {m} = {jl[m]['compound'] - jl[m]['simple']}",
        f"backPayUncapped {JL_SALARY} {m} = {jl[m]['uncapped']}",
    ):
        assert has_statement(juris_src, statement), statement
for statement in (
    f"backPayLiteralCompound {JL_SALARY} {JL_CROSS - 1} = {jl[JL_CROSS - 1]['compound']}",
    f"backPayUncapped {JL_SALARY} {JL_CROSS - 1} = {jl[JL_CROSS - 1]['uncapped']}",
    f"backPayLiteralCompound {JL_SALARY} {JL_CROSS - 1} ≤ backPayUncapped {JL_SALARY} {JL_CROSS - 1}",
    f"backPayLiteralCompound {JL_SALARY} {JL_CROSS} = {jl[JL_CROSS]['compound']}",
    f"backPayUncapped {JL_SALARY} {JL_CROSS} = {jl[JL_CROSS]['uncapped']}",
    f"backPayUncapped {JL_SALARY} {JL_CROSS} < backPayLiteralCompound {JL_SALARY} {JL_CROSS}",
    f"backPayLiteralCompound {JL_SALARY} {JL_CROSS} - backPayUncapped {JL_SALARY} {JL_CROSS} = {jl[JL_CROSS]['compound'] - jl[JL_CROSS]['uncapped']}",
    f"backPayScjnSimple {JL_SALARY} {JL_CROSS} = {jl[JL_CROSS]['simple']}",
):
    assert has_statement(juris_src, statement), statement
# the universally quantified statements, re-checked month by month at this salary
assert all(jl[m]["simple"] == jl[m]["compound"] for m in range(14)) and jl[14]["simple"] < jl[14]["compound"]
assert all(jl[m]["simple"] <= jl[m]["compound"] for m in jl) and all(jl[m]["simple"] == back_pay(JL_SALARY, m) for m in jl)
assert all(jl[m]["compound"] <= jl[m]["uncapped"] for m in range(JL_CROSS)) and all(jl[m]["compound"] > jl[m]["uncapped"] for m in range(JL_CROSS, JL_M1 + 1))
assert jl[JL_M0]["simple"] == jl[JL_M0]["compound"] == jl[JL_M0]["uncapped"] == bp_base
jl_cross_gap = jl[JL_CROSS]["compound"] - jl[JL_CROSS]["uncapped"]
jl_five_gap = jl[JL_FIVE_YEARS]["compound"] - jl[JL_FIVE_YEARS]["simple"]
assert [money(jl[m][k]) for k in ("uncapped", "compound", "simple") for m in (12, 24, 36, 60, 118)] == [
    "$180,000.00", "$360,000.00", "$540,000.00", "$900,000.00", "$1,770,000.00",
    "$180,000.00", "$240,354.36", "$316,898.25", "$537,090.44", "$1,790,693.98",
    "$180,000.00", "$234,000.00", "$288,000.00", "$396,000.00", "$657,000.00"]
assert (money(jl_five_gap), money(jl_cross_gap)) == ("$141,090.44", "$20,693.98")
JL_Y1, JL_YSTEP = 200000000, 50000000
assert max(v for row in jl.values() for v in row.values()) < JL_Y1

issste_uma, issste_smg = 10 * uma, 10 * smg
issste_gap = issste_smg - issste_uma
ISSSTE_MONTH, ISSSTE_YEAR, ISSSTE_YEARS = 30, 360, 20
issste_days = ISSSTE_YEAR * ISSSTE_YEARS
for statement in (
    f"isssteCapDailyUma = {issste_uma}",
    f"isssteCapDailySmg = {issste_smg}",
    f"isssteCapDailySmg - isssteCapDailyUma = {issste_gap}",
    f"{ISSSTE_MONTH} * isssteCapDailyUma = {ISSSTE_MONTH * issste_uma}",
    f"{ISSSTE_MONTH} * isssteCapDailySmg = {ISSSTE_MONTH * issste_smg}",
    f"{ISSSTE_MONTH} * isssteCapDailySmg - {ISSSTE_MONTH} * isssteCapDailyUma = {ISSSTE_MONTH * issste_gap}",
    f"{ISSSTE_YEAR} * (isssteCapDailySmg - isssteCapDailyUma) = {ISSSTE_YEAR * issste_gap}",
    f"{issste_days} * isssteCapDailyUma = {issste_days * issste_uma}",
    f"{issste_days} * isssteCapDailySmg = {issste_days * issste_smg}",
    f"{issste_days} * isssteCapDailySmg - {issste_days} * isssteCapDailyUma = {issste_days * issste_gap}",
    f"(isssteCapDailySmg ≤ w → issstePensionDailySmg w - issstePensionDailyUma w = {issste_gap})",
):
    assert has_statement(juris_src, statement), statement
assert "(62 * isssteCapDailySmg < 100 * (isssteCapDailySmg - isssteCapDailyUma) ∧\n     100 * (isssteCapDailySmg - isssteCapDailyUma) < 63 * isssteCapDailySmg)" in juris_src
assert 62 * issste_smg < 100 * issste_gap < 63 * issste_smg
# issste_uma_cap_universal_impact, re-checked centavo by centavo up to twice the literal cap
for w in range(2 * issste_smg + 1):
    by_uma, by_smg = min(w, issste_uma), min(w, issste_smg)
    assert (by_uma == by_smg) if w <= issste_uma else (by_uma < by_smg), w
    assert w < issste_smg or by_smg - by_uma == issste_gap, w
issste_m_uma, issste_m_smg, issste_m_gap = (ISSSTE_MONTH * v for v in (issste_uma, issste_smg, issste_gap))
issste_pct_tenths = (1000 * issste_gap + issste_smg // 2) // issste_smg
ISSSTE_PCT = f"{issste_pct_tenths // 10}.{issste_pct_tenths % 10}"
issste_total_gap = issste_days * issste_gap
ISSSTE_GAP_MILLIONS = f"{(issste_total_gap // 100 + 5000) // 10**6}.{(issste_total_gap // 100 + 5000) // 10**4 % 100:02d}"
assert [pesos(v) for v in (issste_m_smg, issste_m_uma, issste_m_gap, issste_days * issste_smg, issste_days * issste_uma, issste_total_gap)] == [
    "$94,512", "$35,193", "$59,319", "$22,682,880", "$8,446,320", "$14,236,560"]
assert (ISSSTE_PCT, ISSSTE_GAP_MILLIONS, money(issste_uma), money(issste_smg), money(issste_gap)) == ("62.8", "14.24", "$1,173.10", "$3,150.40", "$1,977.30")
ISSSTE_SCALE = 10000000
assert issste_m_smg < ISSSTE_SCALE

jl_picks = {}
for m in JL_PICKS:
    v, gap = jl[m], jl[m]["compound"] - jl[m]["simple"]
    assert m % 12 == 0 or m == JL_CROSS
    span = f"{m // 12} años" if m % 12 == 0 else f"{m} meses"
    jl_picks[str(m)] = {
        "pill": f"{m} meses", "m": m, "uncapped": money(v["uncapped"]), "compound": money(v["compound"]), "simple": money(v["simple"]),
        "gap": "+" + money(gap), "gap_u": f"de más con la lectura compuesta, a los {span} de juicio",
    }
JL_DEFAULT_PICK = str(JL_FIVE_YEARS)
juris_views = {
    "interes": {
        "tab": "Intereses art. 48 LFT (2a./J. 165/2016)",
        "title": f"Salarios vencidos acumulados según los meses que dura el juicio, con un sueldo de {pesos(JL_SALARY)} al mes",
        "note": (
            "Pesos. Hasta el mes 12 las tres reglas pagan el salario completo. Después, el artículo 48 de la Ley Federal del Trabajo "
            "paga intereses de 2% mensual sobre 15 meses de salario, «capitalizable al momento del pago». La jurisprudencia 2a./J. 28/2016 "
            f"(registro digital 2011180) validó el tope de 12 meses y la 2a./J. 165/2016 (registro digital 2013286) fijó que el interés es simple."
        ),
        "callout": (
            "<strong>Capitalizar cada mes haría que el tope pagara más que no tener tope.</strong> Leída como interés compuesto mensual, la "
            f"frase «capitalizable al momento del pago» rebasa en el mes {JL_CROSS} al salario completo sin tope: {money(jl[JL_CROSS]['compound'])} "
            f"frente a {money(jl[JL_CROSS]['uncapped'])}, {money(jl_cross_gap)} de más. La reforma de 2012 buscaba limitar esos pagos; con el interés "
            f"simple que fijó la Segunda Sala, el mismo juicio suma {money(jl[JL_CROSS]['simple'])}."
        ),
        "aria": (
            f"Tres curvas del mes {JL_M0} al {JL_M1}. Sin tope, el salario acumulado crece en línea recta hasta {money(jl[JL_CROSS]['uncapped'])} en el mes {JL_CROSS}. "
            f"Con interés compuesto mensual crece cada vez más rápido: {money(jl[JL_FIVE_YEARS]['compound'])} en el mes {JL_FIVE_YEARS} y {money(jl[JL_CROSS]['compound'])} en el mes {JL_CROSS}, "
            f"donde rebasa a la línea sin tope. Con interés simple llega a {money(jl[JL_FIVE_YEARS]['simple'])} en el mes {JL_FIVE_YEARS} y a {money(jl[JL_CROSS]['simple'])} en el mes {JL_CROSS}."
        ),
        "chart": {
            "m0": JL_M0, "m1": JL_M1, "mstep": 12, "y1": JL_Y1, "ystep": JL_YSTEP,
            "simple": [jl[m]["simple"] for m in range(JL_M0, JL_M1 + 1)],
            "compound": [jl[m]["compound"] for m in range(JL_M0, JL_M1 + 1)],
            "uncapped": [jl[m]["uncapped"] for m in range(JL_M0, JL_M1 + 1)],
            "five": {"m": JL_FIVE_YEARS, "text": f"+{money(jl_five_gap)} a 5 años (mes {JL_FIVE_YEARS})", "small": f"+{money(jl_five_gap)} (mes {JL_FIVE_YEARS})"},
            "cross": {
                "m": JL_CROSS, "text": f"Mes {JL_CROSS}: el compuesto rebasa el salario sin tope",
                "sub": f"{money(jl[JL_CROSS]['compound'])} frente a {money(jl[JL_CROSS]['uncapped'])}: +{money(jl_cross_gap)}",
                "small": [f"Mes {JL_CROSS}: el compuesto", "rebasa el salario sin tope"],
            },
            "names": {
                "uncapped": "Sin tope (antes de 2012)",
                "compound": "Compuesto mensual: lectura literal rechazada",
                "simple": "Interés simple: jurisprudencia 2a./J. 165/2016",
            },
        },
        "picks": jl_picks,
    },
    "issste": {
        "tab": "Pensión ISSSTE en UMA (2a./J. 30/2021)",
        "title": "Tope mensual de una pensión del ISSSTE en 2026, según la unidad con que se mida",
        "note": (
            f"Pesos de 2026, por meses de {ISSSTE_MONTH} días: UMA diaria de {money(uma)} (INEGI) y salario mínimo general de {money(smg)} (CONASAMI). "
            "Aplica a la Ley del ISSSTE abrogada y al régimen del artículo décimo transitorio de la ley vigente. Jurisprudencia 2a./J. 30/2021, "
            "contradicción de tesis 200/2020, registro digital 2023299."
        ),
        "callout": (
            f"<strong>Una palabra del texto vale {pesos(issste_m_gap)} al mes.</strong> La ley fija el tope en «diez veces el salario mínimo»: "
            f"{pesos(issste_m_smg)} al mes en 2026. La Segunda Sala resolvió que debe medirse en UMA: {pesos(issste_m_uma)}, {ISSSTE_PCT}% menos. "
            f"El cambio solo alcanza a las pensiones superiores a {money(issste_uma)} diarios (10 UMA); por debajo de esa cifra, las dos lecturas pagan lo mismo."
        ),
        "aria": (
            f"Dos barras. Con el texto literal de diez salarios mínimos, el tope es de {pesos(issste_m_smg)} al mes. Con la jurisprudencia, de diez UMA, "
            f"es de {pesos(issste_m_uma)} al mes: {pesos(issste_m_gap)} menos, {ISSSTE_PCT} por ciento."
        ),
        "chart": {
            "seed": 733, "max": ISSSTE_SCALE, "step": 2000000,
            "rows": [
                {
                    "title": [["Texto literal", None, True], [f"{pesos(issste_m_smg)} al mes", None, True], ["tope de 10 salarios mínimos", None, False]],
                    "segs": [[0, issste_m_smg, "stone"]],
                    "below": [[f"{pesos(issste_days * issste_smg)} en {ISSSTE_YEARS} años", None, False]],
                },
                {
                    "title": [["Jurisprudencia", None, True], [f"{pesos(issste_m_uma)} al mes", "sage", True], ["tope de 10 UMA", None, False]],
                    "segs": [[0, issste_m_uma, "sage"]],
                    "below": [[f"{pesos(issste_days * issste_uma)} en {ISSSTE_YEARS} años", None, False]],
                    "bracket": {"a": issste_m_uma, "b": issste_m_smg, "text": f"−{pesos(issste_m_gap)} al mes (−{ISSSTE_PCT}%)", "small": f"−{pesos(issste_m_gap)} (−{ISSSTE_PCT}%)"},
                },
            ],
        },
    },
}
JURIS_DEFAULT = "interes"

# ---------------------------------------------------------------------------------------------
# Apartado especial, bloque C: provenance of the texts (reviews/level0_dof_audit.json). Two pinned
# DOF decrees compared clause by clause with the consolidated text, and the editorial marks,
# edition dates and documented divergences of the captures. Since v13 the forensics cover the whole
# corpus, so L0_LAWS must equal summary["laws"].
# ---------------------------------------------------------------------------------------------

level0 = json.loads((root / "reviews/level0_dof_audit.json").read_text("utf8"))
L0_LAWS = level0["laws_scanned"]
assert L0_LAWS == summary["laws"] == 758
l0_dof, l0_corpus = level0["dof_to_scjn_verification"], level0["corpus_level0_forensics"]
l0_decrees = {d["dof_codigo"]: d["dof_date"] for d in l0_dof["pinned_decrees"]}
assert l0_decrees == {"5781417": "2026-03-03", "5786537": "2026-05-01"}, l0_decrees
assert all(re.fullmatch(r"[0-9a-f]{64}", d["sha256"]) and d["title"].startswith("DECRETO por el que se reforman") for d in l0_dof["pinned_decrees"])
l0_clauses = l0_dof["clauses"]
assert len(l0_clauses) == l0_dof["substantive_clauses_checked"] == l0_dof["substantive_clauses_exact_match"] == 11
assert all(c["exact_match"] is True and l0_decrees[c["dof_codigo"]] == c["dof_date"] and c["law_id"] in laws for c in l0_clauses)
assert sorted({c["law_id"] for c in l0_clauses}) == ["cpeum", "reforma-laboral"]
assert l0_dof["transitional_articles_checked"] == l0_dof["transitional_articles_exact_match"] == 11
l0_trap = l0_dof["vacatio_legis_trap"]
assert l0_trap["law_id"] == "reforma-laboral" and l0_trap["articles"] == ["article:59", "article:66"]
assert laws["reforma-laboral"]["short_title"] == "Ley Federal del Trabajo"
# the gradual schedules named by the audit are the ones Hallazgo 2 parses from Jornada2027.lean
l0_schedule = "->".join(str(ordinary[y]) for y in years) + " h and " + "->".join(str(cuarto[y]) for y in years) + " h"
assert l0_schedule == "48->46->44->42->40 h and 9->9->10->11->12 h" and f"({l0_schedule})" in l0_trap["finding"]
for needle in ("Art. 59 ('cuarenta horas')", "Art. 66 ('doce horas')", "immediately upon publication (2026-05-01)", "transitories Segundo and Cuarto"):
    assert needle in l0_trap["finding"], needle
assert (ordinary[2030], literal_66) == (40, 12)

L0_SIC, L0_SIC_LAWS, L0_NDE, L0_NDE_LAWS = (l0_corpus[k] for k in ("sic_articles", "sic_laws", "nde_articles", "nde_laws"))
L0_RECENT, L0_OLD = l0_corpus["editions_2025_2026"], l0_corpus["editions_pre_2020"]
assert (L0_SIC, L0_SIC_LAWS, L0_NDE, L0_NDE_LAWS, L0_RECENT, L0_OLD) == (4999, 516, 6430, 176, 410, 194)
l0_sic_tenths = (1000 * L0_SIC_LAWS + L0_LAWS // 2) // L0_LAWS
assert l0_corpus["sic_share_pct"] == 68.1 and l0_sic_tenths == 681
L0_SIC_PCT = f"{l0_sic_tenths // 10}.{l0_sic_tenths % 10}"
for rows, key, total in ((l0_corpus["top_sic_laws"], "articles_with_sic", L0_SIC), (l0_corpus["top_nde_laws"], "articles_with_nde", L0_NDE)):
    assert all(r["law_id"] in laws for r in rows) and [r[key] for r in rows] == sorted((r[key] for r in rows), reverse=True) and sum(r[key] for r in rows) < total
# the audit and data/laws.csv describe the same 758 editions, so the edition counts must match exactly
edition_years = [int(r["edition_published_at"][:4]) for r in laws.values()]
assert len(edition_years) == L0_LAWS and L0_RECENT == sum(y in (2025, 2026) for y in edition_years)
assert L0_OLD == sum(y < 2020 for y in edition_years)
l0_oldest = l0_corpus["oldest_editions"][0]
assert l0_oldest["edition_published_at"] == min(r["edition_published_at"] for r in laws.values()) == laws[l0_oldest["law_id"]]["edition_published_at"]
L0_OLDEST_ISO, L0_OLDEST_TITLE = l0_oldest["edition_published_at"], l0_oldest["title"]
assert (L0_OLDEST_ISO, L0_OLDEST_TITLE) == ("1927-03-26", "Ley de Reclamaciones por Daños Provenientes de la Revolución")


def spanish_date(iso):
    y, m, d = (int(part) for part in iso.split("-"))
    return f"{d} de {MONTHS[m - 1]} de {y}"


l0_cases = {d["id"]: d for d in level0["documented_level0_divergences"]}
assert [(d["id"], d["kind"], d["law_id"]) for d in level0["documented_level0_divergences"]] == [
    ("zacatecas_cf_272_sic", "official_gazette_typo", "zacatecas-codigo-fiscal"),
    ("campeche_cp_219_quater_dot", "compilation_formatting_glitch", "campeche-codigo-penal"),
    ("lisr_2026_11_13_vacatio", "premature_consolidation_overwrite", "lisr"),
    ("sinaloa_cc_1975_lag", "stale_state_capture", "sinaloa-codigo-civil"),
]
assert all(d["law_id"] in laws for d in l0_cases.values())
for case, needles in (
    ("zacatecas_cf_272_sic", ("'II (SIC).'", "fracción III", "'artículo 272 fracción III'", "Art. 272 (cited by Art. 271)")),
    ("campeche_cp_219_quater_dot", ("'Artículo. 219 Quáter.-'", "broke automated article splitting", "P.O. 2019-06-10")),
    ("lisr_2026_11_13_vacatio", ("cinco millones de pesos", "2027-01-01", "Artículo Segundo", "DOF 2026-11-13")),
    ("sinaloa_cc_1975_lag", ("2013 Código Familiar", "corpus_gap", "capture 1975-08-15", "Art. 625")),
):
    for needle in needles:
        assert needle in l0_cases[case]["summary"] + " " + l0_cases[case]["provision"], (case, needle)
l0_lisr_dof, l0_lisr_eff = re.fullmatch(r".*\(DOF (\d{4}-\d{2}-\d{2}), effective (\d{4}-\d{2}-\d{2})\)", l0_cases["lisr_2026_11_13_vacatio"]["provision"]).groups()
assert spanish_date(l0_lisr_dof) == RESICO_DOF_DATE and laws["lisr"]["edition_published_at"] == l0_lisr_dof and pesos(resico_ceiling[2027]) == "$5,000,000"
assert laws["sinaloa-codigo-civil"]["edition_published_at"] == "1975-08-15"
l0_dates = [spanish_date(d) for d in sorted(l0_decrees.values())]
assert l0_dates == ["3 de marzo de 2026", "1 de mayo de 2026"]
L0_CODES = spanish_list(sorted(l0_decrees))

level0_cards = [
    {
        "tag": "Trampa de vigencia", "place": "Federal",
        "headline": "La Ley Federal del Trabajo consolidada ya dice «cuarenta horas», pero esa cifra todavía no rige",
        "body": (
            f"Desde el {spanish_date(l0_decrees['5786537'])}, los artículos 59 y 66 del texto consolidado dicen «cuarenta horas» de jornada y «doce horas» "
            f"extra. El calendario que obliga de {years[0]} a {years[-2]} —{spanish_list([str(ordinary[y]) for y in years[:-1]])} horas de jornada; "
            f"{spanish_list([str(cuarto[y]) for y in years[:-1]])} horas extra— está solo en los transitorios Segundo y Cuarto del decreto."
        ),
        "where": "Ley Federal del Trabajo, artículos 59 y 66, y transitorios del decreto de reforma",
        "lesson": f"Leer el artículo consolidado sin los transitorios da la regla equivocada para {years[0]}–{years[-2]}.",
    },
    {
        "tag": "Errata oficial «(SIC)»", "place": laws["zacatecas-codigo-fiscal"]["jurisdiction"],
        "headline": "Un numeral repetido en el periódico oficial dejó rota una cita del Código Fiscal de Zacatecas",
        "body": (
            "El artículo 272 se publicó con «II (SIC).» en el lugar que corresponde a la fracción III. La Suprema Corte conservó la errata tal como "
            "se imprimió, y la remisión del artículo 271 al «artículo 272 fracción III» quedó sin destino."
        ),
        "where": f"{laws['zacatecas-codigo-fiscal']['short_title']}, artículos 271 y 272",
        "lesson": "La errata nació en la publicación oficial; el texto consolidado la reproduce con fidelidad.",
    },
    {
        "tag": "Reforma adelantada", "place": "Federal",
        "headline": "La Ley del ISR consolidada ya muestra el tope de $5 millones en RESICO antes de que entre en vigor",
        "body": (
            f"Tras el decreto del {spanish_date(l0_lisr_dof)}, el texto consolidado sustituyó de inmediato el artículo 113-E por «cinco millones de pesos», "
            f"aunque ese tope entra en vigor el {spanish_date(l0_lisr_eff)}. Además, el bloque del decreto en el texto consolidado arranca en el Artículo Segundo, "
            "sin reproducir el transitorio de entrada en vigor."
        ),
        "where": f"{laws['lisr']['short_title']}, artículo 113-E y decreto del {spanish_date(l0_lisr_dof)}",
        "lesson": "El texto consolidado puede adelantarse a la vigencia real igual que puede atrasarse.",
    },
    {
        "tag": "Punto intruso y edición histórica", "place": spanish_list([laws["campeche-codigo-penal"]["jurisdiction"], laws["sinaloa-codigo-civil"]["jurisdiction"]]),
        "headline": "Un punto de más ocultó un artículo vigente, y una captura de 1975 obligó a descartar un falso defecto",
        "body": (
            "En el Código Penal de Campeche, el encabezado «Artículo. 219 Quáter.-» rompió la división automática del texto: el artículo parecía "
            "no existir hasta cotejarlo con el Periódico Oficial del 10 de junio de 2019. En Sinaloa, la captura del Código Civil es de 1975, "
            "anterior al Código Familiar de 2013: lo registramos como hueco del corpus, no como error de la ley."
        ),
        "where": "Código Penal de Campeche, artículo 219 Quáter; Código Civil de Sinaloa, artículo 625",
        "lesson": "Antes de reportar un defecto hay que descartar que venga de la captura.",
    },
]
assert spanish_date("2019-06-10") == "10 de junio de 2019"

# ---------------------------------------------------------------------------------------------
# Apartado especial, bloque D: the bill linter, parsed from MxLaw/BillLinter.lean and the three
# patches in examples/bills (replay_dof_2024_09_15_cpeum_art95_caught,
# replay_dof_2025_04_16_lopsrm_art37_caught, lint_aguinaldo_30d_tax_explosion,
# lint_aguinaldo_30d_universal_threshold, lint_aguinaldo_30d_imss_ripple,
# lint_aguinaldo_30d_companion_fix). The model mirrors lintBill and the payroll definitions and
# must reproduce every value the kernel proved.
# ---------------------------------------------------------------------------------------------

bl_src = (root / "MxLaw/BillLinter.lean").read_text("utf8")
bl_flat = re.sub(r"\s+", " ", bl_src)
assert re.findall(r"^import (\S+)$", bl_src, re.M) == ["MxLaw.Basic", "MxLaw.AguinaldoPtu2026", "MxLaw.IsrTarifas", "MxLaw.ImssNomina2026"]
BL_THEOREMS = [
    "applyBill_nil", "applyBill_append", "lintBill_empty_is_clean",
    "replay_dof_2024_09_15_cpeum_art95_caught", "replay_dof_2025_04_16_lopsrm_art37_caught",
    "lint_aguinaldo_30d_tax_explosion", "lint_aguinaldo_30d_universal_threshold",
    "lint_aguinaldo_30d_imss_ripple", "lint_aguinaldo_30d_companion_fix",
]
assert re.findall(r"^theorem (\w+)", bl_src, re.M) == BL_THEOREMS
for definition in (
    "def applyBill (cs : CorpusSlice) (ops : List AmendmentOp) : CorpusSlice := ops.foldl applyOp cs",
    "newlyBrokenFracs := (brokenFracRefs after).filter (fun x => !bFracBefore.contains x)",
    "if u.repealedFracciones.contains f || !u.fracciones.contains f then some (r.site, r.citedKey, f)",
    "def aguinaldoForDays (days dailyWage : Nat) : Nat := days * dailyWage",
    "def integrationFactor10000 (aguinaldoDays : Nat) : Nat := ((365 + aguinaldoDays + 3) * 10000) / 365",
    "if g ≤ 945120 then 0 else let sbcMonth := min ((g * factor10000) / 10000) 8798250 let baseQ := (sbcMonth * 2375) / 100000 "
    "let exc := sbcMonth - 1055790 let excQ := (exc * 400) / 100000 baseQ + excQ",
    "g - MxLaw.IsrTarifas.netIsrWithSubsidy g - workerImssWithFactor factor10000 g",
    "makes no predictions of legislative passage",
):
    assert definition in bl_flat, definition

bills_dir = root / "examples/bills"
BILL_IDS = ["iniciativa_aguinaldo_30_dias", "replay_dof_2024_09_15_reforma_judicial_art95", "replay_dof_2025_04_16_lopsrm_art37"]
assert sorted(p.name for p in bills_dir.iterdir()) == [f"{b}.json" for b in BILL_IDS]
bills = {b: json.loads((bills_dir / f"{b}.json").read_text("utf8")) for b in BILL_IDS}
assert all(bill["bill_id"] == b for b, bill in bills.items())
assert [bill["status"] for bill in bills.values()] == ["pending_in_congress", "historical_replay", "historical_replay"]
assert [bill["expected_min_findings"] for bill in bills.values()] == [2, 1, 1]


def lean_strings(body):
    return re.findall(r'"([^"]*)"', body)


def lean_slice(name):
    # a CorpusSlice literal: the articles of one law and the citations that arrive at them
    block = re.search(rf"^def {name} : CorpusSlice :=\n(.*?)\n\n", bl_src, re.M | re.S).group(1)
    arts = {
        key: {"fracs": lean_strings(fracs), "repealed_fracs": lean_strings(gone), "repealed": rep == "true"}
        for key, rep, fracs, gone in re.findall(
            r'key := "([^"]+)"\s+repealed := (false|true)\s+fracciones := \[(.*?)\]\s+repealedFracciones := \[(.*?)\]', block)
    }
    refs = [
        {"site": site, "key": key, "fracs": lean_strings(fracs)}
        for site, key, fracs in re.findall(r'site := "([^"]+)"\s+citedKey := "([^"]+)"\s+citedFracs := \[(.*?)\]', block)
    ]
    (law_id,) = re.findall(r'\bid := "([^"]+)"', block)
    assert block.count("key :=") == len(arts) and block.count("site :=") == len(refs) and arts and refs, name
    return {"law": law_id, "arts": arts, "refs": refs}


def broken_frac_refs(cs):
    return [
        (r["site"], r["key"], f)
        for r in cs["refs"] if r["key"] in cs["arts"]
        for f in r["fracs"]
        if f in cs["arts"][r["key"]]["repealed_fracs"] or f not in cs["arts"][r["key"]]["fracs"]
    ]


def broken_article_refs(cs):
    return [(r["site"], r["key"]) for r in cs["refs"] if r["key"] not in cs["arts"] or cs["arts"][r["key"]]["repealed"]]


def apply_bill(cs, ops):
    arts = {k: {**u, "fracs": list(u["fracs"]), "repealed_fracs": list(u["repealed_fracs"])} for k, u in cs["arts"].items()}
    refs = [dict(r) for r in cs["refs"]]
    for op in ops:
        if op[0] == "repeal_fraccion":
            _, key, frac = op
            if key in arts:
                arts[key]["fracs"] = [f for f in arts[key]["fracs"] if f != frac]
                if frac not in arts[key]["repealed_fracs"]:
                    arts[key]["repealed_fracs"].append(frac)
        else:
            assert op[0] == "replace_cited_fracs", op
            _, site, key, fracs = op
            for r in refs:
                if (r["site"], r["key"]) == (site, key):
                    r["fracs"] = list(fracs)
    return {"law": cs["law"], "arts": arts, "refs": refs}


def lint_bill(cs, ops):
    after = apply_bill(cs, ops)
    before_fracs, before_arts = broken_frac_refs(cs), broken_article_refs(cs)
    return ([x for x in broken_frac_refs(after) if x not in before_fracs], [x for x in broken_article_refs(after) if x not in before_arts])


def lean_list(items):
    return "[" + ", ".join(f'"{i}"' for i in items) + "]"


def lean_triples(rows):
    return "[" + ", ".join("(" + ", ".join(f'"{v}"' for v in row) + ")" for row in rows) + "]"


# (bill, Lean slice, Lean theorem, family of the confirmed defect in Hallazgo 1, law of the slice in the corpus)
BL_REPLAYS = [
    ("replay_dof_2024_09_15_reforma_judicial_art95", "cpeumPre20240915", "replay_dof_2024_09_15_cpeum_art95_caught", "cpeum_art79_repealed_95_ii", "cpeum"),
    ("replay_dof_2025_04_16_lopsrm_art37", "lopsrmPre20250416", "replay_dof_2025_04_16_lopsrm_art37_caught", "rlopsrm_art61_missing_lopsrm_37_iii",
     "ley-de-obras-publicas-y-servicios-relacionados-con-las-mismas"),
]
bl_replays = {}
for bill_id, slice_name, theorem, family, law_id in BL_REPLAYS:
    (op,) = bills[bill_id]["operations"]
    assert op["op"] == "repeal_fraccion" and op["law_id"] == law_id and law_id in laws, op
    cs = lean_slice(slice_name)
    assert f"let pre := {slice_name}" in bl_flat and f"theorem {theorem}" in bl_flat
    assert broken_frac_refs(cs) == [] and broken_article_refs(cs) == []
    assert "(brokenArticleRefs pre = [] ∧ brokenFracRefs pre = [])" in bl_flat
    found, found_arts = lint_bill(cs, [("repeal_fraccion", op["article_key"], op["fraccion"])])
    statement = f'(lintBill pre [.repealFraccion "{op["article_key"]}" "{op["fraccion"]}"]).newlyBrokenFracs = {lean_triples(found)}'
    assert statement in bl_flat and len(found) == bills[bill_id]["expected_min_findings"] == 1 and found_arts == [], statement
    # the citation the replay breaks is the one Hallazgo 1 confirmed in the text in force
    (defect,) = fam_groups[family]
    (site, key, frac), = found
    assert (key, frac) == (defect["cited_key"], defect["cited_fraccion"]) == (op["article_key"], op["fraccion"]), defect
    assert site.split("/")[1] == defect["unit_id"] and defect["target_law_id"] == law_id, defect
    dof_date = re.fullmatch(r"replay_dof_(\d{4})_(\d{2})_(\d{2})_\w+", bill_id).groups()
    assert defect["official_dates"][0].startswith("D.O.F. " + "-".join(dof_date)), defect
    assert slice_name.endswith("Pre" + "".join(dof_date)) and theorem.startswith("replay_dof_" + "_".join(dof_date))
    bl_replays[family] = {"cs": cs, "op": op, "found": found, "date": spanish_date("-".join(dof_date)), "defect": defect}

rp_cpeum, rp_lopsrm = (bl_replays[f] for f in ("cpeum_art79_repealed_95_ii", "rlopsrm_art61_missing_lopsrm_37_iii"))
assert (rp_cpeum["date"], rp_lopsrm["date"]) == ("15 de septiembre de 2024", "16 de abril de 2025")
assert rp_cpeum["found"] == [("cpeum/article:79", "95", "II")] and rp_cpeum["cs"]["law"] == "cpeum" == rp_cpeum["defect"]["law_id"]
assert rp_lopsrm["found"] == [("reglamento-lopsrm/article:61", "37", "III")] and rp_lopsrm["cs"]["law"] == "lopsrm"
# the regulation is a different instrument from the law the decree reformed
assert rp_lopsrm["defect"]["law_id"] == "reglamento-ley-obras-publicas-servicios-relacionados-con-mismas" != rp_lopsrm["defect"]["target_law_id"]
# the constitutional replay also proves the joint patch: art. 79 stops citing the repealed fracción
(cpeum_ref,) = rp_cpeum["cs"]["refs"]
cpeum_fix_fracs = [f for f in cpeum_ref["fracs"] if f != rp_cpeum["op"]["fraccion"]]
assert cpeum_ref["fracs"] == ["I", "II", "IV", "V", "VI"] and cpeum_fix_fracs == ["I", "IV", "V", "VI"]
assert spanish_list(cpeum_ref["fracs"]) in rp_cpeum["defect"]["citing_quote"]
cpeum_fix = lint_bill(rp_cpeum["cs"], [
    ("repeal_fraccion", "95", "II"),
    ("replace_cited_fracs", cpeum_ref["site"], cpeum_ref["key"], cpeum_fix_fracs),
])
assert cpeum_fix == ([], [])
assert (
    f'[ .repealFraccion "95" "II" , .replaceCitedFracs "{cpeum_ref["site"]}" "{cpeum_ref["key"]}" {lean_list(cpeum_fix_fracs)} ] '
    "fix.newlyBrokenFracs = [] ∧ fix.newlyBrokenArticles = [] ∧ fix.newlyIntroducedDups = [])"
) in bl_flat
BL_FIX_BROKEN = len(cpeum_fix[0]) + len(cpeum_fix[1])
assert BL_FIX_BROKEN == 0
assert "replaceCitedFracs" not in bl_flat.split("theorem replay_dof_2025_04_16_lopsrm_art37_caught")[1]
assert rp_lopsrm["cs"]["arts"]["37"]["fracs"] == ["I", "II", "III"]

# the pending bill: LFT art. 87 from 15 to 30 days, with LISR art. 93 fr. XIV and the LSS untouched
bl_modify, bl_param = bills["iniciativa_aguinaldo_30_dias"]["operations"]
assert (bl_modify["op"], bl_param["op"]) == ("modify_article", "set_parameter")
assert all((o["law_id"], o["article_key"]) == ("reforma-laboral", "87") for o in (bl_modify, bl_param))
assert "equivalente a treinta días de salario, por lo menos" in bl_modify["text"]
assert (bl_param["parameter"], bl_param["from"], bl_param["to"]) == ("aguinaldo_days", AGUI_DAYS, 30)
assert "sin reforma simultánea al art. 93 fr. XIV LISR ni a la LSS" in bills["iniciativa_aguinaldo_30_dias"]["source_note"]
BILL_DAYS = bl_param["to"]


def integration_factor(aguinaldo_days):
    # one year of service: 12 vacation days at a 25% premium are 3 days of salary
    return (365 + aguinaldo_days + 3) * 10000 // 365


bl_factor = {d: integration_factor(d) for d in (AGUI_DAYS, BILL_DAYS)}
assert has_statement(bl_flat, f"integrationFactor10000 {AGUI_DAYS} = {bl_factor[AGUI_DAYS]} ∧ integrationFactor10000 {BILL_DAYS} = {bl_factor[BILL_DAYS]}")
assert bl_factor == {15: 10493, 30: 10904} and bl_factor[AGUI_DAYS] == integration_bps
assert (smg_monthly, cap_sbc_monthly, three_uma_monthly, imss_base_rate, imss_excess_rate) == (945120, 8798250, 1055790, 2375, 400)

bill = {}
for zone, lean_wage, lean_literal, times, pct in (
    ("general", "smgGeneral2026", "aguinaldoExemptLiteralGeneral", 49, 62),
    ("zlfn", "smgZlfn2026", "aguinaldoExemptLiteralZlfn", 31, 73),
):
    wage, now, taxable_now = agui[zone]["wage"], agui[zone]["amount"], agui[zone]["taxable"]
    amount = BILL_DAYS * wage
    taxable = taxable_part(amount, agui_exempt)
    for statement in (
        f"aguinaldoForDays {AGUI_DAYS} MxLaw.AguinaldoPtu2026.{lean_wage} = {now}",
        f"MxLaw.AguinaldoPtu2026.taxablePart {now} MxLaw.AguinaldoPtu2026.aguinaldoExemptUma = {taxable_now}",
        f"aguinaldoForDays {BILL_DAYS} MxLaw.AguinaldoPtu2026.{lean_wage} = {amount}",
        f"MxLaw.AguinaldoPtu2026.taxablePart {amount} MxLaw.AguinaldoPtu2026.aguinaldoExemptUma = {taxable}",
        f"{times} * {taxable_now} < 10 * {taxable}",
        f"{pct} * {amount} < 100 * {taxable} ∧ 100 * {taxable} < {pct + 1} * {amount}",
        f"MxLaw.AguinaldoPtu2026.taxablePart (aguinaldoForDays {BILL_DAYS} MxLaw.AguinaldoPtu2026.{lean_wage}) MxLaw.AguinaldoPtu2026.{lean_literal} = 0",
    ):
        assert has_statement(bl_flat, statement), statement
    # the companion fix: with 30 minimum wages exempt, the 30-day aguinaldo leaves no taxable base
    assert amount == agui[zone]["literal"] and taxable_part(amount, agui[zone]["literal"]) == 0
    assert times * taxable_now < 10 * taxable < (times + 1) * taxable_now and pct * amount < 100 * taxable < (pct + 1) * amount
    ratio_cents = (100 * taxable + taxable_now // 2) // taxable_now
    share_now, share = ((1000 * t + a // 2) // a for t, a in ((taxable_now, now), (taxable, amount)))
    bill[zone] = {
        "now": now, "taxable_now": taxable_now, "amount": amount, "taxable": taxable,
        "times": f"{times // 10}.{times % 10}×", "ratio_cents": ratio_cents,
        "share_now": f"{share_now // 10}.{share_now % 10}%", "share": f"{share // 10}.{share % 10}%",
    }
bill_g, bill_z = bill["general"], bill["zlfn"]
assert [money(bill[z][k]) for z in ("general", "zlfn") for k in ("now", "amount", "taxable_now", "taxable")] == [
    "$4,725.60", "$9,451.20", "$1,206.30", "$5,931.90", "$6,613.05", "$13,226.10", "$3,093.75", "$9,706.80"]
assert [(bill[z]["ratio_cents"], bill[z]["times"], bill[z]["share_now"], bill[z]["share"]) for z in ("general", "zlfn")] == [
    (492, "4.9×", "25.5%", "62.8%"), (314, "3.1×", "46.8%", "73.4%")]

# every daily wage from one UMA plus a centavo leaves a taxable base under the bill
bill_floor = uma + 1
assert f"(w ≤ {bill_floor - 1} → MxLaw.AguinaldoPtu2026.taxablePart (aguinaldoForDays {BILL_DAYS} w) MxLaw.AguinaldoPtu2026.aguinaldoExemptUma = 0)" in bl_flat
assert f"({bill_floor} ≤ w → 0 < MxLaw.AguinaldoPtu2026.taxablePart (aguinaldoForDays {BILL_DAYS} w) MxLaw.AguinaldoPtu2026.aguinaldoExemptUma)" in bl_flat
assert taxable_part(BILL_DAYS * (bill_floor - 1), agui_exempt) == 0 < taxable_part(BILL_DAYS * bill_floor, agui_exempt)
assert (bill_floor, money(bill_floor)) == (11732, "$117.32") and bill_floor < agui_floor < smg


def worker_imss_factor(factor, g):
    if g <= smg_monthly:
        return 0
    sbc = min(g * factor // 10000, cap_sbc_monthly)
    return sbc * imss_base_rate // 100000 + max(sbc - three_uma_monthly, 0) * imss_excess_rate // 100000


def real_net_factor(factor, g):
    return g - isr_withheld(g) - worker_imss_factor(factor, g)


def cap_gross(factor):
    # first monthly gross whose integrated salary reaches the 25-UMA ceiling
    g = cap_sbc_monthly * 10000 // factor
    while g * factor // 10000 < cap_sbc_monthly:
        g += 1
    assert (g - 1) * factor // 10000 < cap_sbc_monthly
    return g


assert all(worker_imss_factor(bl_factor[AGUI_DAYS], g) == worker_imss(g) for g in (smg_monthly, smg_step, subsidy_limit, imss_cap_gross, 10 * cap_sbc_monthly))
bl_quota = {d: worker_imss_factor(f, smg_step) for d, f in bl_factor.items()}
bl_cliff = {d: real_net_factor(f, smg_monthly) - real_net_factor(f, smg_step) for d, f in bl_factor.items()}
bl_cap = {d: cap_gross(f) for d, f in bl_factor.items()}
for d, f in bl_factor.items():
    for statement in (
        f"workerImssWithFactor {f} {smg_step} = {bl_quota[d]}",
        f"realNetPayWithFactor {f} {smg_monthly} - realNetPayWithFactor {f} {smg_step} = {bl_cliff[d]}",
        f"({bl_cap[d] - 1} * {f} / 10000 < {cap_sbc_monthly} ∧ {bl_cap[d]} * {f} / 10000 ≥ {cap_sbc_monthly})",
    ):
        assert has_statement(bl_flat, statement), statement
bl_cap_shift = bl_cap[AGUI_DAYS] - bl_cap[BILL_DAYS]
bl_cliff_deeper = bl_cliff[BILL_DAYS] - bl_cliff[AGUI_DAYS]
assert has_statement(bl_flat, f"{bl_cap[AGUI_DAYS]} - {bl_cap[BILL_DAYS]} = {bl_cap_shift}")
assert bl_cap[AGUI_DAYS] == imss_cap_gross and bl_cliff[AGUI_DAYS] == real_net(smg_monthly) - real_net(smg_step)
assert [money(v) for v in (smg_step, bl_cliff[AGUI_DAYS], bl_cliff[BILL_DAYS], bl_cliff_deeper, bl_cap[AGUI_DAYS], bl_cap[BILL_DAYS], bl_cap_shift)] == [
    "$9,451.21", "$235.52", "$244.74", "$9.22", "$83,848.76", "$80,688.28", "$3,160.48"]
BL_FACTOR_NOW, BL_FACTOR_BILL = (f"{f // 10000}.{f % 10000:04d}" for f in (bl_factor[AGUI_DAYS], bl_factor[BILL_DAYS]))
assert (BL_FACTOR_NOW, BL_FACTOR_BILL) == ("1.0493", "1.0904")
# the withholding caveat the page repeats is the one documented in AguinaldoPtu2026.lean
assert "LISR Art. 96 ¶1 prohibits monthly ISR *withholding*" in agui_src


def bill_row(name, days, amount, taxable, share, times=None, gap=0):
    below = [[f"{money(agui_exempt)} exentos", "sage", True], [f"{money(taxable)} gravados ({share})", "rose", True]]
    below_small = [[f"{money(agui_exempt)} exentos", "sage", True], [f"{money(taxable)} gravados", "rose", True]]
    if times:
        below.append([f"{times} la base gravable actual", None, True])
        below_small.append([times, None, True])
    return {
        "title": [[name, None, True], [money(amount), None, True], [f"{days} días de salario mínimo", None, False]],
        "track": amount, "gap": gap,
        "segs": [[0, agui_exempt, "sage"], [agui_exempt, amount, "rose"]],
        "below": below, "below_small": below_small,
    }


assert bill_z["amount"] < AGUI_SCALE
linter_views = {
    "aguinaldo": {
        "tab": f"Iniciativa: aguinaldo de {BILL_DAYS} días",
        "title": f"Aguinaldo de quien gana el salario mínimo: ley actual ({AGUI_DAYS} días) e iniciativa en comisiones ({BILL_DAYS} días, sin tocar la Ley del ISR)",
        "note": (
            f"Pesos de 2026: UMA de {money(uma)} diarios y salario mínimo de {money(smg)}, o {money(smg_zlfn)} en la Zona Libre de la Frontera Norte. "
            "La iniciativa reforma el artículo 87 de la Ley Federal del Trabajo sin modificar el artículo 93, fracción XIV, de la Ley del ISR ni la "
            "Ley del Seguro Social. El cálculo no predice si se aprobará ni en qué términos."
        ),
        "callout": (
            f"<strong>El aguinaldo se duplica; la exención de {AGUI_EXEMPT_UNITS} UMA no se mueve.</strong> Con {BILL_DAYS} días, queda gravado el "
            f"{bill_g['share']} del aguinaldo de quien gana el salario mínimo general y el {bill_z['share']} en la frontera norte. Lean demuestra que "
            f"todo salario desde {money(bill_floor)} diarios, una UMA más un centavo, generaría base gravable, y que actualizar la exención a "
            f"{AGUI_EXEMPT_UNITS} salarios mínimos regresa esa base a $0 con el salario mínimo."
        ),
        "aria": (
            f"Cuatro barras. En la zona general, el aguinaldo pasa de {money(bill_g['now'])} a {money(bill_g['amount'])} y la base gravable, de "
            f"{money(bill_g['taxable_now'])} a {money(bill_g['taxable'])}. En la frontera norte, el aguinaldo pasa de {money(bill_z['now'])} a "
            f"{money(bill_z['amount'])} y la base gravable, de {money(bill_z['taxable_now'])} a {money(bill_z['taxable'])}. "
            f"En las cuatro, la parte exenta es de {money(agui_exempt)}."
        ),
        "seed": 581,
        "chart": {
            "max": AGUI_SCALE, "step": 200000,
            "mark": {
                "v": agui_exempt, "under": True,
                "text": f"Exención vigente: {AGUI_EXEMPT_UNITS} UMA, {money(agui_exempt)}",
                "small": f"{AGUI_EXEMPT_UNITS} UMA: {money(agui_exempt)}",
            },
            "rows": [
                bill_row("Zona general, ley actual", AGUI_DAYS, bill_g["now"], bill_g["taxable_now"], bill_g["share_now"]),
                bill_row("Zona general, iniciativa", BILL_DAYS, bill_g["amount"], bill_g["taxable"], bill_g["share"], bill_g["times"]),
                bill_row("Frontera norte, ley actual", AGUI_DAYS, bill_z["now"], bill_z["taxable_now"], bill_z["share_now"], gap=14),
                bill_row("Frontera norte, iniciativa", BILL_DAYS, bill_z["amount"], bill_z["taxable"], bill_z["share"], bill_z["times"]),
            ],
        },
    },
    "replays": {
        "tab": "Errores que se habrían evitado (DOF 2024 y 2025)",
        "title": "Dos reformas ya publicadas, repetidas en Lean sobre el texto anterior a cada decreto",
        "note": (
            "Cada repetición parte de un texto sin citas rotas, aplica solo la derogación que publicó el Diario Oficial de la Federación y compara "
            "las citas antes y después. El resultado está demostrado en Lean, no estimado."
        ),
        "callout": (
            f"<strong>Las dos citas siguen rotas en el texto vigente.</strong> Son parte de los {summary['confirmed_defects'] + len(orphans)} errores "
            "confirmados del Hallazgo 1. El linter las habría señalado al revisar la iniciativa, antes de la votación y de la publicación."
        ),
    },
}
LINTER_DEFAULT = "aguinaldo"
assert rp_cpeum["date"].endswith("2024") and rp_lopsrm["date"].endswith("2025")

linter_cards = [
    {
        "tag": "Reforma judicial", "pill": f"DOF del {rp_cpeum['date']}",
        "headline": "Derogar la fracción II del artículo 95 constitucional habría encendido una alerta en el artículo 79",
        "body": (
            "El artículo 79 exige a quien encabece la Auditoría Superior de la Federación cumplir cinco fracciones del artículo 95. "
            "El decreto derogó una de ellas y no tocó el artículo que la cita."
        ),
        "steps": [
            ("stone", "Parche del decreto", "Se deroga la fracción II del artículo 95."),
            ("rose", "Alerta del linter: 1 cita rota", "El artículo 79 sigue citando la fracción II del artículo 95."),
            ("sage", f"Con parche conjunto: {BL_FIX_BROKEN} citas rotas",
             f"Si el artículo 79 cita solo las fracciones {spanish_list(cpeum_fix_fracs)}, la revisión queda limpia."),
        ],
        "quote": rp_cpeum["defect"]["citing_quote"],
        "where": "Constitución Política de los Estados Unidos Mexicanos, artículos 79 y 95",
        "scope": "Misma norma",
    },
    {
        "tag": "Reforma de obras públicas", "pill": f"DOF del {rp_lopsrm['date']}",
        "headline": "Eliminar la fracción III del artículo 37 de la ley habría encendido una alerta en su reglamento",
        "body": (
            "El artículo 61 del Reglamento de la Ley de Obras Públicas remite a la fracción III del artículo 37 de la ley. "
            "El decreto reformó la ley; el reglamento, que es otro instrumento, quedó igual."
        ),
        "steps": [
            ("stone", "Parche del decreto", "Se elimina la fracción III del artículo 37 de la ley."),
            ("rose", "Alerta del linter: 1 cita rota", "El artículo 61 del reglamento sigue citando la fracción III del artículo 37."),
            ("ochre", "Daño colateral entre ley y reglamento", "La cita rota está fuera de la ley reformada: solo aparece al revisar el corpus completo."),
        ],
        "quote": rp_lopsrm["defect"]["citing_quote"],
        "where": "Ley de Obras Públicas y Servicios Relacionados con las Mismas, artículo 37; su reglamento, artículo 61",
        "scope": "Ley y reglamento",
    },
]
assert rp_lopsrm["defect"]["citing_quote"].startswith("fracción III del artículo 37 de la Ley")
assert laws["ley-de-obras-publicas-y-servicios-relacionados-con-las-mismas"]["title"].startswith("Ley de Obras Públicas y Servicios Relacionados con las Mismas")

# ---------------------------------------------------------------------------------------------
# Apartado especial, bloque E: full reading of the Constitution. reviews/cpeum_rules.jsonl holds the
# typed rules (one per line, each with its quote), reviews/cpeum_audit.json the findings that survived
# a second reading, and MxLaw/CpeumAuditoria.lean the kernel-checked arithmetic. The three files must
# agree on every count shown.
# ---------------------------------------------------------------------------------------------

cpeum_src = (root / "MxLaw/CpeumAuditoria.lean").read_text("utf8")
cpeum_audit = json.loads((root / "reviews/cpeum_audit.json").read_text("utf8"))
cpeum_rule_lines = (root / "reviews/cpeum_rules.jsonl").read_text("utf8").splitlines()
cpeum_rules = [json.loads(line) for line in cpeum_rule_lines]


def cpeum_nat(name):
    return int(re.search(rf"^def {name} : Nat := (\d+)\b", cpeum_src, re.M).group(1))


def cpeum_list(name):
    return re.search(rf"^def {name} : List \w+ := \[([^\]]*)\]$", cpeum_src, re.M).group(1)


def article_number(article_id):
    return int(re.fullmatch(r"article:(\d+)o?", article_id).group(1))


CPEUM_ARTICLES = cpeum_audit["constitution_articles_total"]
CPEUM_RULES = cpeum_audit["typed_rules_total"]
CPEUM_FINDINGS = cpeum_audit["verified_findings_total"]
CPEUM_CANDIDATES = cpeum_audit["pass1_candidates_total"]
CPEUM_CHARS = cpeum_audit["constitution_chars"]
cpeum_sic = cpeum_audit["official_sic_typos"]
CPEUM_SIC, CPEUM_SIC_ARTICLES = cpeum_sic["occurrences_total"], cpeum_sic["articles_count"]
assert CPEUM_ARTICLES == cpeum_audit["constitution_articles_covered"] == 136
assert (CPEUM_RULES, CPEUM_FINDINGS, CPEUM_CANDIDATES, CPEUM_CHARS) == (499, 14, 91, 490953)
assert (CPEUM_SIC, CPEUM_SIC_ARTICLES) == (16, 12) and len(set(cpeum_sic["article_ids"])) == CPEUM_SIC_ARTICLES
assert tuple(cpeum_nat(n) for n in (
    "cpeumArticleCount", "cpeumTypedRulesCount", "cpeumVerifiedFindingsCount", "cpeumSicArticlesCount", "cpeumSicOccurrencesCount",
)) == (CPEUM_ARTICLES, CPEUM_RULES, CPEUM_FINDINGS, CPEUM_SIC_ARTICLES, CPEUM_SIC)
assert "def cpeumArticleNumbers : List Nat := List.range' 1 136" in cpeum_src and f"{CPEUM_CHARS:,} characters" in cpeum_src
assert laws["cpeum"]["title"] == "Constitución Política de los Estados Unidos Mexicanos"

# the rules: one JSON object per line, every article present, every rule with its quote
assert len(cpeum_rule_lines) == len(cpeum_rules) == CPEUM_RULES and all(cpeum_rule_lines)
cpeum_rule_articles = {r["article_id"] for r in cpeum_rules}
assert len(cpeum_rule_articles) == CPEUM_ARTICLES
assert sorted(article_number(a) for a in cpeum_rule_articles) == list(range(1, CPEUM_ARTICLES + 1))
assert all(r["quote"].strip() and r["rule_summary_es"].strip() and r["sub_unit"].strip() for r in cpeum_rules)
assert dict(Counter(r["kind"] for r in cpeum_rules)) == cpeum_audit["typed_rules_by_kind"]
assert sum(cpeum_audit["typed_rules_by_kind"].values()) == CPEUM_RULES
assert {article_number(a) for a in cpeum_sic["article_ids"]} <= set(range(1, CPEUM_ARTICLES + 1))

CPEUM_THEOREMS = [
    "cpeum_complete_coverage_136", "scjn_presidency_art94_vs_art97_contradiction", "tdj_art100_pigeonhole_recusal_impossible",
    "art127_iii_exception_vacuous_above_half_president", "art74_iv_transition_budget_zero_days", "art3_vi_paragraph_off_by_one",
    "art72_and_art123b_duplicate_labels", "constitutional_quorums_and_amendment_bounds",
]
assert re.findall(r"^theorem (\w+)", cpeum_src, re.M) == CPEUM_THEOREMS
assert not re.findall(r"^import ", cpeum_src, re.M)

cpeum_findings = cpeum_audit["findings"]
CPEUM_GROUPS = {
    # group in the audit file: (filter key, tag on the card, filter pill)
    "logical_or_mathematical": ("logic", "Contradicción lógica", "Contradicciones lógicas"),
    "broken_or_misnumbered": ("cites", "Cita o numeración", "Citas y numeración"),
    "residual_abolished": ("extinct", "Institución extinta", "Instituciones extintas"),
}
assert [(f["id"], f["group"], f["proved_in_lean"]) for f in cpeum_findings] == [
    ("cpeum_art94_vs_art97_scjn_presidency", "logical_or_mathematical", "scjn_presidency_art94_vs_art97_contradiction"),
    ("cpeum_art100_tdj_pigeonhole", "logical_or_mathematical", "tdj_art100_pigeonhole_recusal_impossible"),
    ("cpeum_art127_iii_vacuous_exception", "logical_or_mathematical", "art127_iii_exception_vacuous_above_half_president"),
    ("cpeum_art74_iv_budget_zero_days", "logical_or_mathematical", "art74_iv_transition_budget_zero_days"),
    ("cpeum_art3_vi_missing_para_12", "broken_or_misnumbered", "art3_vi_paragraph_off_by_one"),
    ("cpeum_art79_repealed_95_ii", "broken_or_misnumbered", None),
    ("cpeum_art122_repealed_95_ii", "broken_or_misnumbered", None),
    ("cpeum_art27_viii_c_wrong_subdivision", "broken_or_misnumbered", None),
    ("cpeum_art72_duplicate_inciso_i", "broken_or_misnumbered", "art72_and_art123b_duplicate_labels"),
    ("cpeum_art123b_duplicate_fraccion_xi", "broken_or_misnumbered", "art72_and_art123b_duplicate_labels"),
    ("cpeum_distrito_federal_and_aldf", "residual_abolished", None),
    ("cpeum_art38_ii_auto_formal_prision", "residual_abolished", None),
    ("cpeum_art108_consejos_judicatura_locales", "residual_abolished", None),
    ("cpeum_art89_xvi_vs_art102a_fgr", "residual_abolished", None),
]
assert len(cpeum_findings) == CPEUM_FINDINGS
cpeum_group_counts = dict(Counter(f["group"] for f in cpeum_findings))
assert cpeum_group_counts == cpeum_audit["verified_findings_by_group"]
assert cpeum_group_counts == {"logical_or_mathematical": 4, "broken_or_misnumbered": 6, "residual_abolished": 4}
CPEUM_LOGIC = cpeum_group_counts["logical_or_mathematical"]
CPEUM_TEXTUAL = CPEUM_FINDINGS - CPEUM_LOGIC
assert CPEUM_TEXTUAL == 10
for f in cpeum_findings:
    assert f["quotes"] and f["title_es"].strip() and f["summary_es"].strip() and f["severity"] in ("high", "medium"), f["id"]
    assert all(q["article_id"] in f["articles"] and q["quote"].strip() for q in f["quotes"]), f["id"]
    assert all(a in cpeum_rule_articles for a in f["articles"]), f["id"]
cf = {f["id"].removeprefix("cpeum_"): f for f in cpeum_findings}


def cpeum_quotes(key):
    return [q["quote"] for q in cf[key]["quotes"]]


# 1. arts. 94 and 97: the two rules as Lean states them
scjn = {a: re.search(rf"^def art{a}Rule : ScjnPresidencyRule := ⟨(\d+), \.(\w+)⟩$", cpeum_src, re.M).groups() for a in (94, 97)}
assert scjn == {94: ("2", "rotaryByPopularVote"), 97: ("4", "electedByPleno")}, scjn
SCJN_YEARS = {a: int(v[0]) for a, v in scjn.items()}
assert cf["art94_vs_art97_scjn_presidency"]["articles"] == ["article:94", "article:97"]
q94, q97 = cpeum_quotes("art94_vs_art97_scjn_presidency")
assert "se renovará cada dos años de manera rotatoria" in q94 and q97.startswith("Cada cuatro años, el Pleno elegirá")
assert "reformed DOF 2024-09-15" in cpeum_src
CPEUM_REFORM_DATE = spanish_date("2024-09-15")
assert CPEUM_REFORM_DATE == rp_cpeum["date"]

# 2. art. 100: five seats, three of them in the first-instance commission, four votes on appeal
tdj_pleno, tdj_commission, tdj_quorum = (cpeum_nat(n) for n in ("tdjPlenoSize", "tdjFirstInstanceCommission", "tdjAppealQuorum"))
assert "def tdjNonCommissionSeats : Nat := tdjPlenoSize - tdjFirstInstanceCommission" in cpeum_src
tdj_others = tdj_pleno - tdj_commission
tdj_repeat = tdj_quorum - tdj_others
assert (tdj_pleno, tdj_commission, tdj_quorum, tdj_others, tdj_repeat) == (5, 3, 4, 2, 2)
assert "tdjNonCommissionSeats = 2 ∧" in cpeum_src and "2 ≤ fromCommission) := by" in cpeum_src
# every way of gathering the quorum, counted here as Lean proves it for all of them
assert min(c for c in range(tdj_commission + 1) for o in range(tdj_others + 1) if c + o >= tdj_quorum) == tdj_repeat
q100 = cpeum_quotes("art100_tdj_pigeonhole")
assert "cinco personas" in q100[0] and "tres de sus integrantes" in q100[1] and "mayoría de cuatro votos" in q100[2]

# 3. art. 127 fr. III: the exception is empty from half of the President's pay upward
assert "def art127ExceptionValid (presidentPay superiorPay subordinatePay : Nat) : Prop :=\n  superiorPay < subordinatePay ∧ subordinatePay ≤ presidentPay / 2" in cpeum_src
assert "(∀ P sup sub : Nat, P / 2 ≤ sup → ¬ art127ExceptionValid P sup sub) ∧" in cpeum_src
assert "(∀ P sup : Nat, sup + 1 ≤ P / 2 → ∃ sub : Nat, art127ExceptionValid P sup sub) := by" in cpeum_src
assert "la mitad de la remuneración establecida para la persona titular del Ejecutivo Federal" in cpeum_quotes("art127_iii_vacuous_exception")[1]
A127_CAP_PCT = 50
assert all(
    any(sup < sub <= 100 // 2 for sub in range(101)) == (sup < A127_CAP_PCT) for sup in range(101)
)

# 4. arts. 74 fr. IV and 83: days between the Executive's deadline and the Chamber's
budget_days = {n: cpeum_nat(n) for n in ("regularSubmitDay", "transitionSubmitDay", "deputiesApproveDay")}
sep8, nov15 = datetime.date(2025, 9, 8), datetime.date(2025, 11, 15)
assert budget_days == {"regularSubmitDay": sep8.timetuple().tm_yday, "transitionSubmitDay": nov15.timetuple().tm_yday, "deputiesApproveDay": nov15.timetuple().tm_yday}
BUDGET_REGULAR = budget_days["deputiesApproveDay"] - budget_days["regularSubmitDay"]
BUDGET_TRANSITION = budget_days["deputiesApproveDay"] - budget_days["transitionSubmitDay"]
assert (BUDGET_REGULAR, BUDGET_TRANSITION) == ((nov15 - sep8).days, 0) == (68, 0)
assert f"budgetReviewWindowDays regularSubmitDay deputiesApproveDay = {BUDGET_REGULAR} ∧" in cpeum_src
assert f"budgetReviewWindowDays transitionSubmitDay deputiesApproveDay = {BUDGET_TRANSITION} := by" in cpeum_src
assert all("a más tardar el día 15 del mes de noviembre" in q for q in cpeum_quotes("art74_iv_budget_zero_days"))
assert "8 de septiembre" in cf["art74_iv_budget_zero_days"]["summary_es"] and cf["art74_iv_budget_zero_days"]["articles"] == ["article:74", "article:83"]

# 5 to 10: broken citations and duplicated labels
assert cpeum_nat("art3ParagraphsBeforeFrI") == 11
assert (cpeum_list("art3CitedPlanParagraphs"), cpeum_list("art3ActualPlanParagraphs")) == ("11, 12", "10, 11")
assert "los párrafos décimo primero y décimo segundo" in cpeum_quotes("art3_vi_missing_para_12")[0]
assert cpeum_quotes("art79_repealed_95_ii") == ["las fracciones I, II, IV, V y VI del artículo 95 de esta Constitución"]
assert cpeum_quotes("art79_repealed_95_ii")[0] in rp_cpeum["defect"]["citing_quote"]
q122 = cpeum_quotes("art122_repealed_95_ii")
assert "las fracciones I a V del artículo 95" in q122[0] and "Procurador General de Justicia" in q122[1] and "día de la designación" in q122[1]
assert "la fracción anterior" in cpeum_quotes("art27_viii_c_wrong_subdivision")[0] and "1 de diciembre de 1876" in cf["art27_viii_c_wrong_subdivision"]["summary_es"]
art72_labels = re.findall(r'"(\w+)"', cpeum_list("art72Incisos"))
art123b_labels = re.findall(r'"(\w+)"', cpeum_list("art123BFracciones"))
assert art72_labels == list("ABCDEFGHI") + ["I"] and art72_labels.count("I") == 2 and "J" not in art72_labels
assert art123b_labels[7:11] == ["VIII", "XI", "X", "XI"] and art123b_labels.count("XI") == 2 and "IX" not in art123b_labels
assert cpeum_quotes("art72_duplicate_inciso_i")[0].startswith("I (SIC).-") and cpeum_quotes("art123b_duplicate_fraccion_xi")[0].startswith("XI (SIC).-")
assert {"article:72", "article:123"} <= set(cpeum_sic["article_ids"])

# 11 to 14: abolished institutions the text still names
df = cf["distrito_federal_and_aldf"]
assert df["articles"] == ["article:26", "article:73", "article:79", "article:109"] and "7 menciones" in df["summary_es"]
assert all("Distrito Federal" in q for q in cpeum_quotes("distrito_federal_and_aldf"))
assert cpeum_quotes("distrito_federal_and_aldf")[0].startswith("Asamblea Legislativa del Distrito Federal") and df["quotes"][0]["article_id"] == "article:73"
assert "auto de formal prisión" in cpeum_quotes("art38_ii_auto_formal_prision")[0]
assert "Consejos de las Judicaturas Locales" in cpeum_quotes("art108_consejos_judicatura_locales")[0]
assert "con aprobación de la Comisión Permanente" in cpeum_quotes("art89_xvi_vs_art102a_fgr")[0] and "dos terceras partes del Senado" in cf["art89_xvi_vs_art102a_fgr"]["summary_es"]


# quorums and majorities, recomputed here with the three functions of the Lean module
def strict_majority(n):
    return n // 2 + 1


def two_thirds_ceil(k):
    return (2 * k + 2) // 3


def pct33_ceil(n):
    return (33 * n + 99) // 100


for body in ("strictMajority (n : Nat) : Nat := n / 2 + 1", "twoThirdsCeil (k : Nat) : Nat := (2 * k + 2) / 3", "thirtyThreePctCeil (n : Nat) : Nat := (33 * n + 99) / 100"):
    assert f"def {body}" in cpeum_src, body
deputies, senators, ministros, legislatures = (cpeum_nat(n) for n in ("deputiesTotal", "senatorsTotal", "scjnMinistrosTotal", "stateLegislaturesTotal"))
assert (deputies, senators, ministros, legislatures) == (chamber, 128, 9, 32)
quorum = {
    "dip": strict_majority(deputies), "sen": strict_majority(senators),
    "ai_dip": pct33_ceil(deputies), "ai_sen": pct33_ceil(senators),
    "scjn": two_thirds_ceil(ministros), "states": strict_majority(legislatures),
}
quorum["amend_min"], quorum["amend_max"] = two_thirds_ceil(quorum["dip"]), two_thirds_ceil(deputies)
assert quorum == {"dip": 251, "sen": 65, "ai_dip": 165, "ai_sen": 43, "scjn": 6, "states": 17, "amend_min": 168, "amend_max": 334}
assert quorum["amend_max"] == two_thirds
for statement in (
    f"strictMajority deputiesTotal = {quorum['dip']}", f"strictMajority senatorsTotal = {quorum['sen']}",
    f"thirtyThreePctCeil deputiesTotal = {quorum['ai_dip']}", f"thirtyThreePctCeil senatorsTotal = {quorum['ai_sen']}",
    f"twoThirdsCeil scjnMinistrosTotal = {quorum['scjn']}", f"strictMajority stateLegislaturesTotal = {quorum['states']}",
    f"twoThirdsCeil {quorum['dip']} = {quorum['amend_min']}", f"twoThirdsCeil {deputies} = {quorum['amend_max']}",
):
    assert has_statement(cpeum_src, statement), statement
assert 3 * quorum["amend_min"] >= 2 * quorum["dip"] > 3 * (quorum["amend_min"] - 1)


def article_label(article_ids):
    names = [a.removeprefix("article:") for a in article_ids]
    return ("Art. " if len(names) == 1 else "Arts. ") + (names[0] if len(names) == 1 else spanish_list(names))


# on the page the textual findings come first: the four logical ones already open the block as figures
CPEUM_CARD_ORDER = ["broken_or_misnumbered", "residual_abolished", "logical_or_mathematical"]
cpeum_cards = [
    {
        "group": CPEUM_GROUPS[f["group"]][0],
        "tag": CPEUM_GROUPS[f["group"]][1],
        "pill": article_label(f["articles"]),
        "proved": f["proved_in_lean"] is not None,
        "headline": f["title_es"],
        "body": f["summary_es"],
        "quotes": [(article_label([q["article_id"]]), q["quote"]) for q in f["quotes"]],
        "where": "Constitución, " + article_label(f["articles"]).replace("Arts.", "artículos").replace("Art.", "artículo"),
    }
    for group in CPEUM_CARD_ORDER
    for f in cpeum_findings
    if f["group"] == group
]
assert len(cpeum_cards) == CPEUM_FINDINGS and sum(c["proved"] for c in cpeum_cards) == 7
assert all(c["proved"] for c in cpeum_cards if c["group"] == "logic")
CPEUM_DEFAULT = "all"

# ---------------------------------------------------------------------------------------------
# Hallazgo 9: employer quotas for cesantía en edad avanzada y vejez (LSS art. 168, 2023-2030 ramp) and
# the cap on personal deductions (LISR art. 151). MxLaw/PensionesLss2030.lean holds the inputs, the
# tariff and six theorems; the functions below repeat its definitions, and every amount on the page
# must appear in a theorem statement.
# ---------------------------------------------------------------------------------------------

REPO_URL = "https://github.com/CoyStan/lean-mexican-law"
pen_src = (root / "MxLaw/PensionesLss2030.lean").read_text("utf8")


def pen_nat(name):
    return int(re.search(rf"^def {name} : (?:Centavos|Nat) := (\d+)\b", pen_src, re.M).group(1))


PEN_THEOREMS = [
    "lss168_dead_bands_general_2026", "lss168_dead_bands_zlfn_2026", "lss168_smg_employer_cliff_2026_and_2030",
    "lss168_4_uma_cliff_2026_and_2030", "lss168_rates_strictly_increasing_across_bands",
    "lisr151_deduction_cap_crossover_and_erosion",
]
assert re.findall(r"^theorem (\w+)", pen_src, re.M) == PEN_THEOREMS
assert not re.findall(r"^import ", pen_src, re.M)
pen_uma, pen_uma_year, pen_smg, pen_smg_zlfn, pen_factor = (
    pen_nat(n) for n in ("umaDaily2026", "umaAnnual2026", "smgGeneral2026", "smgZlfn2026", "factorYr1"))
# the same official inputs as the IMSS and aguinaldo modules
assert (pen_uma, pen_smg, pen_smg_zlfn, pen_factor) == (uma, smg, smg_zlfn, integration_bps) == (11731, 31504, 44087, 10493)
assert pen_uma_year == 4279464
for body in (
    "def umaMultiple (multPct : Nat) : Centavos := (umaDaily2026 * multPct) / 100",
    "def employerCeav30 (yr : CeavYear) (isExactMinWage : Bool) (sbcDaily : Centavos) : Centavos :=\n"
    "  (30 * sbcDaily * bandRate100k yr (ceavBand isExactMinWage sbcDaily)) / 100000",
    "def integratedSbc (dailyWage : Centavos) : Centavos :=\n  (dailyWage * factorYr1) / 10000",
    "def sbcGen0 : Centavos := integratedSbc smgGeneral2026",
    "def sbcGen1 : Centavos := integratedSbc (smgGeneral2026 + 1)",
    "def sbcZlfn0 : Centavos := integratedSbc smgZlfn2026",
    "def sbcZlfn1 : Centavos := integratedSbc (smgZlfn2026 + 1)",
    "def lisr151UmaCap : Centavos := 5 * umaAnnual2026",
    "def lisr151Smg365Cap : Centavos := 5 * 365 * smgGeneral2026",
    "def lisr151MaxDeduction (annualIncome : Centavos) : Centavos :=\n  min lisr151UmaCap ((15 * annualIncome) / 100)",
    "  if isExactMinWage then 0\n  else if sbcDaily ≤ umaMultiple 150 then 1",
    "  else if sbcDaily ≤ umaMultiple 400 then 6\n  else 7",
):
    assert body in pen_src, body
assert "DOF `2020-12-16`" in pen_src
PEN_REFORM_DATE = spanish_date("2020-12-16")

# rates per 100,000 of the eight rows of art. 168, fr. II, a), for 2026 and 2030
pen_rate_rows = re.findall(r"^  \| \.y2026, (\d|_) => (\d+)\s+\| \.y2030, (\d|_) => (\d+)\s+-- (.+)$", pen_src, re.M)
assert [(a, c) for a, _, c, _, _ in pen_rate_rows] == [(str(i), str(i)) for i in range(7)] + [("_", "_")]
assert [row[4] for row in pen_rate_rows] == [
    "1.00 SM", "1.01 SM a 1.50 UMA", "1.51 a 2.00 UMA", "2.01 a 2.50 UMA", "2.51 a 3.00 UMA", "3.01 a 3.50 UMA",
    "3.51 a 4.00 UMA", "4.01 UMA en adelante"]
PEN_YEARS = [2026, 2030]
PEN_RATES = {2026: [int(row[1]) for row in pen_rate_rows], 2030: [int(row[3]) for row in pen_rate_rows]}
assert PEN_RATES == {
    2026: [3150, 3676, 4851, 5556, 6026, 6361, 6613, 7513],
    2030: [3150, 4202, 6552, 7962, 8902, 9573, 10077, 11875],
}
PEN_BAND_NAMES = [
    "Salario mínimo", "1.01 SM–1.50 UMA", "1.51–2.00 UMA", "2.01–2.50 UMA", "2.51–3.00 UMA", "3.01–3.50 UMA",
    "3.51–4.00 UMA", "4.01+ UMA"]
# theorem 5, recomputed: rates rise with the band, and with the year in every band but the first
for year in PEN_YEARS:
    assert all(a < b for a, b in zip(PEN_RATES[year], PEN_RATES[year][1:])), year
assert PEN_RATES[2026][0] == PEN_RATES[2030][0] and all(a < b for a, b in zip(PEN_RATES[2026][1:], PEN_RATES[2030][1:]))

pen_steps = [(int(m), int(b)) for m, b in re.findall(r"sbcDaily ≤ umaMultiple (\d+) then (\d+)", pen_src)]
assert pen_steps == [(150, 1), (200, 2), (250, 3), (300, 4), (350, 5), (400, 6)]
PEN_MULTIPLES = [m for m, _ in pen_steps]
PEN_BOUNDS = [pen_uma * m // 100 for m in PEN_MULTIPLES]
assert PEN_BOUNDS == [17596, 23462, 29327, 35193, 41058, 46924]


def ceav_band(exact_min_wage, sbc):
    if exact_min_wage:
        return 0
    for band, bound in enumerate(PEN_BOUNDS, start=1):
        if sbc <= bound:
            return band
    return 7


def employer_ceav30(year, exact_min_wage, sbc):
    return 30 * sbc * PEN_RATES[year][ceav_band(exact_min_wage, sbc)] // 100000


def integrated_sbc(daily_wage):
    return daily_wage * pen_factor // 10000


def rate_pct(per_100k):
    return f"{per_100k // 1000}.{per_100k % 1000:03d}%"


def times_ratio(a, b):
    hundredths = (100 * a + b // 2) // b
    return f"{hundredths // 100}.{hundredths % 100:02d}"


def uma_label(multiple):
    return f"{multiple // 100}.{multiple % 100:02d} UMA"


# zone: (name on the switch, name in a sentence, daily minimum wage, suffix of the Lean names)
PEN_ZONES = {
    "general": ("Zona General", "zona general", "general", pen_smg, "smgGeneral2026", "Gen"),
    "zlfn": ("Frontera ZLFN", "frontera norte", "de la frontera norte", pen_smg_zlfn, "smgZlfn2026", "Zlfn"),
}
pen_zone = {}
for key, (switch, place, wage_name, wage, lean_wage, lean_sbc) in PEN_ZONES.items():
    sbc0, sbc1 = integrated_sbc(wage), integrated_sbc(wage + 1)
    land = ceav_band(False, sbc1)
    # theorems 1 and 2: from the minimum wage up, no salary lands below this band
    floor_band = ceav_band(False, wage)
    assert has_statement(pen_src, f"∀ sbc : Nat, {lean_wage} ≤ sbc → {floor_band} ≤ ceavBand false sbc"), key
    assert all(ceav_band(False, s) >= floor_band for s in range(wage, PEN_BOUNDS[-1] + 2)), key
    dead = list(range(1, floor_band))
    top_dead = PEN_MULTIPLES[floor_band - 2]
    assert PEN_BOUNDS[floor_band - 2] < wage <= PEN_BOUNDS[floor_band - 1], key
    assert has_statement(pen_src, f"sbc{lean_sbc}0 = {sbc0} ∧ sbc{lean_sbc}1 = {sbc1} ∧ ceavBand false sbc{lean_sbc}1 = {land}"), key
    assert sbc1 == sbc0 + 1 and land >= floor_band, key
    cost0, cost1, jump = {}, {}, {}
    for year in PEN_YEARS:
        cost0[year] = employer_ceav30(year, True, sbc0)
        cost1[year] = employer_ceav30(year, False, sbc1)
        jump[year] = cost1[year] - cost0[year]
        for statement in (
            f"employerCeav30 .y{year} true sbc{lean_sbc}0 = {cost0[year]}",
            f"employerCeav30 .y{year} false sbc{lean_sbc}1 = {cost1[year]}",
            f"employerCeav30 .y{year} false sbc{lean_sbc}1 - employerCeav30 .y{year} true sbc{lean_sbc}0 = {jump[year]}",
        ):
            assert has_statement(pen_src, statement), statement
    pen_zone[key] = {
        "switch": switch, "place": place, "wage_name": wage_name, "wage": wage, "wage_101": wage * 101 // 100,
        "sbc0": sbc0, "sbc1": sbc1, "land": land, "dead": dead, "top_dead": top_dead,
        "cost0": cost0, "cost1": cost1, "jump": jump,
    }
pz_g, pz_z = pen_zone["general"], pen_zone["zlfn"]
assert (pz_g["sbc0"], pz_g["land"], pz_g["dead"], pz_g["top_dead"]) == (33057, 4, [1, 2, 3], 250)
assert (pz_z["sbc0"], pz_z["land"], pz_z["dead"], pz_z["top_dead"]) == (46260, 6, [1, 2, 3, 4, 5], 350)
assert [money(v) for v in (pz_g["cost0"][2026], pz_g["cost1"][2026], pz_g["jump"][2026], pz_g["cost1"][2030], pz_g["jump"][2030])] == [
    "$312.38", "$597.62", "$285.24", "$882.84", "$570.46"]
assert [money(v) for v in (pz_z["cost0"][2026], pz_z["cost1"][2026], pz_z["jump"][2026], pz_z["cost1"][2030], pz_z["jump"][2030])] == [
    "$437.15", "$917.77", "$480.62", "$1,398.51", "$961.36"]
assert pz_g["cost0"][2026] == pz_g["cost0"][2030] and pz_z["cost0"][2026] == pz_z["cost0"][2030]
assert [times_ratio(z["cost1"][2030], z["cost0"][2030]) for z in (pz_g, pz_z)] == ["2.83", "3.20"]
# row 2 runs from 1.01 minimum wages down to 1.50 UMA: an empty interval in both zones
assert "umaMultiple 150 < (smgGeneral2026 * 101) / 100 ∧" in pen_src
assert "(∀ sbc : Nat, ¬ ((smgGeneral2026 * 101) / 100 ≤ sbc ∧ sbc ≤ umaMultiple 150)) ∧" in pen_src
assert all(PEN_BOUNDS[0] < z["wage_101"] for z in pen_zone.values())
assert [money(v) for v in (pz_g["wage_101"], PEN_BOUNDS[0], PEN_BOUNDS[2], PEN_BOUNDS[4])] == ["$318.19", "$175.96", "$293.27", "$410.58"]

# theorem 4: one centavo above 4.00 UMA, in either zone
pen_4uma = PEN_BOUNDS[-1]
assert has_statement(pen_src, f"umaMultiple 400 = {pen_4uma} ∧ ceavBand false {pen_4uma} = 6 ∧ ceavBand false {pen_4uma + 1} = 7")
pen_uma_cliff = {}
for year in PEN_YEARS:
    below, above = employer_ceav30(year, False, pen_4uma), employer_ceav30(year, False, pen_4uma + 1)
    for statement in (
        f"employerCeav30 .y{year} false {pen_4uma} = {below}",
        f"employerCeav30 .y{year} false {pen_4uma + 1} = {above}",
        f"employerCeav30 .y{year} false {pen_4uma + 1} - employerCeav30 .y{year} false {pen_4uma} = {above - below}",
    ):
        assert has_statement(pen_src, statement), statement
    pen_uma_cliff[year] = {"below": below, "above": above, "jump": above - below}
assert [money(pen_uma_cliff[y]["jump"]) for y in PEN_YEARS] == ["$126.72", "$253.15"]

# theorem 6: the cap of LISR art. 151, last paragraph
lisr_cap, lisr_smg_cap, lisr_cross = 5 * pen_uma_year, 5 * 365 * pen_smg, pen_nat("lisr151CrossoverIncome")
lisr_erosion = lisr_smg_cap - lisr_cap
for statement in (
    f"lisr151UmaCap = {lisr_cap}", f"lisr151Smg365Cap = {lisr_smg_cap}", f"lisr151Smg365Cap - lisr151UmaCap = {lisr_erosion}",
):
    assert has_statement(pen_src, statement), statement
assert "(∀ y : Centavos, y ≤ lisr151CrossoverIncome → lisr151MaxDeduction y = (15 * y) / 100) ∧" in pen_src
assert "(∀ y : Centavos, lisr151CrossoverIncome ≤ y → lisr151MaxDeduction y = lisr151UmaCap) := by" in pen_src
assert 15 * lisr_cross == 100 * lisr_cap and lisr_cross % 12 == 0
assert [money(v) for v in (lisr_cap, lisr_smg_cap, lisr_erosion, lisr_cross, lisr_cross // 12)] == [
    "$213,973.20", "$574,948.00", "$360,974.80", "$1,426,488.00", "$118,874.00"]


def lisr_max_deduction(income):
    return min(lisr_cap, 15 * income // 100)


def lisr_max_with_smg(income):
    # the same rule with the cap of five yearly minimum wages that Lean states as lisr151Smg365Cap
    return min(lisr_smg_cap, 15 * income // 100)


# chart windows, in centavos: daily salary base against the 30-day quota, yearly income against the cap
PEN_X0, PEN_X1, PEN_Y1, PEN_YSTEP = 12000, 52000, 220000, 50000
assert PEN_X0 < PEN_BOUNDS[0] and PEN_BOUNDS[-1] < PEN_X1
assert max(30 * PEN_X1 * PEN_RATES[y][7] // 100000 for y in PEN_YEARS) < PEN_Y1
LISR_X0, LISR_X1, LISR_XSTEP, LISR_Y1, LISR_YSTEP = 20000000, 220000000, 40000000, 60000000, 10000000
assert LISR_X0 < lisr_cross < LISR_X1 and lisr_cap < lisr_smg_cap < LISR_Y1 and 15 * LISR_X1 // 100 < lisr_smg_cap
LISR_PICKS = [(60000000, "$600k"), (100000000, "$1,000k"), (lisr_cross, "$1,426,488"), (200000000, "$2,000k")]
assert all(LISR_X0 <= income <= LISR_X1 and income % 100 == 0 for income, _ in LISR_PICKS)
assert [pill for _, pill in LISR_PICKS] == [
    f"${income // 10**5:,}k" if income != lisr_cross else pesos(income) for income, _ in LISR_PICKS]
lisr_picks = {}
for income, pill in LISR_PICKS:
    current, with_smg = lisr_max_deduction(income), lisr_max_with_smg(income)
    gap = with_smg - current
    lisr_picks[str(income // 100)] = {
        "pill": pill, "g": income, "max": current, "alt": with_smg,
        "income": money(income), "pct": money(15 * income // 100), "cap": money(current),
        "cap_u": "aplica el 15% del ingreso" if income < lisr_cross else (
            "el 15% y las cinco UMA coinciden" if income == lisr_cross else "aplica el tope de cinco UMA anuales"),
        "smg": money(with_smg),
        "smg_u": f"−{money(gap)} con el tope en UMA" if gap else "sin diferencia a este ingreso",
    }
assert [(p["cap"], p["smg"]) for p in lisr_picks.values()] == [
    ("$90,000.00", "$90,000.00"), ("$150,000.00", "$150,000.00"), ("$213,973.20", "$213,973.20"), ("$213,973.20", "$300,000.00")]
LISR_DEFAULT_PICK = str(lisr_cross // 100)

pen_cells = {}
for year in PEN_YEARS:
    for key, z in pen_zone.items():
        land_no, rate0, rate1 = z["land"] + 1, PEN_RATES[year][0], PEN_RATES[year][z["land"]]
        ratio = times_ratio(z["cost1"][year], z["cost0"][year])
        cliff = pen_uma_cliff[year]
        dead_first, dead_last = z["dead"][0] + 1, z["dead"][-1] + 1
        callout = (
            f"<strong>Un centavo de salario, de la banda 1 a la {land_no}.</strong> Con el salario mínimo {z['wage_name']} de {money(z['wage'])} al día, "
            f"el patrón paga {money(z['cost0'][year])} de cesantía y vejez por 30 días. Con un centavo más de salario diario paga {money(z['cost1'][year])}: "
            f"<span class=\"nb\">+{money(z['jump'][year])}</span> al mes, {ratio} veces la cuota anterior."
        )
        if year != PEN_YEARS[0]:
            callout += (
                f" La tasa de la banda 1 es la misma en {PEN_YEARS[0]} y en {year}, {rate_pct(rate0)}; "
                f"la de la banda {land_no} sube de {rate_pct(PEN_RATES[PEN_YEARS[0]][z['land']])} a {rate_pct(rate1)}."
            )
        callout += (
            f" Las bandas {dead_first} a {dead_last} no alcanzan a nadie que gane al menos el salario mínimo: la banda 2 va de 1.01 salarios mínimos "
            f"({money(z['wage_101'])}) a {uma_label(PEN_MULTIPLES[0])} ({money(PEN_BOUNDS[0])}), un intervalo vacío"
            + (
                f", y el salario mínimo supera las {uma_label(z['top_dead'])} ({money(PEN_BOUNDS[PEN_MULTIPLES.index(z['top_dead'])])})."
            )
        )
        bands = []
        for band, name in enumerate(PEN_BAND_NAMES):
            if band == 0:
                state, status = "min", "Solo con el salario mínimo exacto"
            elif band == 1:
                state, status = "dead", "Inalcanzable: intervalo vacío (∅)"
            elif band in z["dead"]:
                state, status = "dead", "Inalcanzable: bajo el salario mínimo"
            elif band == z["land"]:
                state, status = "land", "Un centavo arriba del mínimo"
            else:
                state, status = "live", "Alcanzable"
            bands.append({"n": band + 1, "name": name, "rate": rate_pct(PEN_RATES[year][band]), "state": state, "status": status})
        assert sum(b["state"] == "dead" for b in bands) == len(z["dead"])
        pen_cells[f"{year}|{key}"] = {
            "title": f"Cuota patronal de cesantía y vejez por 30 días, según el salario base diario · {year}, {z['place']}",
            "aria": (
                f"Cuota patronal por 30 días en {year}, {z['place']}. Con el salario mínimo exacto, {money(z['cost0'][year])}; con un centavo más, "
                f"{money(z['cost1'][year])}. Las bandas {dead_first} a {dead_last} quedan debajo del salario mínimo de {money(z['wage'])}. "
                f"Al cruzar {uma_label(PEN_MULTIPLES[-1])} la cuota sube otros {money(cliff['jump'])}."
            ),
            "callout": callout,
            "c0": z["cost0"][year], "c1": z["cost1"][year], "u0": cliff["below"], "u1": cliff["above"],
            "wage_label": f"salario mínimo diario: {money(z['wage'])}", "wage_small": f"mínimo: {money(z['wage'])}",
            "min_label": f"con el salario mínimo: {money(z['cost0'][year])}", "min_small": money(z["cost0"][year]),
            "jump_label": f"+{money(z['jump'][year])} al mes", "jump_small": f"+{money(z['jump'][year])}",
            "uma_label": f"+{money(cliff['jump'])} al cruzar 4 UMA", "uma_small": f"+{money(cliff['jump'])}",
            "min": money(z["cost0"][year]),
            "min_u": f"al mes, en la banda 1: tasa de {rate_pct(rate0)} sobre un salario base de {money(z['sbc0'])} al día",
            "plus": money(z["cost1"][year]),
            "plus_u": f"al mes, en la banda {land_no}: tasa de {rate_pct(rate1)} sobre {money(z['sbc1'])} al día",
            "jump": f"+{money(z['jump'][year])}",
            "jump_u": f"al mes por un centavo más de salario diario: {ratio} veces la cuota del salario mínimo",
            "uma4": f"+{money(cliff['jump'])}",
            "uma4_u": (
                f"al mes, al pasar de {money(pen_4uma)} a {money(pen_4uma + 1)} de salario base diario (de la banda 7 a la 8). "
                "Arriba de 4 UMA, la fracción IV del artículo 168 ya no prevé cuota social"
            ),
            "bands": bands,
        }
assert len(pen_cells) == 4
pen_views = {
    "ceav": {
        "tab": "Pensiones IMSS · LSS art. 168",
        "note": (
            f"Pesos por 30 días de cotización. El eje horizontal es el salario base de cotización diario, en múltiplos de la UMA de 2026 ({money(pen_uma)}); "
            f"ese salario integra el aguinaldo y la prima vacacional del primer año (factor {pen_factor // 10000}.{pen_factor % 10000:04d}). "
            "Las bandas tramadas son las que ningún salario igual o mayor al mínimo puede ocupar; la línea punteada es la tarifa que les correspondería. "
            f"Tasas de la reforma publicada en el DOF el {PEN_REFORM_DATE}."
        ),
    },
    "lisr": {
        "tab": "Deducciones personales · LISR art. 151",
        "title": "Deducción personal máxima según el ingreso anual, con las cifras de 2026",
        "note": (
            "Pesos al año. El último párrafo del artículo 151 de la Ley del ISR limita las deducciones personales a la cantidad menor entre cinco UMA anuales "
            f"y 15% del ingreso total. La línea punteada superior es lo que valdría el tope con cinco salarios mínimos generales elevados al año (5 × 365 × {money(pen_smg)})."
        ),
        "callout": (
            f"<strong>El tope deja de crecer en {money(lisr_cross)} al año.</strong> Hasta ese ingreso ({money(lisr_cross // 12)} al mes) el límite es 15% de lo que se gana; "
            f"de ahí en adelante queda fijo en cinco UMA anuales, {money(lisr_cap)}. Calculado con cinco salarios mínimos anuales, el mismo tope sería de {money(lisr_smg_cap)}: "
            f"la diferencia entre las dos unidades es de <span class=\"nb\">−{money(lisr_erosion)}</span> al año."
        ),
        "aria": (
            f"La deducción máxima sube con pendiente de 15% del ingreso hasta {money(lisr_cross)} al año y queda plana en {money(lisr_cap)}. "
            f"Una línea punteada marca {money(lisr_smg_cap)}, cinco salarios mínimos anuales."
        ),
    },
}
PEN_DEFAULT, PEN_DEFAULT_YEAR, PEN_DEFAULT_ZONE = "ceav", str(PEN_YEARS[0]), "general"
pen_payload = {
    "initial": PEN_DEFAULT, "year": PEN_DEFAULT_YEAR, "zone": PEN_DEFAULT_ZONE, "pick": LISR_DEFAULT_PICK,
    "views": pen_views,
    "ceav": {
        "x0": PEN_X0, "x1": PEN_X1, "y1": PEN_Y1, "ystep": PEN_YSTEP,
        "bounds": PEN_BOUNDS, "ticks": [f"{m / 100:g}" for m in PEN_MULTIPLES],
        "rates": {str(y): PEN_RATES[y] for y in PEN_YEARS},
        "zones": {k: {"wage": z["wage"], "sbc0": z["sbc0"], "sbc1": z["sbc1"], "land": z["land"], "dead": z["dead"]} for k, z in pen_zone.items()},
        "cells": pen_cells,
    },
    "lisr": {
        "x0": LISR_X0, "x1": LISR_X1, "xstep": LISR_XSTEP, "y1": LISR_Y1, "ystep": LISR_YSTEP,
        "cap": lisr_cap, "smg_cap": lisr_smg_cap, "cross": lisr_cross,
        "labels": {
            "smg": f"5 × 365 salarios mínimos: {money(lisr_smg_cap)}", "smg_small": "5 salarios mínimos anuales",
            "cap": f"5 UMA anuales: {money(lisr_cap)}", "cap_small": f"5 UMA: {money(lisr_cap)}",
            "cross": f"{money(lisr_cross)} al año", "cross_sub": "aquí el 15% alcanza las cinco UMA",
            "cross_small": [pesos(lisr_cross), "15% = 5 UMA"],
            "gap": f"−{money(lisr_erosion)} al año", "gap_small": f"−{money(lisr_erosion)}",
            "slope": "15% del ingreso",
        },
        "picks": lisr_picks,
    },
}

# ---------------------------------------------------------------------------------------------
# Apartado especial, bloque F: full reading of the Ley de Amparo. reviews/amparo_audit.json holds the
# findings that survived a second reading, each with its quote, and MxLaw/AmparoAuditoria.lean the
# inventory and the formalized findings. Both files must agree on every count shown.
# ---------------------------------------------------------------------------------------------

amparo_src = (root / "MxLaw/AmparoAuditoria.lean").read_text("utf8")
amparo_audit = json.loads((root / "reviews/amparo_audit.json").read_text("utf8"))


def amparo_nat(name):
    return int(re.search(rf"^def {name} : Nat := (\d+)\b", amparo_src, re.M).group(1))


AMPARO_ARTICLES = amparo_audit["articles_total"]
AMPARO_CHARS = amparo_audit["chars_total"]
AMPARO_DEADLINES = amparo_audit["deadlines_and_thresholds_extracted"]
AMPARO_CANDIDATES = amparo_audit["pass1_candidates_total"]
AMPARO_FINDINGS = amparo_audit["verified_findings_total"]
assert (AMPARO_ARTICLES, AMPARO_CHARS, AMPARO_DEADLINES, AMPARO_CANDIDATES, AMPARO_FINDINGS) == (272, 238554, 113, 32, 8)
assert amparo_audit["law_id"] == "lamp" and laws["lamp"]["short_title"] == "Ley de Amparo" and int(laws["lamp"]["articles"]) == AMPARO_ARTICLES
amparo_group_counts = amparo_audit["verified_findings_by_group"]
assert amparo_group_counts == {"broken_or_misnumbered": 3, "logical_or_procedural": 2, "residual_abolished": 3}
assert tuple(amparo_nat(n) for n in (
    "amparoArticleCount", "amparoDeadlinesExtracted", "amparoVerifiedFindings",
    "amparoLogicalFindings", "amparoBrokenCitationFindings", "amparoResidualAbolishedFindings",
)) == (
    AMPARO_ARTICLES, AMPARO_DEADLINES, AMPARO_FINDINGS,
    amparo_group_counts["logical_or_procedural"], amparo_group_counts["broken_or_misnumbered"], amparo_group_counts["residual_abolished"],
)
assert f"{AMPARO_CHARS:,} chars" in amparo_src
AMPARO_THEOREMS = [
    "amparo_audit_counts", "extradition_art126_vs_art127_antinomy", "art158_wrong_title_reference",
    "art88_and_art129_paragraph_shifts", "art254_unitless_fine_vs_uma_clause",
]
assert re.findall(r"^theorem (\w+)", amparo_src, re.M) == AMPARO_THEOREMS
assert not re.findall(r"^import ", amparo_src, re.M)

AMPARO_GROUPS = {
    # group in the audit file: (filter key, tag on the card, filter pill)
    "logical_or_procedural": ("logic", "Lógico o procesal", "Lógicos y procesales"),
    "broken_or_misnumbered": ("cites", "Cita desfasada", "Citas desfasadas"),
    "residual_abolished": ("extinct", "Órgano derogado", "Órganos derogados"),
}
# finding of the audit file -> theorem of the Lean module that formalizes it
AMPARO_FORMALIZED = {
    "lamp_art126_vs_127_extradicion": "extradition_art126_vs_art127_antinomy",
    "lamp_art158_wrong_title": "art158_wrong_title_reference",
    "lamp_art88_wrong_paragraph": "art88_and_art129_paragraph_shifts",
    "lamp_art129_xii_cpeum22_para_shift": "art88_and_art129_paragraph_shifts",
    "lamp_art254_unitless_fine": "art254_unitless_fine_vs_uma_clause",
}
assert set(AMPARO_FORMALIZED.values()) == set(AMPARO_THEOREMS[1:])
amparo_findings = amparo_audit["findings"]
assert [(f["id"], f["group"]) for f in amparo_findings] == [
    ("lamp_art126_vs_127_extradicion", "logical_or_procedural"),
    ("lamp_art158_wrong_title", "broken_or_misnumbered"),
    ("lamp_art88_wrong_paragraph", "broken_or_misnumbered"),
    ("lamp_art254_unitless_fine", "logical_or_procedural"),
    ("lamp_art129_xii_cpeum22_para_shift", "broken_or_misnumbered"),
    ("lamp_art107_ix_cofece_ift", "residual_abolished"),
    ("lamp_estatuto_df_107_232", "residual_abolished"),
    ("lamp_art263_juntas_and_232_plural", "residual_abolished"),
]
assert len(amparo_findings) == AMPARO_FINDINGS and dict(Counter(f["group"] for f in amparo_findings)) == amparo_group_counts
for f in amparo_findings:
    assert f["quotes"] and f["title_es"].strip() and f["summary_es"].strip() and f["severity"] in ("high", "medium"), f["id"]
    assert all(q["article_id"] in f["articles"] and q["quote"].strip() for q in f["quotes"]), f["id"]
    assert all(1 <= article_number(a) <= AMPARO_ARTICLES for a in f["articles"]), f["id"]
af = {f["id"].removeprefix("lamp_"): f for f in amparo_findings}


def amparo_quotes(key):
    return [q["quote"] for q in af[key]["quotes"]]


# what Lean states about each formalized finding, against the words of the quote
q126, q127 = amparo_quotes("art126_vs_127_extradicion")
assert "de oficio y de plano" in q126 and "extradición" in q126 and q127.startswith("El incidente de suspensión se abrirá de oficio") and "Extradición" in q127
assert "def art126ExtraditionTrack : SuspensionTrack := .deOficioYDePlano" in amparo_src
assert "def art127ExtraditionTrack : SuspensionTrack := .incidenteDeOficio" in amparo_src
assert (amparo_nat("art158CitedTitle"), amparo_nat("complianceActualTitle")) == (5, 3) and "Título Quinto de esta Ley" in amparo_quotes("art158_wrong_title")[0]
assert "| 3 => (192, 214)" in amparo_src and "| 5 => (236, 271)" in amparo_src
assert "arts. 236–271" in af["art158_wrong_title"]["summary_es"] and "arts. 192–214" in af["art158_wrong_title"]["summary_es"]
assert (amparo_nat("art88CitedPara"), amparo_nat("art88ActualTranscriptionPara")) == (1, 2) and "el párrafo primero" in amparo_quotes("art88_wrong_paragraph")[0]
assert (amparo_nat("art129CitedCpeum22Para"), amparo_nat("cpeum22ActualExtincionDominioPara")) == (2, 3)
assert "el párrafo segundo del artículo 22" in amparo_quotes("art129_xii_cpeum22_para_shift")[0]
assert "def art254Clause1 : FineClause := ⟨50, 500, none⟩" in amparo_src and "def art254Clause2 : FineClause := ⟨230, 2295, some .uma⟩" in amparo_src
q254 = amparo_quotes("art254_unitless_fine")[0]
assert "multa de cincuenta a quinientos días;" in q254 and "doscientos treinta a dos mil doscientos noventa y cinco Unidades de Medida y Actualización" in q254
assert (amparo_nat("art232DeclaratoriaVotes"), amparo_nat("scjnPlenoMinistros")) == (6, 9)
# the article 107 the scan of abolished bodies already counted
assert "Comisión Federal de Competencia Económica y del Instituto Federal de Telecomunicaciones" in amparo_quotes("art107_ix_cofece_ift")[0]
assert all("Estatuto de Gobierno del Distrito Federal" in q for q in amparo_quotes("estatuto_df_107_232"))
assert "las juntas" in amparo_quotes("art263_juntas_and_232_plural")[0]

amparo_cards = [
    {
        "group": AMPARO_GROUPS[f["group"]][0],
        "tag": AMPARO_GROUPS[f["group"]][1],
        "pill": article_label(f["articles"]),
        "formal": f["id"] in AMPARO_FORMALIZED,
        "headline": f["title_es"].replace(" -> ", " → "),
        "body": f["summary_es"],
        "quotes": [(article_label([q["article_id"]]), q["quote"]) for q in f["quotes"]],
        "where": "Ley de Amparo, " + article_label(f["articles"]).replace("Arts.", "artículos").replace("Art.", "artículo"),
    }
    for group in AMPARO_GROUPS
    for f in amparo_findings
    if f["group"] == group
]
assert len(amparo_cards) == AMPARO_FINDINGS and sum(c["formal"] for c in amparo_cards) == len(AMPARO_FORMALIZED) == 5
AMPARO_DEFAULT = "all"

# ---------------------------------------------------------------------------------------------
# Apartado especial, bloque G: full reading of the Código Nacional de Procedimientos Penales.
# reviews/cnpp_audit.json holds the findings that survived a second reading, each with its quote, and
# MxLaw/CnppAuditoria.lean the inventory and the formalized findings. Both files must agree on every
# count shown, and each figure of the block is drawn from the Lean definitions it illustrates.
# ---------------------------------------------------------------------------------------------

cnpp_src = (root / "MxLaw/CnppAuditoria.lean").read_text("utf8")
cnpp_audit = json.loads((root / "reviews/cnpp_audit.json").read_text("utf8"))


def cnpp_nat(name):
    return int(re.search(rf"^def {name} : Nat := (\d+)\b", cnpp_src, re.M).group(1))


CNPP_ARTICLES = cnpp_audit["articles_total"]
CNPP_CHARS = cnpp_audit["chars_total"]
CNPP_DEADLINES = cnpp_audit["deadlines_and_thresholds_extracted"]
CNPP_CANDIDATES = cnpp_audit["pass1_candidates_total"]
CNPP_FINDINGS = cnpp_audit["verified_findings_total"]
assert (CNPP_ARTICLES, CNPP_CHARS, CNPP_DEADLINES, CNPP_CANDIDATES, CNPP_FINDINGS) == (490, 404651, 158, 77, 12)
assert cnpp_audit["law_id"] == "cnpp" and laws["cnpp"]["short_title"] == "Código Nacional de Procedimientos Penales"
assert int(laws["cnpp"]["articles"]) == CNPP_ARTICLES
assert cnpp_audit["published_at"] == laws["cnpp"]["edition_published_at"] == "2025-11-28" and "published 2025-11-28" in cnpp_src
CNPP_EDITION = spanish_date(cnpp_audit["published_at"])
cnpp_group_counts = cnpp_audit["verified_findings_by_group"]
assert cnpp_group_counts == {"broken_or_misnumbered": 3, "logical_or_procedural": 6, "residual_abolished": 3}
assert tuple(cnpp_nat(n) for n in (
    "cnppArticleCount", "cnppDeadlinesExtracted", "cnppVerifiedFindings",
    "cnppLogicalFindings", "cnppBrokenCitationFindings", "cnppResidualAbolishedFindings",
)) == (
    CNPP_ARTICLES, CNPP_DEADLINES, CNPP_FINDINGS,
    cnpp_group_counts["logical_or_procedural"], cnpp_group_counts["broken_or_misnumbered"], cnpp_group_counts["residual_abolished"],
) == (490, 158, 12, 6, 3, 3)
assert f"{CNPP_ARTICLES} articles ({CNPP_CHARS:,} chars)" in cnpp_src
CNPP_THEOREMS = [
    "cnpp_audit_counts", "art476_hearing_windows_disjoint", "electronic_notification_art82_vs_art87_clash",
    "art417_imputable_polarity_inversion", "art239_art240_seizure_polarity_inversion",
    "art337_cost_bearer_and_art410_422_contradictions", "art187_192_art471_shifts_and_core_timelines",
]
assert re.findall(r"^theorem (\w+)", cnpp_src, re.M) == CNPP_THEOREMS and len(CNPP_THEOREMS) == 7
assert not re.findall(r"^import ", cnpp_src, re.M)
assert not re.search(r"\bsorry\b", cnpp_src) and not re.search(r"\bnative_decide\b", cnpp_src)

CNPP_GROUPS = {
    # group in the audit file: (filter key, tag on the card, filter pill)
    "logical_or_procedural": ("logic", "Lógico o procesal", "Lógicos y procesales"),
    "broken_or_misnumbered": ("cites", "Cita o desfase", "Citas y desfase"),
    "residual_abolished": ("extinct", "Órganos y multas", "Órganos y multas"),
}
# finding of the audit file -> theorem of the Lean module that formalizes it
CNPP_FORMALIZED = {
    "cnpp_art476_disjoint_hearing_windows": "art476_hearing_windows_disjoint",
    "cnpp_art82_vs_87_notif_electronica": "electronic_notification_art82_vs_art87_clash",
    "cnpp_art417_imputable_inversion": "art417_imputable_polarity_inversion",
    "cnpp_art239_vs_240_inverted_polarity": "art239_art240_seizure_polarity_inversion",
    "cnpp_art337_discovery_cost_contradiction": "art337_cost_bearer_and_art410_422_contradictions",
    "cnpp_art410_vs_422_corporate_culpability": "art337_cost_bearer_and_art410_422_contradictions",
    "cnpp_art187_192_para7_shift": "art187_192_art471_shifts_and_core_timelines",
    "cnpp_art471_para2_vs_para3": "art187_192_art471_shifts_and_core_timelines",
}
assert set(CNPP_FORMALIZED.values()) == set(CNPP_THEOREMS[1:])
cnpp_findings = cnpp_audit["findings"]
assert [(f["id"], f["group"]) for f in cnpp_findings] == [
    ("cnpp_art476_disjoint_hearing_windows", "logical_or_procedural"),
    ("cnpp_art82_vs_87_notif_electronica", "logical_or_procedural"),
    ("cnpp_art417_imputable_inversion", "logical_or_procedural"),
    ("cnpp_art239_vs_240_inverted_polarity", "logical_or_procedural"),
    ("cnpp_art337_discovery_cost_contradiction", "logical_or_procedural"),
    ("cnpp_art410_vs_422_corporate_culpability", "logical_or_procedural"),
    ("cnpp_art187_192_para7_shift", "broken_or_misnumbered"),
    ("cnpp_art471_para2_vs_para3", "broken_or_misnumbered"),
    ("cnpp_art167_vs_cpeum19_ppo_mismatch", "broken_or_misnumbered"),
    ("cnpp_art365_ife_pgr_aldf", "residual_abolished"),
    ("cnpp_pgr_cjf_live_powers", "residual_abolished"),
    ("cnpp_unindexed_smg_fines_and_sic", "residual_abolished"),
]
assert len(cnpp_findings) == CNPP_FINDINGS and dict(Counter(f["group"] for f in cnpp_findings)) == cnpp_group_counts
# every finding of the logical group is formalized, plus the two paragraph shifts
assert {f["id"] for f in cnpp_findings if f["group"] == "logical_or_procedural"} < set(CNPP_FORMALIZED) <= {f["id"] for f in cnpp_findings}
for f in cnpp_findings:
    assert f["quotes"] and f["title_es"].strip() and f["summary_es"].strip() and f["severity"] in ("high", "medium"), f["id"]
    assert all(q["article_id"] in f["articles"] and q["quote"].strip() for q in f["quotes"]), f["id"]
    assert all(1 <= article_number(a) <= CNPP_ARTICLES for a in f["articles"]), f["id"]
cf = {f["id"].removeprefix("cnpp_"): f for f in cnpp_findings}


def cnpp_quotes(key):
    return [q["quote"] for q in cf[key]["quotes"]]


# art. 476: the two windows of satisfiesArt476Para1 / satisfiesArt476Para2, against the words of the quotes
a476_p1 = re.search(r"adhesionEnd \+ (\d+) ≤ hearingDay ∧ hearingDay ≤ adhesionEnd \+ (\d+)$", cnpp_src, re.M)
a476_p2 = re.search(r"admissionDay ≤ hearingDay ∧ hearingDay ≤ admissionDay \+ (\d+)$", cnpp_src, re.M)
A476_LO, A476_HI, A476_ADMISSION = int(a476_p1.group(1)), int(a476_p1.group(2)), int(a476_p2.group(1))
assert (A476_LO, A476_HI, A476_ADMISSION) == (5, 15, 5)
q476 = cnpp_quotes("art476_disjoint_hearing_windows")
assert "dentro de los cinco y quince días después de que fenezca el término para la adhesión" in q476[0]
assert "dentro de los cinco días después de admitido el recurso" in q476[1]
# art476_hearing_windows_disjoint, re-checked day by day with the admission on day 0
assert not any(
    end + A476_LO <= day <= end + A476_HI and day <= A476_ADMISSION for end in range(1, 120) for day in range(0, 240)
)
# the figure takes the three days of adhesion the module cites from art. 473 as its example
assert "Art. 473 grants 3 days for adhesion" in cnpp_src
A476_ADHESION = 3
a476_from, a476_to = A476_ADHESION + A476_LO, A476_ADHESION + A476_HI
assert (a476_from, a476_to) == (8, 18) and A476_ADMISSION < a476_from

# arts. 82 and 87: deadlineFromOffset with the three-day appeal of art. 471
NOTIF_OFFSET = {82: cnpp_nat("art82EffectOffset"), 87: cnpp_nat("art87EffectOffset")}
assert NOTIF_OFFSET == {82: 1, 87: 0}
assert "notifDay + offset + windowDays" in cnpp_src and "(e.g. 3 days under Art. 471)" in cnpp_src
assert "(3 y 10 días)" in cf["art471_para2_vs_para3"]["summary_es"]
NOTIF_WINDOW = 3
q82, q87 = cnpp_quotes("art82_vs_87_notif_electronica")
assert "surtirán efectos al día siguiente" in q82 and "surtirá efecto el mismo día" in q87
notif_due = {art: off + NOTIF_WINDOW for art, off in NOTIF_OFFSET.items()}
assert notif_due == {82: 4, 87: 3} and notif_due[82] - notif_due[87] == 1

# arts. 239 and 240: the four conditions of VehicleCheck, all of them (release) or any of them (seizure)
VEHICLE_CHECKS = [
    ("noTheftReport", "sin robo", "no tenga reporte de robo"),
    ("noOtherCrimeLink", "sin otro delito", "no esté ligado a otro delito"),
    ("expertExamOpportunity", "peritajes", "oportunidad pericial"),
    ("noFoundedOpposition", "sin oposición", "sin oposición fundada"),
]
assert re.findall(r"^  (\w+) : Bool$", cnpp_src, re.M) == [field for field, _, _ in VEHICLE_CHECKS]
assert "v.noTheftReport && v.noOtherCrimeLink && v.expertExamOpportunity && v.noFoundedOpposition" in cnpp_src
assert "v.noTheftReport || v.noOtherCrimeLink || v.expertExamOpportunity || v.noFoundedOpposition" in cnpp_src
assert all(words in cf["art239_vs_240_inverted_polarity"]["summary_es"] for _, _, words in VEHICLE_CHECKS)
q239, q240 = cnpp_quotes("art239_vs_240_inverted_polarity")
assert "Previo a la entrega del vehículo" in q239 and "podrá ordenar el aseguramiento" in q240
A240_TRIGGER = "alguno de los supuestos anteriores"
assert A240_TRIGGER in q240

# arts. 187 and 192 -> art. 167, and art. 471: cited paragraph against the paragraph that holds the rule
A167_CITED, A167_ACTUAL = cnpp_nat("art187And192CitedParaOf167"), cnpp_nat("art167ActualTaxFracsPara")
A167_FRACS = {A167_ACTUAL: cnpp_nat("art167Para6FracCount"), A167_CITED: cnpp_nat("art167Para7FracCount")}
assert (A167_CITED, A167_ACTUAL) == (7, 6) and A167_FRACS == {6: 3, 7: 0}
assert all("FRACCIONES I, II Y III DEL PÁRRAFO SÉPTIMO DEL ARTÍCULO 167" in q for q in cnpp_quotes("art187_192_para7_shift"))
assert cf["art187_192_para7_shift"]["articles"] == ["article:187", "article:192", "article:167"]
assert "regula la sustitución de prisión preventiva" in cf["art187_192_para7_shift"]["summary_es"]
assert "las tres fracciones fiscales están en el párrafo sexto" in cf["art187_192_para7_shift"]["summary_es"]
assert (cnpp_nat("art471Para5CitedPara"), cnpp_nat("art471ActualAddressPara")) == (2, 3)
assert "en los términos del segundo párrafo del presente artículo" in cnpp_quotes("art471_para2_vs_para3")[0]
# the remaining formalized findings, each against the words of its quotes
assert "def art417ChapterSubject : LegalCapacity := .inimputable" in cnpp_src
assert "def art417Para2LiteralWord : LegalCapacity := .imputable" in cnpp_src
q417 = cnpp_quotes("art417_imputable_inversion")
assert "personas inimputables" in q417[0] and "El solo hecho de ser imputable" in q417[1]
assert "def art337Para1DefenseCost : DiscoveryCostBearer := .defenseAtOwnCost" in cnpp_src
assert "def art337Para3DefenseCost : DiscoveryCostBearer := .ministerioPublicoPays" in cnpp_src
q337 = cnpp_quotes("art337_discovery_cost_contradiction")
assert "a su costa" in q337[0] and "con costo a cargo del Ministerio Público" in q337[1]
assert "def art410Para2Rule : CorporateIndividualizationRule := .onlyGravityOfAct" in cnpp_src
assert "def art422Para2Rule : CorporateIndividualizationRule := .gravityAndCulpability" in cnpp_src
q410 = cnpp_quotes("art410_vs_422_corporate_culpability")
assert "tomando solamente en consideración la gravedad" in q410[0] and "y el grado de culpabilidad correspondiente" in q410[1]

cnpp_cards = [
    {
        "group": CNPP_GROUPS[f["group"]][0],
        "tag": CNPP_GROUPS[f["group"]][1],
        "pill": article_label(f["articles"]),
        "formal": f["id"] in CNPP_FORMALIZED,
        "headline": f["title_es"],
        "body": f["summary_es"],
        "quotes": [(article_label([q["article_id"]]), q["quote"]) for q in f["quotes"]],
        "where": "CNPP, " + article_label(f["articles"]).replace("Arts.", "artículos").replace("Art.", "artículo"),
    }
    for group in CNPP_GROUPS
    for f in cnpp_findings
    if f["group"] == group
]
assert len(cnpp_cards) == CNPP_FINDINGS and sum(c["formal"] for c in cnpp_cards) == len(CNPP_FORMALIZED) == 8
CNPP_DEFAULT = "all"

# ---------------------------------------------------------------------------------------------
# Hallazgo 10: the minimum-wage cascade. MxLaw/SalarioMinimoCascada.lean proves what changes one
# centavo above the minimum wage (overtime_cliff_general_9h_and_12h,
# overtime_cliff_zlfn_hits_5uma_cap_in_2030, fonacot_cap_doubles_above_smg,
# rent_and_infonavit_caps_relax_above_smg, prevision_social_floor_prevents_cliff,
# prevision_social_uma_erosion_2026, workplace_death_indemnity_2026_general_vs_zlfn,
# smg_plus_one_cent_quadruple_shock_2026); reviews/salario_minimo_260_leyes.json classifies every
# live article that still names the minimum wage. The model mirrors the definitions and must
# reproduce every value the kernel proved.
# ---------------------------------------------------------------------------------------------

smc_src = (root / "MxLaw/SalarioMinimoCascada.lean").read_text("utf8")
smc_flat = re.sub(r"\s+", " ", smc_src)
SMC_THEOREMS = re.findall(r"^theorem (\w+)", smc_src, re.M)
assert SMC_THEOREMS == [
    "overtime_smg_fully_exempt", "overtime_above_smg_always_taxable", "overtime_cliff_general_9h_and_12h",
    "overtime_cliff_zlfn_hits_5uma_cap_in_2030", "fonacot_cap_doubles_above_smg", "rent_and_infonavit_caps_relax_above_smg",
    "prevision_social_floor_prevents_cliff", "prevision_social_uma_erosion_2026",
    "workplace_death_indemnity_2026_general_vs_zlfn", "art486_scales_monotone_in_smg", "smg_plus_one_cent_quadruple_shock_2026",
], SMC_THEOREMS
smc_uma, smc_uma_annual, smc_smg, smc_zlfn = (lean_nat(smc_src, n) for n in ("uma2026", "umaAnnual2026", "smgGeneral2026", "smgZlfn2026"))
# the same published figures the payroll and pension modules pin
assert (smc_uma, smc_smg, smc_zlfn) == (uma_daily, smg_daily, pz_z["wage"]) and pz_g["wage"] == smc_smg
smc_month = {"general": 30 * smc_smg, "zlfn": 30 * smc_zlfn}
assert smc_month["general"] == smg_monthly and (money(smc_month["general"]), money(smc_month["zlfn"])) == ("$9,451.20", "$13,226.10")
for body in (
    "def weeklyOvertimePay (dailyWage hours : Nat) : Centavos :=\n  (dailyWage * 2 * hours) / 8",
    "  if isExactSmg then pay else min (pay / 2) (5 * uma2026)",
    "def maxFonacotPct (isExactSmg : Bool) : Nat :=\n  if isExactSmg then 10 else 20",
    "  if salary + prev ≤ cap7 then prev\n  else min prev (max cap1 (cap7 - salary))",
    "def art486Base (smg dailyWage : Nat) : Centavos :=\n  min dailyWage (2 * smg)",
    "  5000 * art486Base smg dailyWage",
    "  1095 * art486Base smg dailyWage",
):
    assert body in smc_src, body


def smc_overtime_pay(daily_wage, hours):
    return daily_wage * 2 * hours // 8


def smc_overtime_taxable(exact, pay):
    return 0 if exact else pay - min(pay // 2, 5 * smc_uma)


def smc_fonacot(exact, monthly_wage):
    return monthly_wage * (10 if exact else 20) // 100


def smc_prevision_exempt(cap7, cap1, salary, prev):
    return prev if salary + prev <= cap7 else min(prev, max(cap1, cap7 - salary))


smc_ot = {
    (zone, hours): {
        "pay0": smc_overtime_pay(wage, hours), "pay1": smc_overtime_pay(wage + 1, hours),
        "taxable": smc_overtime_taxable(False, smc_overtime_pay(wage + 1, hours)),
    }
    for zone, wage in (("general", smc_smg), ("zlfn", smc_zlfn)) for hours in (9, 12)
}
smc_ot_cap = 5 * smc_uma
smc_cap7 = {"uma": 7 * smc_uma_annual, "general": 7 * 365 * smc_smg, "zlfn": 7 * 365 * smc_zlfn}
smc_death = {zone: 5000 * 2 * wage for zone, wage in (("general", smc_smg), ("zlfn", smc_zlfn))}
smc_disability = {zone: 1095 * 2 * wage for zone, wage in (("general", smc_smg), ("zlfn", smc_zlfn))}
SMC_PROVEN = [
    ("weeklyOvertimePay smgGeneral2026 9 = 70884", smc_ot["general", 9]["pay0"]),
    ("weeklyOvertimePay (smgGeneral2026 + 1) 9 = 70886", smc_ot["general", 9]["pay1"]),
    ("overtimeTaxable false (weeklyOvertimePay (smgGeneral2026 + 1) 9) = 35443", smc_ot["general", 9]["taxable"]),
    ("weeklyOvertimePay (smgGeneral2026 + 1) 12 = 94515", smc_ot["general", 12]["pay1"]),
    ("overtimeTaxable false (weeklyOvertimePay (smgGeneral2026 + 1) 12) = 47258", smc_ot["general", 12]["taxable"]),
    ("weeklyOvertimePay (smgZlfn2026 + 1) 12 = 132264", smc_ot["zlfn", 12]["pay1"]),
    ("5 * uma2026 = 58655", smc_ot_cap),
    ("overtimeTaxable false (weeklyOvertimePay (smgZlfn2026 + 1) 12) = 73609", smc_ot["zlfn", 12]["taxable"]),
    ("maxFonacotMonthly true 945120 = 94512", smc_fonacot(True, smc_month["general"])),
    ("maxFonacotMonthly false 945121 = 189024", smc_fonacot(False, smc_month["general"] + 1)),
    ("maxFonacotMonthly true 1322610 = 132261", smc_fonacot(True, smc_month["zlfn"])),
    ("maxFonacotMonthly false 1322611 = 264522", smc_fonacot(False, smc_month["zlfn"] + 1)),
    ("lss36WorkerImss30 false 945121 = 23553", worker_imss(smg_step)),
    ("netPayAfterImss30 true 945120 - netPayAfterImss30 false 945121 = 23552", imss_drop1),
    ("lss168EmployerCeav30 false false (smgGeneral2026 + 1) - lss168EmployerCeav30 false true smgGeneral2026 = 28524", pz_g["jump"][2026]),
    ("lss168EmployerCeav30 true false (smgGeneral2026 + 1) - lss168EmployerCeav30 true true smgGeneral2026 = 57046", pz_g["jump"][2030]),
    ("lss168EmployerCeav30 false false (smgZlfn2026 + 1) - lss168EmployerCeav30 false true smgZlfn2026 = 48062", pz_z["jump"][2026]),
    ("lss168EmployerCeav30 true false (smgZlfn2026 + 1) - lss168EmployerCeav30 true true smgZlfn2026 = 96136", pz_z["jump"][2030]),
    ("cap7Uma = 29956248", smc_cap7["uma"]),
    ("cap7Gen = 80492720", smc_cap7["general"]),
    ("cap7Gen - cap7Uma = 50536472", smc_cap7["general"] - smc_cap7["uma"]),
    ("cap7Zlfn - cap7Uma = 82686037", smc_cap7["zlfn"] - smc_cap7["uma"]),
    ("deathIndemnity smgGeneral2026 (2 * smgGeneral2026) = 315040000", smc_death["general"]),
    ("deathIndemnity smgZlfn2026 (2 * smgZlfn2026) = 440870000", smc_death["zlfn"]),
    ("deathIndemnity smgZlfn2026 (2 * smgZlfn2026) - deathIndemnity smgGeneral2026 (2 * smgGeneral2026) = 125830000", smc_death["zlfn"] - smc_death["general"]),
    ("permanentTotalDisabilityIndemnity smgZlfn2026 (2 * smgZlfn2026) - permanentTotalDisabilityIndemnity smgGeneral2026 (2 * smgGeneral2026) = 27556770",
     smc_disability["zlfn"] - smc_disability["general"]),
]
for statement, value in SMC_PROVEN:
    assert has_statement(smc_flat, statement), statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
for statement in (
    "overtimeTaxable true (weeklyOvertimePay smgGeneral2026 9) = 0",
    "overtimeTaxable true (weeklyOvertimePay smgZlfn2026 12) = 0",
    "100 * overtimeTaxable false (weeklyOvertimePay (smgZlfn2026 + 1) 12) > 55 * weeklyOvertimePay (smgZlfn2026 + 1) 12",
    "(∀ w : Nat, 2 * maxFonacotMonthly true w ≤ maxFonacotMonthly false w)",
    "maxRentPct true = 10 ∧ maxRentPct false = 15",
    "infonavitLoanPctCap true = some 20 ∧ infonavitLoanPctCap false = none",
    "∀ cap7 cap1 s₁ s₂ prev : Nat, cap1 ≤ cap7 → s₁ ≤ s₂ → s₁ + previsionSocialExempt cap7 cap1 s₁ prev ≤ s₂ + previsionSocialExempt cap7 cap1 s₂ prev",
    "100 * (cap7Gen - cap7Uma) > 62 * cap7Gen",
):
    assert statement in smc_flat, statement
assert 100 * smc_ot["zlfn", 12]["taxable"] > 55 * smc_ot["zlfn", 12]["pay1"] and smc_ot["zlfn", 12]["pay1"] // 2 > smc_ot_cap
assert 2 * smc_ot["general", 12]["taxable"] in (smc_ot["general", 12]["pay1"], smc_ot["general", 12]["pay1"] + 1)
assert 100 * (smc_cap7["general"] - smc_cap7["uma"]) > 62 * smc_cap7["general"]
# the floor clause, re-checked on the 2026 UMA caps around the seven-unit ceiling
assert all(
    s + smc_prevision_exempt(smc_cap7["uma"], smc_uma_annual, s, prev) <= s + 1 + smc_prevision_exempt(smc_cap7["uma"], smc_uma_annual, s + 1, prev)
    for prev in (1, smc_uma_annual - 1, smc_uma_annual, 2 * smc_uma_annual, smc_cap7["uma"])
    for s in range(smc_cap7["uma"] - prev - 300, smc_cap7["uma"] - prev + 300) if s >= 0
)
# the 12 weekly hours are the ceiling Hallazgo 2 parses from Jornada2027.lean for 2030
assert cuarto[2030] == 12 and literal_66 == 12
SMC_AUDITED = len(re.findall(r"^#print axioms MxLaw\.SalarioMinimoCascada\.", (root / "Audit.lean").read_text("utf8"), re.M))
assert SMC_AUDITED == 8 and len(SMC_THEOREMS) == 11

smg_scan = json.loads((root / "reviews/salario_minimo_260_leyes.json").read_text("utf8"))
smg_entries = smg_scan["entries"]
SMG_ARTICLES, SMG_LAWS = smg_scan["total_articles"], smg_scan["total_laws"]
assert (SMG_ARTICLES, SMG_LAWS) == (938, 260)
assert len(smg_entries) == len({(e["law_id"], e["unit_id"]) for e in smg_entries}) == SMG_ARTICLES
assert len({e["law_id"] for e in smg_entries}) == SMG_LAWS
assert all(e["law_id"] in laws and laws[e["law_id"]]["level"] == e["level"] and e["quote"] for e in smg_entries)
# display order: what still follows the wage, what collides with the UMA, what the UMA replaced,
# procedural thresholds, and plain mentions
SMG_CATEGORIES = [
    ("active_smg_wage_or_benefit", "sage", "Sí siguen al salario mínimo",
     "Salarios, prestaciones, cuotas y pensiones que suben cuando la CONASAMI fija el salario"),
    ("smg_vs_uma_tax_or_social_cap", "ochre", "Topes fiscales y sociales en disputa",
     "Exenciones y topes escritos en salarios mínimos que hoy se calculan en UMA"),
    ("obsolete_smg_fine_or_fee_post_2016", "stone", "Multas y tarifas obsoletas",
     "Sanciones, derechos y tarifas que desde 2016 se leen en UMA"),
    ("procedural_threshold_or_jurisdiction", "blue", "Umbrales procesales y daño civil",
     "Cuantías de juicio, competencia, fianzas e indemnizaciones civiles"),
    ("definitional_or_institutional", "plain", "Menciones institucionales",
     "Definiciones y reglas sobre la CONASAMI y la fijación del salario"),
]
assert {c[0] for c in SMG_CATEGORIES} == set(smg_scan["counts_by_category"]) and len(SMG_CATEGORIES) == 5
smg_rows = []
for key, tint, name, what in SMG_CATEGORIES:
    by_level = Counter(e["level"] for e in smg_entries if e["category"] == key)
    n = smg_scan["counts_by_category"][key]
    assert (by_level["federal"], by_level["estatal"]) == (smg_scan["federal_counts_by_category"][key], smg_scan["state_counts_by_category"][key])
    assert n == sum(by_level.values())
    tenths = (1000 * n + SMG_ARTICLES // 2) // SMG_ARTICLES
    smg_rows.append({"key": key, "tint": tint, "name": name, "what": what, "n": n, "federal": by_level["federal"],
                     "state": by_level["estatal"], "pct": f"{tenths // 10}.{tenths % 10}", "tenths": tenths})
assert [(r["n"], r["pct"]) for r in smg_rows] == [(108, "11.5"), (99, "10.6"), (475, "50.6"), (201, "21.4"), (55, "5.9")]
assert sum(r["n"] for r in smg_rows) == SMG_ARTICLES and sum(r["tenths"] for r in smg_rows) == 1000
smg_confidence = Counter(e["confidence"] for e in smg_entries)
assert set(smg_confidence) == {"high", "medium"}
smg_active = smg_rows[0]
# federal laws with articles that still follow the wage, most articles first
SMG_LAW_NAMES = {
    "reforma-laboral": "Ley Federal del Trabajo",
    "lss": "Ley del Seguro Social",
    "racerf": "Reglamento de afiliación y recaudación del IMSS",
    "ley-reglamentaria-de-la-fraccion-xiii-bis-del-apartado-b-del-articulo-123-de-la": "Ley reglamentaria del 123-B, fr. XIII bis (banca)",
    "codigo-civil-federal": "Código Civil Federal",
    "cpeum": "Constitución federal",
    "codigo-nacional-de-procedimientos-civiles-y-familiares": "Código Nacional de Procedimientos Civiles y Familiares",
    "ley-federal-de-los-trabajadores-al-servicio-del-estado-reglamentaria-del-apartad": "Ley Federal de los Trabajadores al Servicio del Estado",
    "ley-del-instituto-de-seguridad-social-para-las-fuerzas-armadas-mexicanas": "Ley del ISSFAM",
    "lissste": "Ley del ISSSTE",
    "lisr": "Ley del ISR",
    "rlisr": "Reglamento de la Ley del ISR",
    "reglamento-ley-migracion": "Reglamento de la Ley de Migración",
}
smg_fed_units = defaultdict(list)
for e in smg_entries:
    if e["category"] == smg_active["key"] and e["level"] == "federal":
        smg_fed_units[e["law_id"]].append(e["unit_id"].removeprefix("article:"))
assert set(smg_fed_units) == set(SMG_LAW_NAMES) and sum(len(u) for u in smg_fed_units.values()) == smg_active["federal"] == 39
smg_fed_laws = [
    {"law_id": law_id, "unit_ids": [f"article:{u}" for u in sorted(units, key=lambda u: (int(re.match(r"\d+", u).group()), u))],
     "name": SMG_LAW_NAMES[law_id], "n": len(smg_fed_units[law_id]),
     "meta": f"{len(units)} artículos" if len(units) > 2 else ("arts. " if len(units) == 2 else "art. ") + " y ".join(sorted(units, key=int))}
    for law_id, units in ((law_id, smg_fed_units[law_id]) for law_id in SMG_LAW_NAMES)
]
assert [r["n"] for r in smg_fed_laws] == [16, 6, 4, 3, 2, 1, 1, 1, 1, 1, 1, 1, 1]
assert [r["meta"] for r in smg_fed_laws[4:8]] == ["arts. 311 y 2192", "art. 123", "art. 564", "art. 32"]
smg_state_active_laws = len({e["law_id"] for e in smg_entries if e["category"] == smg_active["key"] and e["level"] == "estatal"})

# ---------------------------------------------------------------------------------------------
# Corpus of Lean modules and edition notes
# ---------------------------------------------------------------------------------------------

STATUTORY_MODULES = [
    "Jornada2027", "IsrTarifas", "ImssNomina2026", "Resico", "AguinaldoPtu2026", "LiquidacionLft", "Art54Pluris", "CffArt81_82",
    "PensionesLss2030", "SalarioMinimoCascada",
]
JURISPRUDENCE_MODULES = ["ErrorDeSaltoScjn", "JurisprudenciaLaboral"]
LINTER_MODULES = ["BillLinter"]
AUDIT_MODULES = ["CpeumAuditoria", "AmparoAuditoria", "CnppAuditoria"]
PATCH_MODULES = ["ParchesVerificados"]
# in the order MxLaw.lean imports them: the newest modules come last
# (v13 adds SalarioMinimoCascada after Mutation; RentaCdmx follows it and has no hallazgo slot)
FORMAL_MODULES = (
    STATUTORY_MODULES[:8] + JURISPRUDENCE_MODULES + LINTER_MODULES + AUDIT_MODULES[:1] + STATUTORY_MODULES[8:9] + AUDIT_MODULES[1:]
    + PATCH_MODULES + STATUTORY_MODULES[9:] + ["RentaCdmx"]
)
for module in FORMAL_MODULES:
    # prose in backticks may name the tactic or the placeholder; the proofs may not use either
    code = re.sub(r"`[^`\n]*`", "", (root / f"MxLaw/{module}.lean").read_text("utf8"))
    assert not re.search(r"\bsorry\b", code) and not re.search(r"\bnative_decide\b", code), module
n_modules = len(list((root / "MxLaw").rglob("*.lean")))
# one generated module per law, the shared Basic module, the ten site-linked statutory analyses,
# RentaCdmx, the two of jurisprudence, the bill linter, the audits of the Constitution, the Ley de
# Amparo and the CNPP, and the verified patch proposals. STATUTORY_MODULES stays the ten hallazgos.
assert (len(STATUTORY_MODULES), len(JURISPRUDENCE_MODULES), len(LINTER_MODULES), len(AUDIT_MODULES), len(PATCH_MODULES)) == (10, 2, 1, 3, 1)
assert len(FORMAL_MODULES) == len(set(FORMAL_MODULES)) == 18
assert FORMAL_MODULES[-6:] == ["PensionesLss2030", "AmparoAuditoria", "CnppAuditoria", "ParchesVerificados", "SalarioMinimoCascada", "RentaCdmx"]
# v12: MxLaw/Mutation.lean holds the negative tests of the checker. It stays immediately before the
# modules added after it (SalarioMinimoCascada, then RentaCdmx): 20 hand-written modules, import order.
TEST_MODULES = ["Mutation"]
HAND_MODULES = ["Basic"] + FORMAL_MODULES[:-2] + TEST_MODULES + FORMAL_MODULES[-2:]
mutation_src = (root / "MxLaw/Mutation.lean").read_text("utf8")
mutation_code = re.sub(r"`[^`\n]*`", "", mutation_src)
assert not re.search(r"\bsorry\b", mutation_code) and not re.search(r"\bnative_decide\b", mutation_code)
MUTATION_TESTS = re.findall(r"^theorem (mutation_\w+)", mutation_src, re.M)
assert len(MUTATION_TESTS) == len(set(MUTATION_TESTS)) == 8 and "theorem baseline_is_clean" in mutation_src, MUTATION_TESTS
assert n_modules == summary["laws"] + len(HAND_MODULES) == 778 and len(HAND_MODULES) == 20, n_modules
imports = re.findall(r"^import MxLaw\.(\S+)$", (root / "MxLaw.lean").read_text("utf8"), re.M)
assert imports[: len(HAND_MODULES)] == HAND_MODULES, imports[:20]
assert len(imports) == n_modules and all(m.startswith("Gen.L_") for m in imports[len(HAND_MODULES):])
# Audit.lean prints the axioms of the headline theorems of every hand-written module; tools/audit.sh
# fails on anything beyond Lean's three standard axioms. The page describes that check, it does not run it.
audit_src = (root / "Audit.lean").read_text("utf8")
assert re.findall(r"^import MxLaw\.(\S+)$", audit_src, re.M) == HAND_MODULES
AUDIT_THEOREMS = len(re.findall(r"^#print axioms ", audit_src, re.M))
assert AUDIT_THEOREMS == 83, AUDIT_THEOREMS
assert AUDIT_THEOREMS >= len(HAND_MODULES) and all(f"#print axioms MxLaw.Mutation.{t}" in audit_src for t in MUTATION_TESTS)
STANDARD_AXIOMS = ["propext", "Classical.choice", "Quot.sound"]
audit_sh = (root / "tools/audit.sh").read_text("utf8")
assert "lean Audit.lean" in audit_sh and all(a in audit_sh and a in audit_src for a in STANDARD_AXIOMS)
lean_version = re.fullmatch(r"leanprover/lean4:v(\d+\.\d+\.\d+)", (root / "lean-toolchain").read_text("utf8").strip()).group(1)
assert lean_version == "4.36.0", lean_version

# Complementary UMA desindexación scan (live articles referencing «veces/días de salario mínimo»).
uma_audit = json.loads((root / "reviews/uma_desindexacion_audit.json").read_text("utf8"))
UMA_SCAN_ARTICLES = uma_audit["active_articles"]
UMA_SCAN_LAWS = uma_audit["laws_affected"]
UMA_SCAN_FEDERAL, UMA_SCAN_STATE = uma_audit["federal_laws"], uma_audit["state_codes"]
assert (UMA_SCAN_ARTICLES, UMA_SCAN_LAWS, UMA_SCAN_FEDERAL, UMA_SCAN_STATE) == (550, 158, 92, 66), (UMA_SCAN_ARTICLES, UMA_SCAN_LAWS)
assert UMA_SCAN_FEDERAL + UMA_SCAN_STATE == UMA_SCAN_LAWS and f"{summary['laws']}-law snapshot" in uma_audit["note"]

# Complementary scan: live articles that still name abolished federal bodies or the abrogated 1934
# procedural code (reviews/zombie_organs_audit.json). Transitory decrees generally redirect these
# mentions to successor bodies, so this counts un-updated text, not invalid provisions.
organs_audit = json.loads((root / "reviews/zombie_organs_audit.json").read_text("utf8"))
# this scan was triaged on the earlier 587-law snapshot (its base commit predates the 758-law pin) and
# is labelled as such on the page
assert organs_audit["base_commit"] == "a0ff5837f796c6f241fb40e164b31f0f5b206db9" != level0["base_commit"]
ORG_SCAN_LAWS = 587
assert ORG_SCAN_LAWS < summary["laws"]
organ_refs = organs_audit["live_references"]
ORGAN_NAMES = {
    "pgr": ("PGR", "Procuraduría General de la República"),
    "cofece": ("COFECE", "Comisión Federal de Competencia Económica"),
    "cfpp_1934": ("CFPP de 1934", "Código Federal de Procedimientos Penales, abrogado"),
    "coneval": ("CONEVAL", "Consejo Nacional de Evaluación de la Política de Desarrollo Social"),
    "ift": ("IFT", "Instituto Federal de Telecomunicaciones"),
    "inai": ("INAI", "Instituto Nacional de Transparencia, Acceso a la Información y Protección de Datos Personales"),
    "policia_federal": ("Policía Federal", ""),
}
assert set(organs_audit["by_entity"]) == set(ORGAN_NAMES) == {r["entity_key"] for r in organ_refs}
organ_counts = {k: v["live_zombie_reference"] for k, v in organs_audit["by_entity"].items()}
for key, entity in organs_audit["by_entity"].items():
    rows = [r for r in organ_refs if r["entity_key"] == key]
    assert len(rows) == entity["live_zombie_reference"] and len({r["law_id"] for r in rows}) == entity["distinct_live_laws"], key
    assert entity["false_positive"] == 0, key
ORGAN_TOTAL = organs_audit["category_counts"]["live_zombie_reference"]
ORGAN_LAWS = organs_audit["distinct_live_laws_affected"]
assert ORGAN_TOTAL == len(organ_refs) == sum(organ_counts.values()) == 162
assert ORGAN_LAWS == len({r["law_id"] for r in organ_refs}) == 79
assert organ_counts == {"pgr": 41, "cofece": 38, "cfpp_1934": 27, "coneval": 22, "ift": 12, "inai": 12, "policia_federal": 10}
assert organs_audit["total_rows_triaged"] == sum(organs_audit["category_counts"].values()) == 232
ORGAN_EXCLUDED_ABROGATED = organs_audit["category_counts"]["abrogated_parent_law"]
ORGAN_EXCLUDED_HISTORICAL = organs_audit["category_counts"]["historical_or_transitory"]
assert (ORGAN_EXCLUDED_ABROGATED, ORGAN_EXCLUDED_HISTORICAL) == (66, 4)
assert "be read as referring to their successor agencies" in organs_audit["legal_caveat"]
assert "not legal invalidity" in organs_audit["legal_caveat"]
organ_rows = [
    {"key": k, "n": n, "short": ORGAN_NAMES[k][0], "full": ORGAN_NAMES[k][1]}
    for k, n in sorted(organ_counts.items(), key=lambda kv: (-kv[1], ORGAN_NAMES[kv[0]][0]))
]
assert [r["short"] for r in organ_rows] == ["PGR", "COFECE", "CFPP de 1934", "CONEVAL", "IFT", "INAI", "Policía Federal"]

# Complementary scan on the current corpus: live articles that still cite, by name, federal laws that
# were abrogated (reviews/zombie_laws_audit.json). Like the bodies above, this counts un-updated text.
zl_audit = json.loads((root / "reviews/zombie_laws_audit.json").read_text("utf8"))
zl_laws = sorted(zl_audit["laws"], key=lambda r: (-r["live_articles"], -r["live_laws"], r["key"]))
ZL_TRACKED, ZL_ARTICLES, ZL_LAWS = zl_audit["total_abrogated_laws_tracked"], zl_audit["total_live_articles"], zl_audit["total_distinct_live_laws"]
assert ZL_TRACKED == len(zl_laws) == len({r["key"] for r in zl_laws}) == 16
assert ZL_ARTICLES == sum(r["live_articles"] for r in zl_laws) == summary["zombie_law_active_articles"] == 520
assert ZL_LAWS == summary["zombie_law_distinct_laws"] == 186 and max(r["live_laws"] for r in zl_laws) <= ZL_LAWS
assert all(r["live_laws"] == r["live_federal_laws"] + r["live_state_laws"] <= r["live_articles"] for r in zl_laws)
ZL_ORPHAN_ARTICLES, ZL_ORPHAN_REGS = zl_audit["total_orphan_reglamento_articles"], len(zl_audit["orphan_reglamentos"])
assert ZL_ORPHAN_ARTICLES == sum(r["orphan_reglamento_articles"] for r in zl_laws) == 21 and ZL_ORPHAN_REGS == 3
assert set(zl_audit["orphan_reglamentos"]) == {x for r in zl_laws for x in r["orphan_reglamentos"]} <= set(laws)
ZL_TOP = zl_laws[:8]
assert [(r["key"], r["live_articles"], r["live_laws"]) for r in ZL_TOP] == [
    ("lfmn", 112, 44), ("lftaipg", 96, 54), ("lfrasp", 91, 63), ("cfpp", 41, 20),
    ("lftaip_2016", 32, 20), ("lh_2014", 32, 13), ("lrspbc", 23, 4), ("cofipe", 22, 8)]
ZL_TOP_ARTICLES = sum(r["live_articles"] for r in ZL_TOP)
MONTHS_SHORT = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def zl_row(r):
    y, m, d = (int(x) for x in re.match(r"(\d{4})-(\d{2})-(\d{2})", r["abrogation_dof"]).groups())
    return {
        # the audit tags two names with the year of abrogation and one with its acronym
        "name": re.sub(r"\s*\([^)]*\)$", "", r["abrogated_law"]),
        "date": f"{d} {MONTHS_SHORT[m - 1]} {y}",
        "replacement": r["replacement"],
        "articles": r["live_articles"],
        "laws": r["live_laws"],
    }


zl_rows = [zl_row(r) for r in ZL_TOP]
assert len({r["name"] for r in zl_rows}) == len(zl_rows)

# Article numbers that appear twice in one law (faults/duplicate_keys.csv), each read against the
# official text (reviews/duplicate_keys_audit.json): real duplicates in the gazette, or capture artifacts.
dup_audit = json.loads((root / "reviews/duplicate_keys_audit.json").read_text("utf8"))
dup_confirmed = [e for e in dup_audit["entries"] if e["verdict"] == "confirmed_gazette_duplicate"]
DUP_TOTAL, DUP_CONFIRMED, DUP_ARTIFACTS = dup_audit["total_duplicate_keys"], len(dup_confirmed), dup_audit["parser_or_capture_artifacts"]
assert DUP_TOTAL == len(dup_audit["entries"]) == summary["duplicate_keys"] == len(read_csv("faults/duplicate_keys.csv")) == 47
assert DUP_CONFIRMED == dup_audit["confirmed_gazette_duplicates"] == summary["confirmed_gazette_duplicates"] == 36
assert DUP_CONFIRMED + DUP_ARTIFACTS == DUP_TOTAL and Counter(e["verdict"] for e in dup_audit["entries"]) == {
    "confirmed_gazette_duplicate": 36, "parser_or_capture_artifact": 11}
DUP_LAWS = len({e["law_id"] for e in dup_confirmed})
assert DUP_LAWS == 18 and all(laws[e["law_id"]]["level"] == "estatal" for e in dup_confirmed)
assert len({e["law_id"] for e in dup_audit["entries"]}) == 27
# the two examples the page names, with the subjects the audit read in the official text
for law_id, key, needles in [
    ("colima-codigo-penal", "275-bis", ("archivos", "lesiones a policías")),
    ("quintana-roo-codigo-penal", "179-quater", ("sustracción de animal de compañía", "uso indebido de suelo")),
]:
    (dup,) = [e for e in dup_confirmed if (e["law_id"], e["article_key"]) == (law_id, key)]
    assert dup["confidence"] == "high" and all(n in dup["note_es"] for n in needles), (law_id, dup["note_es"])

# (law, unit, entity) of each highlight card, the body it names and how the page cites the article
ORGAN_HIGHLIGHTS = [
    ("codigo-penal-federal", "article:254-bis", "cofece", "COFECE e IFT", "Código Penal Federal, artículo 254 bis"),
    ("cff", "article:69", "cofece", "COFECE e IFT", "Código Fiscal de la Federación, artículo 69"),
    ("lamp", "article:107", "cofece", "COFECE e IFT", "Ley de Amparo, artículo 107"),
    ("lfce", "article:138", "ift", "IFT", "Ley Federal de Competencia Económica, artículo 138"),
    ("cnpp", "article:291", "pgr", "PGR", "Código Nacional de Procedimientos Penales, artículo 291"),
    ("lgs", "article:480", "cfpp_1934", "CFPP de 1934", "Ley General de Salud, artículo 480"),
]
organ_cards = []
for law_id, unit_id, entity, tag, where in ORGAN_HIGHLIGHTS:
    (ref,) = [r for r in organ_refs if (r["law_id"], r["unit_id"], r["entity_key"]) == (law_id, unit_id, entity)]
    assert ref["level"] == "federal" and ref["confidence"] == "high" and law_id in laws, ref
    if "e IFT" in tag:
        # these three articles name both bodies: the scan holds a second row for the IFT
        assert any((r["law_id"], r["unit_id"], r["entity_key"]) == (law_id, unit_id, "ift") for r in organ_refs), law_id
    organ_cards.append({"law_id": law_id, "unit_id": unit_id, "entity_key": entity, "tag": tag, "where": where, "quote": ref["evidence_quote"].strip()})

# ---------------------------------------------------------------------------------------------
# Propuestas de ley: reviews/parches_legislativos.json holds the twenty-five proposals (fifteen one-answer
# corrections, ten design choices with two options each) and MxLaw/ParchesVerificados.lean the eleven
# theorems about them. Both files must agree on the inventory; the before/after figures are recomputed
# here from the Lean definitions and matched against the statements the kernel checked.
# ---------------------------------------------------------------------------------------------

parches_src = (root / "MxLaw/ParchesVerificados.lean").read_text("utf8")
parches = json.loads((root / "reviews/parches_legislativos.json").read_text("utf8"))

PARCHES_THEOREMS = [
    "parches_inventory", "subsidio_phaseout_eliminates_cliff", "resico_marginal_eliminates_all_cliffs",
    "lss168_reanchored_bands_all_reachable", "cff82_after_repeal_zero_orphans", "cnpp_art240_negation_fix",
    "cnpp_art476_single_window_nonempty", "cpeum_art100_tdj_recusal_fix_iff", "lss_art36_phaseout_eliminates_cliff",
    "aguinaldo_and_zlfn_uma_patches_verified", "lisr151_and_issste_cap_restoration_verified",
]
assert len(PARCHES_THEOREMS) == 11
assert re.findall(r"^theorem (\w+) :", parches_src, re.M) == PARCHES_THEOREMS
parches_code = re.sub(r"`[^`\n]*`", "", parches_src)
assert not re.search(r"\bsorry\b", parches_code) and not re.search(r"\bnative_decide\b", parches_code)
PR_SUBGROUPS = {"citas_rotas": "Cita rota", "polaridad_y_erratas": "Polaridad y errata", "sanciones_y_organos": "Órgano o multa"}
pr_inventory = {
    name: lean_nat(parches_src, name)
    for name in ("hygienePatchCount", "citasRotasPatches", "designAlternativeCount", "totalProposalsCount",
                 "polaridadErratasPatches", "sancionesOrganosPatches")
}
assert list(pr_inventory.values()) == [15, 5, 10, 25, 4, 6], pr_inventory
assert (parches["hygiene_count"], parches["alternatives_count"], parches["total_proposals"]) == (15, 10, 25)
assert parches["hygiene_by_subgroup"] == dict(zip(PR_SUBGROUPS, (5, 4, 6)))
assert parches["proposals_by_law_group"] == {"cnpp": 8, "lisr": 5, "lamp": 4, "cpeum": 3, "lss": 3, "cff": 1, "uma": 1}
pr_hygiene, pr_alternatives = parches["hygiene_patches"], parches["design_alternatives"]
assert all(p["tier"] == "higiene_univoca" for p in pr_hygiene) and all(p["tier"] == "alternativa_diseno" for p in pr_alternatives)
PR_HYGIENE, PR_ALTERNATIVES, PR_TOTAL = len(pr_hygiene), len(pr_alternatives), len(pr_hygiene) + len(pr_alternatives)
assert (PR_HYGIENE, PR_ALTERNATIVES, PR_TOTAL) == (15, 10, 25)
assert Counter(p["subgroup"] for p in pr_hygiene) == parches["hygiene_by_subgroup"]
assert len({p["id"] for p in pr_hygiene + pr_alternatives}) == PR_TOTAL
assert all(isinstance(p["lean_verified"], bool) and p["lean_verified"] == (p["lean_ref"] is not None) for p in pr_hygiene)
assert all(all(p.get(k) for k in ("texto_vigente_ref", "texto_vigente", "redaccion_opcion_a", "redaccion_opcion_b")) for p in pr_alternatives)
# a proposal that cites this module must cite one of its eleven theorems
pr_refs = [p["lean_ref"] for p in pr_hygiene + pr_alternatives if p.get("lean_ref")]
assert all(re.fullmatch(r"MxLaw\.\w+\.\w+", ref) for ref in pr_refs), pr_refs
assert all(ref.rsplit(".", 1)[1] in PARCHES_THEOREMS for ref in pr_refs if ref.startswith("MxLaw.ParchesVerificados.")), pr_refs
assert all(p["lean_ref"].startswith("MxLaw.ParchesVerificados.") for p in pr_alternatives)
for ref in pr_refs:
    module, theorem = ref.split(".")[1:]
    assert module in FORMAL_MODULES and f"theorem {theorem}" in (root / f"MxLaw/{module}.lean").read_text("utf8"), ref

# filter order (most proposals first) and short names of the seven law groups; the long label of each
# group comes from the JSON
PR_LAWS = [
    ("cnpp", "CNPP"), ("lisr", "ISR y Subsidio"), ("lamp", "Ley de Amparo"), ("cpeum", "Constitución"),
    ("lss", "Seguridad social · LSS e ISSSTE"), ("cff", "Código Fiscal"), ("uma", f"Desindexación UMA · {UMA_SCAN_LAWS} leyes"),
]
pr_groups = {key: {"short": short, "hygiene": [], "alternatives": []} for key, short in PR_LAWS}
for p in pr_hygiene:
    pr_groups[p["law_group"]]["hygiene"].append(p)
for p in pr_alternatives:
    pr_groups[p["law_group"]]["alternatives"].append(p)
for key, g in pr_groups.items():
    (g["label"],) = {p["law_group_label"] for p in g["hygiene"] + g["alternatives"]}
    assert len(g["hygiene"]) + len(g["alternatives"]) == parches["proposals_by_law_group"][key], key
assert [(len(g["hygiene"]), len(g["alternatives"])) for g in pr_groups.values()] == [(7, 1), (0, 5), (4, 0), (2, 1), (0, 3), (1, 0), (1, 0)]
assert [g["label"] for g in pr_groups.values()] == [
    "CNPP", "ISR y Subsidio", "Ley de Amparo", "Constitución (CPEUM)", "Seguridad social (LSS e ISSSTE)", "Código Fiscal (CFF)",
    f"Desindexación UMA ({UMA_SCAN_LAWS} leyes)"]
pr_sizes = [len(g["hygiene"]) + len(g["alternatives"]) for g in pr_groups.values()]
assert pr_sizes == sorted(pr_sizes, reverse=True) == [8, 5, 4, 3, 3, 1, 1] and set(pr_groups) == set(parches["proposals_by_law_group"])
# the one proposal that spans many laws quotes a single example article and carries the totals of the UMA scan
(pr_uma,) = pr_groups["uma"]["hygiene"]
assert (pr_uma["law_id"], pr_uma["articles"]) == ("lgs", ["article:421"])
assert f"{UMA_SCAN_ARTICLES} artículos" in pr_uma["title_es"] and f"{UMA_SCAN_LAWS} leyes" in pr_uma["law_name"]
assert f"({UMA_SCAN_FEDERAL} leyes federales y {UMA_SCAN_STATE} leyes estatales)" in pr_uma["title_es"]
assert f"{UMA_SCAN_ARTICLES} artículos vigentes en {UMA_SCAN_LAWS} ordenamientos" in pr_uma["rationale_es"]

# Before and after, view 1: the 2026 subsidio as a linear phase-out (ParchesVerificados, section 2)
phaseout_width = lean_nat(parches_src, "phaseoutWidth")
assert "def subsidyPhaseoutEnd : Nat := MxLaw.IsrTarifas.subsidyLimit2026 + phaseoutWidth" in parches_src
phaseout_end = subsidy_limit + phaseout_width
assert (phaseout_width, phaseout_end) == (150000, 1299266) and f"{phaseout_end} ≤ g" in parches_src
for definition in (
    "  if g ≤ MxLaw.IsrTarifas.subsidyLimit2026 then\n    MxLaw.IsrTarifas.flatSubsidy2026\n  else if g < subsidyPhaseoutEnd then\n"
    "    (MxLaw.IsrTarifas.flatSubsidy2026 * (subsidyPhaseoutEnd - g)) / phaseoutWidth\n  else\n    0\n",
    "def netIsrWithPhaseout (g : Nat) : Nat :=\n  MxLaw.IsrTarifas.grossIsrCentavos g - subsidyPhaseout2026 g\n",
    "def netPayWithPhaseout (g : Nat) : Nat :=\n  g - netIsrWithPhaseout g\n",
):
    assert definition in parches_src, definition


def subsidy_phaseout(g):
    if g <= subsidy_limit:
        return flat_subsidy
    return flat_subsidy * (phaseout_end - g) // phaseout_width if g < phaseout_end else 0


def net_pay_phaseout(g):
    return g - max(isr_tariff(g) - subsidy_phaseout(g), 0)


for statement, value in (
    (f"MxLaw.IsrTarifas.netPayWithSubsidy {subsidy_limit} = 1113690", net_pay(subsidy_limit)),
    (f"MxLaw.IsrTarifas.netPayWithSubsidy {step_gross} = 1060126", net_pay(step_gross)),
    (f"netPayWithPhaseout {subsidy_limit} = 1113690", net_pay_phaseout(subsidy_limit)),
    (f"netPayWithPhaseout {step_gross} = 1113690", net_pay_phaseout(step_gross)),
):
    assert has_statement(parches_src, statement), statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
assert f"(∀ g : Nat, {subsidy_limit} ≤ g → netPayWithPhaseout {subsidy_limit} ≤ netPayWithPhaseout g)" in parches_src
assert "(∀ g₁ g₂ : Nat, 1000000 ≤ g₁ → g₁ + 2 ≤ g₂ → g₂ ≤ 1400000 →\n      netPayWithPhaseout g₁ ≤ netPayWithPhaseout g₂)" in parches_src
PH_LO, PH_HI = 1000000, 1400000
# the window the chart draws, centavo by centavo: no gross from the limit up nets less than the limit
BA_SUB_X0, BA_SUB_X1 = 1080000, 1340000
assert PH_LO <= BA_SUB_X0 < subsidy_limit < first_break_even < phaseout_end < BA_SUB_X1 <= PH_HI
assert min(net_pay_phaseout(g) for g in range(subsidy_limit, BA_SUB_X1 + 1)) == net_pay(subsidy_limit)
assert all(net_pay_phaseout(g) == net_pay(g) for g in (BA_SUB_X0, subsidy_limit, phaseout_end, BA_SUB_X1))
assert (cliff_drop, dead_zone, net_pay_phaseout(step_gross) - net_pay_phaseout(subsidy_limit)) == (53564, 60103, 0)
assert (money(phaseout_width), money(phaseout_end)) == ("$1,500.00", "$12,992.66")
# the tariff changes bracket inside the window: each curve is straight on both sides of that centavo
(ba_kink,) = [b["upper"] for b in isr_brackets if b["upper"] is not None and BA_SUB_X0 < b["upper"] < BA_SUB_X1]
assert step_gross < ba_kink < phaseout_end


def ba_point(g, f):
    return {"g": g, "net": f(g)}


# Before and after, view 2: the employer's absorption of the worker quota at the minimum wage (LSS art. 36)
# fading over 500 pesos instead of ending on one centavo (ParchesVerificados, section 9)
lss36_width = lean_nat(parches_src, "lss36PhaseoutWidth")
assert "def lss36PhaseoutEnd : Nat := MxLaw.ImssNomina2026.smgMonthly30 + lss36PhaseoutWidth" in parches_src
lss36_end = smg_monthly + lss36_width
assert (lss36_width, lss36_end) == (50000, 995120)
assert "lss36PhaseoutWidth = 50000 := rfl" in parches_src and "lss36PhaseoutEnd = 995120 := rfl" in parches_src
for definition in (
    "def workerImssWithLss36Phaseout (g : Nat) : Nat :=\n  if g ≤ MxLaw.ImssNomina2026.smgMonthly30 then\n    0\n"
    "  else if g < lss36PhaseoutEnd then\n    (MxLaw.ImssNomina2026.workerImssMonthlyFromGross g *\n"
    "      (g - MxLaw.ImssNomina2026.smgMonthly30)) / lss36PhaseoutWidth\n  else\n"
    "    MxLaw.ImssNomina2026.workerImssMonthlyFromGross g\n",
    "def realNetPayWithLss36Phaseout (g : Nat) : Nat :=\n"
    "  g - MxLaw.IsrTarifas.netIsrWithSubsidy g - workerImssWithLss36Phaseout g\n",
):
    assert definition in parches_src, definition


def worker_imss_lss36(g):
    if g <= smg_monthly:
        return 0
    return worker_imss(g) * (g - smg_monthly) // lss36_width if g < lss36_end else worker_imss(g)


def real_net_lss36(g):
    return g - isr_withheld(g) - worker_imss_lss36(g)


for statement, value in (
    (f"MxLaw.ImssNomina2026.realNetPayMonthly {smg_monthly} = 931755", real_net(smg_monthly)),
    (f"MxLaw.ImssNomina2026.realNetPayMonthly {smg_step} = 908203", real_net(smg_step)),
    (f"realNetPayWithLss36Phaseout {smg_monthly} = 931755", real_net_lss36(smg_monthly)),
    (f"realNetPayWithLss36Phaseout {smg_step} = 931756", real_net_lss36(smg_step)),
):
    assert has_statement(parches_src, statement), statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
L36_LO, L36_HI = smg_monthly, subsidy_limit
for statement in (
    f"(∀ g : Nat, {L36_LO} ≤ g → g ≤ {L36_HI} → 931755 ≤ realNetPayWithLss36Phaseout g)",
    f"(∀ g₁ g₂ : Nat, {L36_LO} ≤ g₁ → g₁ + 4 ≤ g₂ → g₂ ≤ {L36_HI} →\n      realNetPayWithLss36Phaseout g₁ ≤ realNetPayWithLss36Phaseout g₂)",
    f"(∀ g₁ g₂ : Nat, {L36_LO} ≤ g₁ → g₁ ≤ g₂ → g₂ ≤ {L36_HI} →\n      realNetPayWithLss36Phaseout g₁ ≤ realNetPayWithLss36Phaseout g₂ + 2)",
):
    assert statement in parches_src, statement
# the same three claims re-checked centavo by centavo against the model, over the whole range of the theorem
l36_nets = [real_net_lss36(g) for g in range(L36_LO, L36_HI + 1)]
assert min(l36_nets) == l36_nets[0] == real_net(smg_monthly)
l36_peaks = list(itertools.accumulate(l36_nets, max))
assert all(net + 2 >= peak for net, peak in zip(l36_nets, l36_peaks))
assert all(net >= peak for net, peak in zip(l36_nets[4:], l36_peaks))
BA_L36_X0, BA_L36_X1 = 920000, 1020000
assert BA_L36_X0 < smg_monthly < imss_be1 < lss36_end < BA_L36_X1 <= L36_HI
assert all(real_net_lss36(g) == real_net(g) for g in (BA_L36_X0, smg_monthly, lss36_end, BA_L36_X1))
assert all(real_net_lss36(g) > real_net(g) for g in range(smg_step, lss36_end))
assert (imss_drop1, imss_dead1, real_net_lss36(smg_step) - real_net_lss36(smg_monthly)) == (23552, 27187, 1)
assert (money(lss36_width), money(lss36_end), money(imss_be1)) == ("$500.00", "$9,951.20", "$9,723.08")
# current law is straight on each side of the gross where the contribution base crosses three UMA
(l36_kink,) = [g for g in range(lss36_end, BA_L36_X1) if sbc_monthly(g) <= three_uma_monthly < sbc_monthly(g + 1)]
assert not any(BA_L36_X0 < b["upper"] < BA_L36_X1 for b in isr_brackets if b["upper"] is not None)
# the proposed curve bends (a quota that grows, times a share that grows): sampled every 25 pesos
L36_STEP = 2500
l36_curve = [ba_point(g, real_net_lss36) for g in range(smg_monthly, lss36_end + 1, L36_STEP)]
assert l36_curve[-1]["g"] == lss36_end and all(a["net"] < b["net"] for a, b in zip(l36_curve, l36_curve[1:]))

# Before and after, view 3: the annual RESICO rates applied to the excess of each band (section 3)
RM_BANDS = re.findall(r"if g ≤ (\d+) then\n    (?:(\d+) \+ )?\(\(?g(?: - (\d+)\))? \* (\d+)\) / 10000", parches_src)
RM_TOP = re.search(r"  else\n    (\d+) \+ \(\(g - (\d+)\) \* (\d+)\) / 10000\n\ndef resicoAnnualMarginalNet \(g : Nat\) : Nat :=\n  g - resicoAnnualMarginalTax g\n", parches_src)
rm_bands = [(int(cap), int(fee or 0), int(base or 0), int(bps)) for cap, fee, base, bps in RM_BANDS]
rm_top = tuple(int(v) for v in RM_TOP.groups())
# same thresholds and rates as LISR art. 113-F in MxLaw.Resico; each fixed fee is the tax at the band below
assert [(cap, bps) for cap, _, _, bps in rm_bands] == resico_bands["annual"] and rm_top[1:] == (resico_bands["annual"][-1][0], resico_top_bps)
assert [base for _, _, base, _ in rm_bands] == [0] + [cap for cap, _, _, _ in rm_bands[:-1]]


def resico_marginal_tax(g):
    for cap, fee, base, bps in rm_bands:
        if g <= cap:
            return fee + (g - base) * bps // 10000
    return rm_top[0] + (g - rm_top[1]) * rm_top[2] // 10000


def resico_marginal_net(g):
    return g - resico_marginal_tax(g)


assert all(resico_marginal_tax(cap) == nxt[1] for (cap, _, _, _), nxt in zip(rm_bands, rm_bands[1:] + [(0, rm_top[0])]))
rm_threshold = resico_top["annual"]["threshold"]
for statement, value in (
    (f"MxLaw.Resico.resicoAnnualNet .y2026 {rm_threshold} = 245000000", resico_net("annual", rm_threshold)),
    (f"MxLaw.Resico.resicoAnnualNet .y2026 {rm_threshold + 1} = 243750001", resico_net("annual", rm_threshold + 1)),
    (f"resicoAnnualMarginalNet {rm_threshold} = 245770000", resico_marginal_net(rm_threshold)),
    (f"resicoAnnualMarginalNet {rm_threshold + 1} = 245770001", resico_marginal_net(rm_threshold + 1)),
):
    assert has_statement(parches_src, statement), statement
    assert value == int(statement.rsplit("= ", 1)[1]), (statement, value)
assert "(∀ g₁ g₂ : Nat, g₁ ≤ g₂ → resicoAnnualMarginalNet g₁ ≤ resicoAnnualMarginalNet g₂)" in parches_src
BA_RS_X0, BA_RS_X1 = 248500000, 252000000
rm_be = resico_top["annual"]["be"]
assert resico_bands["annual"][-2][0] < BA_RS_X0 < rm_threshold < rm_be < BA_RS_X1 <= resico_ceiling[2026]
rm_gap = resico_marginal_net(rm_threshold) - resico_net("annual", rm_threshold)
assert (resico_top["annual"]["drop"], resico_top["annual"]["dead"], rm_gap) == (1249999, 1282050, 770000)
assert all(resico_marginal_net(g) > resico_net("annual", g) for g in (BA_RS_X0, rm_threshold, rm_threshold + 1, rm_be, BA_RS_X1))
rm_cliffs_now = len(resico_cliffs["annual"])
assert rm_cliffs_now == 4 and len(rm_bands) + 1 == 5

BA_COPY = {
    "subsidio": {
        "tab": "Subsidio 2026",
        "title": "Sueldo neto mensual según el sueldo bruto: subsidio vigente y desvanecimiento lineal",
        "x0": BA_SUB_X0, "x1": BA_SUB_X1, "xt0": 1100000, "xstep": 40000, "y0": 1020000, "y1": 1260000, "ystep": 40000,
        "mL": [58, 70], "compact": False,
        "top": ba_point(subsidy_limit, net_pay), "bottom": ba_point(step_gross, net_pay), "be": ba_point(first_break_even, net_pay),
        "runs": [
            {"a": ba_point(BA_SUB_X0, net_pay), "b": ba_point(subsidy_limit, net_pay), "tint": "stone"},
            {"a": ba_point(step_gross, net_pay), "b": ba_point(ba_kink, net_pay), "tint": "rose"},
            {"a": ba_point(ba_kink, net_pay), "b": ba_point(phaseout_end, net_pay), "tint": "rose"},
            {"a": ba_point(phaseout_end, net_pay), "b": ba_point(BA_SUB_X1, net_pay), "tint": "stone"},
        ],
        "prop": [ba_point(g, net_pay_phaseout) for g in (subsidy_limit, ba_kink, phaseout_end)],
        "join": ba_point(phaseout_end, net_pay_phaseout),
        "labels": {
            "drop": f"−{money(cliff_drop)}", "dead": f"Zona muerta vigente: {money(dead_zone)}", "dead_short": money(dead_zone),
            "join": f"El subsidio llega a $0 en {money(phaseout_end)}", "join_short": f"$0 en {money(phaseout_end)}",
        },
        "note": (
            f"Texto vigente: subsidio de {money(flat_subsidy)} completo hasta {money(subsidy_limit)} y de $0 desde un centavo más. "
            f"Propuesta (Opción A): el mismo subsidio baja en línea recta a lo largo de {money(phaseout_width)}, hasta {money(phaseout_end)}. "
            f"Fuera de ese tramo las dos curvas son la misma. En centavos enteros, un aumento de un solo centavo puede mover el neto un centavo "
            f"por redondeo; Lean demuestra que ningún aumento de dos centavos o más reduce el neto entre {pesos(PH_LO)} y {pesos(PH_HI)}."
        ),
        "callout": (
            f"<strong>Antes: un centavo de aumento cuesta {money(cliff_drop)}.</strong> Con el texto vigente, pasar de {money(subsidy_limit)} a "
            f"{money(step_gross)} de sueldo bruto retira el subsidio completo, y todo sueldo hasta {money(break_even_minus_1)} deja menos neto. "
            f"<strong>Después: la caída es de $0.00.</strong> Con el desvanecimiento lineal, Lean demuestra que ningún sueldo de {money(subsidy_limit)} "
            f"en adelante deja menos neto que {money(net_pay(subsidy_limit))}."
        ),
        "aria": (
            f"Sueldo neto mensual para sueldos brutos de {BA_SUB_X0 // 100:,} a {BA_SUB_X1 // 100:,} pesos, con dos curvas. Con el texto vigente "
            f"el neto cae de {money(net_pay(subsidy_limit))} a {money(net_pay(step_gross))} al pasar de {money(subsidy_limit)} a {money(step_gross)} "
            f"y no se recupera hasta {money(first_break_even)}. Con el desvanecimiento lineal, dibujado en línea azul punteada, el neto no cae: las dos curvas vuelven a "
            f"coincidir en {money(phaseout_end)}."
        ),
    },
    "lss36": {
        "tab": "IMSS salario mínimo (art. 36)",
        "title": "Neto real de bolsillo según el sueldo bruto mensual: cuota obrera vigente y desvanecimiento de $500",
        "x0": BA_L36_X0, "x1": BA_L36_X1, "xstep": 20000, "y0": 880000, "y1": 1000000, "ystep": 20000,
        "mL": [58, 70], "compact": False,
        "top": ba_point(smg_monthly, real_net), "bottom": ba_point(smg_step, real_net), "be": ba_point(imss_be1, real_net),
        "runs": [
            {"a": ba_point(BA_L36_X0, real_net), "b": ba_point(smg_monthly, real_net), "tint": "stone"},
            {"a": ba_point(smg_step, real_net), "b": ba_point(lss36_end, real_net), "tint": "rose"},
            {"a": ba_point(lss36_end, real_net), "b": ba_point(l36_kink, real_net), "tint": "stone"},
            {"a": ba_point(l36_kink, real_net), "b": ba_point(BA_L36_X1, real_net), "tint": "stone"},
        ],
        "prop": l36_curve,
        "join": ba_point(lss36_end, real_net_lss36),
        "labels": {
            "drop": f"−{money(imss_drop1)}", "dead": f"Zona muerta vigente: {money(imss_dead1)}", "dead_short": money(imss_dead1),
            "join": f"Cuota obrera completa desde {money(lss36_end)}", "join_short": f"Completa en {money(lss36_end)}",
        },
        "note": (
            f"Neto real de bolsillo: sueldo bruto menos ISR y menos cuota obrera del IMSS. Texto vigente (LSS art. 36): con el salario mínimo "
            f"exacto, {money(smg_monthly)} al mes, el patrón paga la cuota obrera; desde un centavo más, la paga completa el trabajador. "
            f"Propuesta (Opción A): la parte a cargo del trabajador crece en línea recta a lo largo de {money(lss36_width)}, hasta "
            f"{money(lss36_end)}. Fuera de ese tramo las dos curvas son la misma. Por el redondeo a centavos, Lean demuestra que ningún aumento "
            f"de cuatro centavos o más reduce el neto entre {money(L36_LO)} y {money(L36_HI)}, y que ninguno lo reduce más de dos centavos. "
            f"En ese tramo el patrón cubriría parte de la cuota; ese costo es parte de la decisión que corresponde al Congreso."
        ),
        "callout": (
            f"<strong>Antes: un centavo de aumento cuesta {money(imss_drop1)}.</strong> Con el texto vigente, pasar de {money(smg_monthly)} a "
            f"{money(smg_step)} de sueldo bruto deja de {money(real_net(smg_monthly))} a {money(real_net(smg_step))} de neto, y todo sueldo "
            f"hasta {money(imss_be1 - 1)} deja menos. <strong>Después: la caída es de $0.00.</strong> Con el desvanecimiento de "
            f"{money(lss36_width)}, ese mismo centavo deja {money(real_net_lss36(smg_step))}, y Lean demuestra que ningún sueldo de "
            f"{money(L36_LO)} a {money(L36_HI)} deja menos neto que {money(real_net(smg_monthly))}."
        ),
        "aria": (
            f"Neto real de bolsillo para sueldos brutos de {BA_L36_X0 // 100:,} a {BA_L36_X1 // 100:,} pesos al mes, con dos curvas. Con el "
            f"texto vigente el neto cae de {money(real_net(smg_monthly))} a {money(real_net(smg_step))} al pasar de {money(smg_monthly)} a "
            f"{money(smg_step)} y no se recupera hasta {money(imss_be1)}. Con el desvanecimiento, dibujado en línea azul punteada, el neto "
            f"no cae: las dos curvas vuelven a coincidir en {money(lss36_end)}."
        ),
    },
    "resico": {
        "tab": "RESICO anual",
        "title": "Ingreso neto anual en RESICO según lo facturado: tasa sobre el total y tasa sobre el excedente",
        "x0": BA_RS_X0, "x1": BA_RS_X1, "xt0": 249000000, "xstep": 1000000, "y0": 243000000, "y1": 248000000, "ystep": 1000000,
        "mL": [62, 86], "compact": True,
        "top": ba_point(rm_threshold, lambda g: resico_net("annual", g)),
        "bottom": ba_point(rm_threshold + 1, lambda g: resico_net("annual", g)),
        "be": ba_point(rm_be, lambda g: resico_net("annual", g)),
        "runs": [
            {"a": ba_point(BA_RS_X0, lambda g: resico_net("annual", g)), "b": ba_point(rm_threshold, lambda g: resico_net("annual", g)), "tint": "rose"},
            {"a": ba_point(rm_threshold + 1, lambda g: resico_net("annual", g)), "b": ba_point(BA_RS_X1, lambda g: resico_net("annual", g)), "tint": "rose"},
        ],
        "prop": [ba_point(g, resico_marginal_net) for g in (BA_RS_X0, rm_threshold, BA_RS_X1)],
        "join": None,
        "labels": {
            "drop": f"−{money(resico_top['annual']['drop'])}", "dead": f"Zona muerta vigente: {money(resico_top['annual']['dead'])}",
            "dead_short": money(resico_top["annual"]["dead"]),
        },
        "note": (
            f"Las dos curvas comparten la misma escala en pesos. Texto vigente: la tasa de cada tramo se aplica a todo el ingreso. Propuesta "
            f"(Opción A): las mismas cinco tasas, de {bps_pct(resico_bands['annual'][0][1])} a {bps_pct(resico_top_bps)}, se aplican solo al "
            f"excedente de cada tramo. La curva propuesta queda más arriba porque también cobra menos impuesto: {money(rm_gap)} menos al año con "
            f"ingresos de {money(rm_threshold)}. Ese efecto recaudatorio es parte de la decisión que corresponde al Congreso."
        ),
        "callout": (
            f"<strong>Antes: facturar un centavo más deja {money(resico_top['annual']['drop'])} menos.</strong> Con el texto vigente, al pasar de "
            f"{money(rm_threshold)} a {money(rm_threshold + 1)} la tasa de {bps_pct(resico_top_bps)} se aplica a todo el ingreso, y el neto no se "
            f"recupera hasta {money(rm_be)}. <strong>Después: la caída es de $0.00.</strong> Con la tasa sobre el excedente, Lean demuestra que "
            f"el ingreso neto nunca baja al facturar más, para cualquier monto."
        ),
        "aria": (
            f"Ingreso neto anual para ingresos de {BA_RS_X0 // 100:,} a {BA_RS_X1 // 100:,} pesos, con dos curvas en la misma escala. Con el texto "
            f"vigente el neto cae de {money(resico_net('annual', rm_threshold))} a {money(resico_net('annual', rm_threshold + 1))} al rebasar "
            f"{money(rm_threshold)} y no se recupera hasta {money(rm_be)}. Con la tasa sobre el excedente, dibujada en línea azul punteada, el neto sube sin caídas, de "
            f"{money(resico_marginal_net(BA_RS_X0))} a {money(resico_marginal_net(BA_RS_X1))}."
        ),
    },
}
ba_views = BA_COPY
for view in ba_views.values():
    points = [view["top"], view["bottom"], view["be"]] + [pt for r in view["runs"] for pt in (r["a"], r["b"])] + view["prop"]
    # the proposal is drawn apart from the crayon runs of current law; where the two meet, it starts and ends on them
    assert all(r["tint"] in ("rose", "stone") for r in view["runs"])
    ends = [r[k] for r in view["runs"] for k in "ab"]
    assert (view["prop"][0] in ends and view["prop"][-1] == view["join"] and view["join"] in ends) if view["join"] else "stone" not in {r["tint"] for r in view["runs"]}
    assert all(a["g"] < b["g"] and a["net"] <= b["net"] for a, b in zip(view["prop"], view["prop"][1:])), view["tab"]
    assert all(view["x0"] <= pt["g"] <= view["x1"] and view["y0"] < pt["net"] < view["y1"] for pt in points), view["tab"]
    assert (view["y1"] - view["y0"]) % view["ystep"] == 0 and (view["x1"] - view.get("xt0", view["x0"])) % view["xstep"] == 0
BA_DEFAULT = "subsidio"
assert list(ba_views) == ["subsidio", "lss36", "resico"]

# ---------------------------------------------------------------------------------------------
# Cards
# ---------------------------------------------------------------------------------------------

# confirmed_defects.csv is the published ledger of the same confirmed references
defect_rows = read_csv("faults/confirmed_defects.csv")
assert sorted((r["ref_key"], r["family"]) for r in defect_rows) == sorted((e["ref_key"], e["family"]) for g in fam_groups.values() for e in g)
# Level-1 closure: every fault row that cites another law has a verdict in the verifications
verified_keys = {e["ref_key"] for e in verifications}
for fault_kind in FAULT_GROUP:
    cross_rows = [r for r in read_csv(f"faults/{fault_kind}.csv") if r["target_law_id"] != r["law_id"]]
    assert len(cross_rows) == summary[f"cross_law_{fault_kind}"] and all(r["ref_key"] in verified_keys for r in cross_rows), fault_kind
STATE_JURISDICTIONS = len({r["jurisdiction"] for r in laws.values() if r["level"] == "estatal"})
assert STATE_JURISDICTIONS == 32

card_groups = defaultdict(list)
# hosts first, so a merged card opens with the entries of the family that names it
for fam, group in sorted(fam_groups.items(), key=lambda kv: kv[0] in CARD_MERGE):
    card_groups[CARD_MERGE.get(fam, fam)].extend(group)
assert set(CARD_MERGE) <= set(fam_groups) and not set(CARD_MERGE) & set(CARD_MERGE.values())
assert all(card_groups[host][0]["family"] == host for host in CARD_MERGE.values())

# --- readable names and numbers for the synthesized cards -----------------------------------
LAW_GENDER = {"Código": "m", "Reglamento": "m", "Estatuto": "m", "Decreto": "m", "Ley": "f", "Constitución": "f"}
SAME_LAW = {"Código": "del mismo código", "Reglamento": "del mismo reglamento", "Estatuto": "del mismo estatuto",
            "Decreto": "del mismo decreto", "Ley": "de la misma ley", "Constitución": "de la misma constitución"}
GAZETTES = {"D.O.F.": "el DOF", "P.O.": "el Periódico Oficial", "B.O.": "el Boletín Oficial", "G.O.": "la Gaceta Oficial"}
MONTH_NUMBER = {m.upper(): n for n, m in enumerate(MONTHS, 1)}
# what each fault_kind of generate.py points at, and the filter it belongs to
FAULT_SHAPE = {
    "repealed_targets": ("article", "repealed"),
    "repealed_fracciones": ("fraction", "repealed"),
    "unresolved": ("article", "missing"),
    "missing_fracciones": ("fraction", "missing"),
}
assert {k: v[1] for k, v in FAULT_SHAPE.items()} == FAULT_GROUP


def law_name(law_id):
    # laws.csv short titles, minus the capture suffixes: «(Campeche)», «, Número 499», a mis-cased «Ii»
    name = re.sub(r"\s*\(([^)]+)\)$", r" de \1", laws[law_id]["short_title"])
    name = re.sub(r", Número \d+$", "", name).replace(" Ii ", " II ")
    assert name.split()[0] in LAW_GENDER, (law_id, name)
    return name


def law_brief(law_id):
    # headline form: without the «en Materia de…» tail of a regulation
    return re.split(r",? en Materia de ", law_name(law_id))[0]


def with_article(name, cap=False):
    art = {"m": "el", "f": "la"}[LAW_GENDER[name.split()[0]]]
    return f"{art.capitalize() if cap else art} {name}"


def contract(text):
    return re.sub(r"\b([Dd])e el ", r"\1el ", re.sub(r"\ba el ", "al ", text))


def key_label(key):
    # "163-ter" → "163 Ter", "45-k" → "45-K", "9o" → "9o.", "114-quater" → "114 Quáter"
    head, *tail = key.split("-")
    assert re.fullmatch(r"\d+o?", head), key
    label = head + "." if head.endswith("o") else head
    for part in tail:
        label += f"-{part.upper()}" if len(part) == 1 or part.isdigit() else " " + {"quater": "Quáter"}.get(part, part.capitalize())
    return label


def key_order(key):
    return (int(re.match(r"\d+", key).group()), key)


def roman(numeral):
    vals = [{"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}[c] for c in numeral]
    return sum(-v if v < nxt else v for v, nxt in zip(vals, vals[1:] + [0]))


def repeal_date(entry):
    # the gazette and date of the repeal, as the verification quotes them from the consolidated text
    text = entry["target_finding"] + " " + entry["summary"]
    m = re.search(r"DEROGAD[OA][^()]*?(D\.O\.F\.|P\.O\.|B\.O\.|G\.O\.) (\d{1,2}) DE ([A-ZÁÉÍÓÚ]+) DE (\d{4})\)", text)
    if m:
        return GAZETTES[m.group(1)], int(m.group(2)), MONTH_NUMBER[m.group(3)], int(m.group(4))
    m = re.search(r"derogad[oa][^()]*\((D\.O\.F\.|P\.O\.|B\.O\.|G\.O\.) (\d{2})/(\d{2})/(\d{4})\)", text)
    if m:
        return GAZETTES[m.group(1)], int(m.group(2)), int(m.group(3)), int(m.group(4))
    return None


def targets_phrase(targets, shape, owner, short=False):
    # targets: {cited_key: [fractions]} in key order; owner: "su" for the citing law itself, or "de la Ley…"
    art, arts = ("art.", "arts.") if short else ("artículo", "artículos")
    own = owner == "su"
    tail = "" if own or not owner else " " + owner
    if shape == "article":
        keys = [key_label(k) for k in targets]
        if len(keys) == 1:
            return (f"su {art} {keys[0]}" if own else f"el {art} {keys[0]}") + tail
        return (f"sus {arts} " if own else f"los {arts} ") + spanish_list(keys) + tail
    parts = []
    for key, fracs in targets.items():
        of = f"de su {art} {key_label(key)}" if own else f"del {art} {key_label(key)}"
        parts.append((f"la fracción {fracs[0]} " if len(fracs) == 1 else f"las fracciones {spanish_list(fracs)} ") + of)
    return (parts[0] if len(parts) == 1 else spanish_list(parts)) + tail


def clean_quote(entry):
    # the verification keeps a window of the citing text: show the line that names the target, cut on whole words
    lines = [" ".join(line.split()) for line in entry["citing_quote"].splitlines() if line.strip()]
    number = re.match(r"\d+", entry["cited_key"]).group()
    line = next((ln for ln in lines if re.search(rf"\b{number}\b", ln)), max(lines, key=len))
    if not re.search(r"[.;:,)»]$", line):
        line = line.rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return line if line[0].isupper() or not line[0].isalpha() else "…" + line


def clean_finding(text):
    # target_finding of a nonexistent target explains what the official text holds instead; the page
    # shows it once the corpus identifiers are replaced by names. Returns None when any is left.
    text = re.sub(r"^Defecto confirmado[^:]*:\s*", "", " ".join(text.split()))
    text = re.sub(r";?\s*verificado también en [^);]*", "", text)
    m = re.match(r"([a-z0-9]+(?:-[a-z0-9]+)*) (?:article:(\S+) )?\([^)]*\) ", text)
    if m and m.group(1) in laws:
        subject = with_article(law_name(m.group(1)))
        subject = f"el art. {key_label(m.group(2))} de {subject}" if m.group(2) else subject
        text = subject + " " + text[m.end():]
    text = re.sub(r"article:(\d+o?(?:-[a-z0-9]+)*)", lambda k: "el art. " + key_label(k.group(1)), text)
    text = contract(re.sub(r"'([^']*)'", r"«\1»", text))
    if re.search(r"article:|\.json|[a-z]{3,}-[a-z]{3,}", text):
        return None
    text = text[0].upper() + text[1:]
    return text if text.endswith(".") else text + "."


def synthesized_card(law_id, target_law_id, fault_kind, items):
    shape, kind = FAULT_SHAPE[fault_kind]
    name, same = law_name(law_id), law_id == target_law_id
    noun = name.split()[0]
    feminine = shape == "fraction"
    targets = defaultdict(list)
    for i in sorted(items, key=lambda i: key_order(i["cited_key"])):
        frac = i.get("cited_fraccion") if shape == "fraction" else None
        assert (frac is not None) == (shape == "fraction"), i["ref_key"]
        if frac not in targets[i["cited_key"]]:
            targets[i["cited_key"]].append(frac)
    for fracs in targets.values():
        fracs.sort(key=lambda f: roman(f) if f else 0)
    n_targets = sum(len(f) for f in targets.values())
    plural = n_targets > 1
    units = sorted({i["unit_id"] for i in items}, key=lambda u: key_order(u.split(":", 1)[1]))
    assert all(u.startswith("article:") for u in units), units
    unit_labels = [key_label(u.split(":", 1)[1]) for u in units]
    owner = "su" if same else contract("de " + with_article(law_name(target_law_id)))
    owner_brief = "su" if same else contract("de " + with_article(law_brief(target_law_id)))
    if name.startswith(contract("Reglamento de " + with_article(law_name(target_law_id)))):
        # a regulation citing its own statute: the headline does not repeat the statute's name
        owner_brief = "de la ley que reglamenta"

    dates = {}
    if kind == "repealed":
        for i in items:
            dates.setdefault(repeal_date(i), []).append(i)
    years = sorted({d[3] for d in dates if d})
    ending = ("as" if feminine else "os") if plural else ("a" if feminine else "o")
    if kind == "repealed":
        when = f" en {years[0]}" if len(years) == 1 and None not in dates else ""
        headline_tail = f", derogad{ending}{when}"
        tag = {("article", False): "Artículo derogado", ("article", True): "Artículos derogados",
               ("fraction", False): "Fracción derogada", ("fraction", True): "Fracciones derogadas"}[shape, plural]
    else:
        headline_tail = ", que no existen" if plural else ", que no existe"
        tag = {("article", False): "Artículo inexistente", ("article", True): "Artículos inexistentes",
               ("fraction", False): "Fracción inexistente", ("fraction", True): "Fracciones inexistentes"}[shape, plural]
    headline = contract(f"{with_article(law_brief(law_id), cap=True)} remite a {targets_phrase(targets, shape, owner_brief)}") + headline_tail

    subject = f"El artículo {unit_labels[0]}" if len(units) == 1 else f"Los artículos {spanish_list(unit_labels)}"
    verb = "remite" if len(units) == 1 else "remiten"
    cited = targets_phrase(targets, shape, "" if same else owner) + (" " + SAME_LAW[noun] if same else "")
    takeaway = contract(f"{subject} {verb} a {cited}.")
    that = {("article", False): "ese artículo", ("article", True): "esos artículos",
            ("fraction", False): "esa fracción", ("fraction", True): "esas fracciones"}[shape, plural]
    if kind == "repealed":
        if len(years) == 1 and None not in dates:
            takeaway += f" La remisión no se actualizó cuando {that} se {'derogaron' if plural else 'derogó'}, en {years[0]}."
        elif years and None not in dates:
            takeaway += f" La remisión no se actualizó cuando {that} se derogaron, entre {years[0]} y {years[-1]}."
        else:
            takeaway += f" En el texto vigente, {that} {'aparecen' if plural else 'aparece'} como derogad{ending}."
        sentences = []
        for date, dated in sorted(dates.items(), key=lambda kv: (kv[0] is None, kv[0][3:0:-1] if kv[0] else ())):
            sub = defaultdict(list)
            for i in sorted(dated, key=lambda i: key_order(i["cited_key"])):
                frac = i.get("cited_fraccion") if shape == "fraction" else None
                if frac not in sub[i["cited_key"]]:
                    sub[i["cited_key"]].append(frac)
            many = sum(len(f) for f in sub.values()) > 1
            what = targets_phrase(sub, shape, "", short=True).split(" ", 1)[1]
            what = what[0].upper() + what[1:]
            done = "derogad" + (("as" if feminine else "os") if many else ("a" if feminine else "o"))
            sentences.append(
                f"{what} {done} en {date[0]} del {date[1]} de {MONTHS[date[2] - 1]} de {date[3]}." if date
                else f"{what} {done} en el texto vigente.")
        reality = " ".join(sentences)
    else:
        takeaway += f" {that.capitalize()} no {'figuran' if plural else 'figura'} en el texto vigente."
        findings = []
        for i in items:
            finding = clean_finding(i["target_finding"])
            if finding and finding not in findings:
                findings.append(finding)
        what = targets_phrase(targets, shape, "", short=True).split(" ", 1)[1]
        reality = " ".join(findings) if findings and all(clean_finding(i["target_finding"]) for i in items) else (
            f"El texto vigente no contiene {'las' if feminine else 'los'} {what}." if plural
            else f"El texto vigente no contiene {'la' if feminine else 'el'} {what}.")
    return {
        "family": "+".join(sorted({i["family"] for i in items})),
        "level": {"federal": "federal", "estatal": "state"}[laws[law_id]["level"]],
        "kind": kind,
        "jurisdiction": laws[law_id]["jurisdiction"],
        "tag": tag,
        "count": len(items),
        "count_noun": "remisiones",
        "headline": headline,
        "takeaway": takeaway,
        "where": f"{name}, {'art.' if len(units) == 1 else 'arts.'} {spanish_list(unit_labels) if len(units) > 1 else unit_labels[0]}",
        "quote": clean_quote(items[0]),
        "reality": reality,
        "synthesized": True,
        "_items": list(items),
    }


cards = []
for fam in EDITORIAL_ORDER:
    if fam == "cff_82_orphan_sanctions":
        xiii, xv = orphans["XIII"], orphans["XV"]
        cards.append({
            "family": fam,
            "level": "federal",
            "kind": "repealed",
            "jurisdiction": "Federal",
            "tag": "Multas sin infracción",
            "count": len(orphans),
            "count_noun": "multas",
            "headline": f"El Código Fiscal conserva multas de hasta {xv['hi']} para dos infracciones derogadas en {CFF_REPEAL_YEAR}",
            "takeaway": f"El artículo 82 multa las fracciones XIII ({xiii['lo']} a {xiii['hi']}) y XV ({xv['lo']} a {xv['hi']}) del artículo 81. Las dos fracciones se derogaron en diciembre de {CFF_REPEAL_YEAR} y sus montos se han seguido actualizando por inflación.",
            "where": "Código Fiscal de la Federación, art. 82, fracciones XIII y XV",
            "quote": f"De {xv['lo']}.00 a {xv['hi']}.00, para la establecida en la fracción XV.",
            "reality": f"Fracciones XIII y XV del art. 81 derogadas en el DOF del {CFF_REPEAL_DATE}.",
            "_items": [
                {
                    "law_id": "cff", "unit_id": "article:82", "target_law_id": "cff",
                    "cited_key": "81", "cited_fraccion": frac, "fault_kind": "orphan_sanction",
                    "verified_date": level0["audit_date"], "family": fam,
                }
                for frac in ("XIII", "XV")
            ],
        })
        continue
    items = card_groups[fam]
    assert items, fam
    levels = {laws[i["law_id"]]["level"] for i in items}
    kinds = {FAULT_GROUP[i["fault_kind"]] for i in items}
    assert len(levels) == 1 and len(kinds) == 1, (fam, levels, kinds)
    level = {"federal": "federal", "estatal": "state"}[levels.pop()]
    places = sorted({laws[i["law_id"]]["jurisdiction"] for i in items})
    fmt = {"n": len(items), "units": len({(i["law_id"], i["unit_id"]) for i in items})}
    fmt["n_word"] = NUMBER_WORD.get(fmt["n"], str(fmt["n"])).lower()
    official = sorted({d for i in items for text in i["official_dates"] for d in re.findall(r"\d{4}-\d{2}-\d{2}", text)})
    if len(official) == 1:
        y, m, d = (int(part) for part in official[0].split("-"))
        fmt.update({"date": f"{d} de {MONTHS[m - 1]} de {y}", "month_year": f"{MONTHS[m - 1]} de {y}", "year": y})
    if len(places) > 1:
        # one family spread over several state codes: the pill counts them instead of naming one
        assert level == "state", fam
        fmt.update({"states": spanish_list(places), "states_n": NUMBER_WORD[len(places)].lower(), "states_word": NUMBER_WORD[len(places)]})
        repeal_years = sorted(int(re.search(r"(\d{4})-\d{2}-\d{2}", d).group(1)) for i in items for d in i["official_dates"])
        if repeal_years:
            fmt.update({"y0": repeal_years[0], "y1": repeal_years[-1]})
        jurisdiction = f"{len(places)} estados"
    else:
        jurisdiction = places[0]
    raw = dict(EDITORIAL_COPY[fam])
    evidence = raw.pop("evidence", [])
    quote_unit, quote_key = raw.pop("quote_unit", None), raw.pop("quote_key", None)
    copy = {k: v.format(**fmt) for k, v in raw.items()}
    quote_law = copy.pop("quote_law", items[0]["law_id"])
    quoted = next(
        i for i in items
        if i["law_id"] == quote_law and quote_unit in (None, i["unit_id"]) and quote_key in (None, i["cited_key"])
    )
    record = " ".join(i["target_finding"] + " " + i["summary"] for i in items)
    assert all(needle in record for needle in evidence), (fam, [n for n in evidence if n not in record])
    cards.append({
        "family": fam,
        "level": level,
        "kind": kinds.pop(),
        "jurisdiction": jurisdiction,
        "count": len(items),
        "count_noun": "remisiones",
        # the v12 verifications keep a window of the citing text instead of a trimmed sentence
        "quote": clean_quote(quoted) if fam in V12_FAMILIES else quoted["citing_quote"],
        "_items": list(items),
        **copy,
    })
assert len(cards) == len(EDITORIAL_ORDER) and set(EDITORIAL_COPY) | {"cff_82_orphan_sanctions"} == set(EDITORIAL_ORDER)
assert set(EDITORIAL_COPY) <= set(card_groups), set(EDITORIAL_COPY) - set(card_groups)
N_CURATED = len(cards)

# Every confirmed family without curated copy: one card per citing law, cited law and kind of fault,
# written from the fields of its verification entries. Federal instruments first, then states by name.
tail_groups = defaultdict(list)
for fam in sorted(set(card_groups) - set(EDITORIAL_COPY)):
    for i in card_groups[fam]:
        tail_groups[i["law_id"], i["target_law_id"], i["fault_kind"]].append(i)
tail_cards = [synthesized_card(*key, items) for key, items in tail_groups.items()]
tail_cards.sort(key=lambda c: (c["level"] != "federal", c["jurisdiction"], c["where"], c["kind"], c["headline"]))
cards += tail_cards
assert len({c["family"] for c in cards}) == len(cards)
# the featured view opens the page: its own order first, every other card after it
cards.sort(key=lambda c: FEATURED_ORDER.index(c["family"]) if c["family"] in FEATURED else len(FEATURED_ORDER))
assert [c["family"] for c in cards[:len(FEATURED_ORDER)]] == FEATURED_ORDER

confirmed_total = summary["confirmed_defects"] + len(orphans)
# holds for any corpus: every confirmed reference sits in exactly one card
assert confirmed_total == sum(c["count"] for c in cards), confirmed_total
N_FAMILIES = len(fam_groups) + 1
N_TAIL_FAMILIES = len(set(card_groups) - set(EDITORIAL_COPY))
assert summary["confirmed_defect_families"] == len(fam_groups) == len(EDITORIAL_COPY) + len(CARD_MERGE) + N_TAIL_FAMILIES
# this edition: 222 structural references in 100 families plus the 2 orphan CFF fines; 49 curated cards
# and one synthesized card for each remaining pair of citing and cited law
assert (summary["confirmed_defects"], len(defect_rows), len(fam_groups), N_FAMILIES) == (222, 222, 100, 101)
assert (summary["laws"], confirmed_total, N_CURATED, len(cards)) == (758, 224, 49, 49 + len(tail_cards)), (confirmed_total, N_CURATED, len(cards))
assert (summary["federal_laws"], summary["state_laws"], summary["articles"]) == (462, 296, 247266)
assert Counter(r["level"] for r in laws.values()) == {"federal": summary["federal_laws"], "estatal": summary["state_laws"]}
assert sum(int(r["articles"]) for r in laws.values()) == summary["articles"]
assert (summary["references"], summary["references_intra_law"], summary["references_cross_law"]) == (64410, 49518, 14892)
assert summary["references_intra_law"] + summary["references_cross_law"] == summary["references"]
assert (summary["units_with_hierarchy"], summary["distinct_sections"]) == (246026, 31221) and summary["units_with_hierarchy"] <= summary["articles"]
assert (summary["transitorios"], summary["definitions"], summary["apartado_qualified_units"]) == (37389, 6399, 41)
assert sum(int(r["transitorios"]) for r in laws.values()) == summary["transitorios"]
l1_cards = {c["family"]: c for c in cards if c["family"] in L1_FAMILIES}
assert [(f, l1_cards[f]["level"], l1_cards[f]["kind"], l1_cards[f]["count"], f in FEATURED) for f in L1_FAMILIES] == [
    ("guanajuato_constitucion_art66_art85_ii", "state", "repealed", 1, True),
    ("campeche_constitucion_art71_57bis", "state", "missing", 1, True),
    ("rlfppi_lfppi_405", "federal", "repealed", 2, True),
    ("colima_movilidad_art305_279_vii", "state", "missing", 1, False),
    ("sinaloa_hacienda_muni_art19_15_ii", "state", "repealed", 2, False),
]
assert {c["family"]: c["count"] for c in cards if c["family"] in CARD_MERGE.values()} == {
    "rlan_stale_lan_27": 6, "rglv_stale_lgv_175_177": 7, "sinaloa_hacienda_muni_art19_15_ii": 2,
    "lge_to_cpeum": 4, "sonora_constitucion_to_cpeum": 2, "tabasco_constitucion_art_61": 2, "cff_to_lisr": 7}
assert len(V4_FAMILIES) == 12 and all(len(fam_groups[f]) == 1 and "{date}" in EDITORIAL_COPY[f]["reality"] for f in V4_FAMILIES)
v4_cards = [c for c in cards if c["family"] in V4_FAMILIES]
assert all(c["level"] == "state" for c in v4_cards) and sorted(c["kind"] for c in v4_cards) == ["missing"] * 5 + ["repealed"] * 7
v12_cards = {c["family"]: c for c in cards if c["family"] in V12_FAMILIES}
assert [(v12_cards[f]["level"], v12_cards[f]["count"], f in FEATURED) for f in V12_FAMILIES] == [
    ("federal", 4, True), ("state", 2, True), ("state", 2, True), ("federal", 7, True), ("federal", 1, True),
    ("federal", 8, False), ("federal", 1, False)]
assert all(c["kind"] == "repealed" and "evidence" in EDITORIAL_COPY[f] for f, c in v12_cards.items())
assert summary["fraction_references_checked"] == 12032
n_featured = sum(c["family"] in FEATURED for c in cards)
n_federal = sum(c["level"] == "federal" for c in cards)
n_state = sum(c["level"] == "state" for c in cards)
n_repealed = sum(c["kind"] == "repealed" for c in cards)
n_missing = sum(c["kind"] == "missing" for c in cards)
assert n_featured == len(FEATURED) == 16 and n_federal + n_state == n_repealed + n_missing == len(cards)
# no synthesized card may show a corpus identifier or an unfinished sentence
for c in tail_cards:
    text = " ".join(c[k] for k in ("headline", "takeaway", "where", "reality"))
    assert not re.search(r"article:|[a-z]{3,}-[a-z]{3,}|\bNone\b|  ", text), (c["family"], text)
    assert c["reality"].endswith(".") and c["takeaway"].endswith(".") and c["quote"], c["family"]
# distinct instruments that carry at least one confirmed defect (the CFF is one of them)
n_instruments = len({i["law_id"] for items in fam_groups.values() for i in items} | {"cff"})
assert "cff" in laws

esc = html.escape


def card_html(c):
    featured = c["family"] in FEATURED
    count = f'<span class="count">{c["count"]} {c["count_noun"]}</span>' if c["count"] > 1 else ""
    return (
        f'<article class="card" data-level="{c["level"]}" data-kind="{c["kind"]}" data-featured="{str(featured).lower()}"'
        f'{"" if featured else " hidden"}>'
        f'<p class="card-top"><span class="tag">{esc(c["tag"])}</span>'
        f'<span class="where-pill">{esc(c["jurisdiction"])}</span>{count}</p>'
        f'<h3>{esc(c["headline"])}</h3>'
        f'<p class="card-body">{esc(c["takeaway"])}</p>'
        f'<blockquote lang="es">«{esc(c["quote"])}»</blockquote>'
        f'<dl><div><dt>Dónde</dt><dd>{esc(c["where"])}</dd></div>'
        f'<div><dt>Estado actual</dt><dd>{esc(c["reality"])}</dd></div></dl>'
        f"</article>"
    )


payload = {
    "years": years,
    "ordinary": [ordinary[y] for y in years],
    "cuarto": [cuarto[y] for y in years],
    "literal": literal_path,
    "jornada": jornada,
    "isr": {
        "x0": ISR_X0, "x1": ISR_X1, "xstep": ISR_XSTEP, "y0": ISR_Y0, "y1": ISR_Y1, "ystep": ISR_YSTEP,
        **isr_points,
        "labels": ISR_LABELS,
        "views": ISR_VIEWS,
        "presets": isr_presets,
        "initial": ISR_DEFAULT,
    },
    "nomina": {
        "x0": NOM_X0, "x1": NOM_X1, "xstep": NOM_XSTEP, "y0": NOM_Y0, "y1": NOM_Y1, "ystep": NOM_YSTEP,
        **nom_points,
        "cliffs": nom_cliffs,
        "presets": nom_presets,
        "initial": NOM_DEFAULT,
    },
    "resico": {"views": resico_views, "initial": RESICO_DEFAULT},
    "aguinaldo": {"views": agui_views, "initial": AGUI_DEFAULT},
    "liq": {"views": liq_views, "initial": LIQ_DEFAULT},
    "pen": pen_payload,
    "frontera": {
        "salto": salto_chart,
        "juris": {"views": juris_views, "initial": JURIS_DEFAULT, "pick": JL_DEFAULT_PICK},
        "linter": {"views": linter_views, "initial": LINTER_DEFAULT},
    },
    "organs": organ_rows,
    "a54": {
        "chamber": chamber, "two_thirds": two_thirds, "parties": coalition,
        "seats": coalition_seats, "cap": coalition_cap, "gap": seat_gap, "pct": coalition_pct,
        "margin": margin_seats,
    },
    "tiles": cff_tiles,
    "orphans": orphans,
    "repeal_date": CFF_REPEAL_DATE,
    "rmf_year": CFF_RMF_YEAR,
    "parches": {"views": ba_views, "initial": BA_DEFAULT},
}
data_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

