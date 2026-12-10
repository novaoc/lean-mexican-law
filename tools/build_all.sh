#!/usr/bin/env bash
# Memory-safe, size-tiered full build of all Lean 4 modules.
# Usage: ./tools/build_all.sh [max_big_jobs] [max_med_jobs] [max_small_jobs]
set -euo pipefail

BIG_J="${1:-1}"
MED_J="${2:-2}"
SMALL_J="${3:-3}"
LAKE="${LAKE:-lake}"

START_TS=$(date +%s)

echo "[1/5] Building core & Level-2/3 proof modules..."
CORE_MODS=(MxLaw.Basic MxLaw.Jornada2027 MxLaw.IsrTarifas MxLaw.ImssNomina2026 MxLaw.Resico MxLaw.AguinaldoPtu2026 MxLaw.LiquidacionLft MxLaw.Art54Pluris MxLaw.CffArt81_82 MxLaw.ErrorDeSaltoScjn MxLaw.JurisprudenciaLaboral MxLaw.BillLinter MxLaw.CpeumAuditoria MxLaw.PensionesLss2030 MxLaw.AmparoAuditoria MxLaw.CnppAuditoria MxLaw.ParchesVerificados MxLaw.Mutation MxLaw.SalarioMinimoCascada MxLaw.RentaCdmx)
"$LAKE" build "${CORE_MODS[@]}"

big_mods=()
med_mods=()
small_mods=()
while IFS= read -r f; do
  sz=$(stat -c%s "$f")
  mod="MxLaw.Gen.$(basename "$f" .lean)"
  if (( sz >= 200000 )); then
    big_mods+=("$mod")
  elif (( sz >= 80000 )); then
    med_mods+=("$mod")
  else
    small_mods+=("$mod")
  fi
done < <(find MxLaw/Gen -maxdepth 1 -name 'L_*.lean' | sort)

echo "[2/5] Building ${#big_mods[@]} large modules (>=200 KB) with ${BIG_J} parallel jobs..."
if (( ${#big_mods[@]} > 0 )); then
  printf '%s\n' "${big_mods[@]}" | xargs -P "$BIG_J" -n 1 "$LAKE" build
fi

echo "[3/5] Building ${#med_mods[@]} medium modules (80-200 KB) with ${MED_J} parallel jobs..."
if (( ${#med_mods[@]} > 0 )); then
  printf '%s\n' "${med_mods[@]}" | xargs -P "$MED_J" -n 2 "$LAKE" build
fi

echo "[4/5] Building ${#small_mods[@]} standard modules (<80 KB) with ${SMALL_J} parallel jobs..."
if (( ${#small_mods[@]} > 0 )); then
  printf '%s\n' "${small_mods[@]}" | xargs -P "$SMALL_J" -n 8 "$LAKE" build
fi

echo "[5/5] Final root build..."
"$LAKE" build

TOTAL=$(( ${#CORE_MODS[@]} + ${#big_mods[@]} + ${#med_mods[@]} + ${#small_mods[@]} ))
END_TS=$(date +%s)
echo "ALL ${TOTAL} MODULES BUILT CLEANLY IN $((END_TS - START_TS))s"
