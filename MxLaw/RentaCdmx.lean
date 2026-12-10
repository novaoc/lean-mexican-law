import MxLaw.SalarioMinimoCascada

/-!
# MxLaw.RentaCdmx — CDMX housing lease cap, deposit, term, and registry

Level-2/3 formalization in Lean 4.36.0 (no Mathlib, zero `sorry`, zero `native_decide`)
of the housing-lease rules in force in the Código Civil para el Distrito Federal,
chapter on *arrendamiento de fincas urbanas destinadas a la habitación*.

Pinned text (SCJN consolidated edition `2026-08-20`, `cdmx-codigo-civil` in
`data/units.csv`; paragraph counts checked against that row):

* **Art. 2448** (1 paragraph). The chapter is *orden público e interés social*;
  contrary stipulations are deemed unwritten.
* **Art. 2448 C** (1 paragraph). Minimum term of one year, forcible for both
  parties, extendable for up to one more year at the tenant's option if the
  tenant is current, *salvo convenio en contrario*.
* **Art. 2448 D** (2 paragraphs). Rent in national currency, increased at most
  once a year. Second paragraph, reformed by Gaceta Oficial de la CDMX no. 1433,
  28 Aug 2024: *«El incremento de la renta nunca será mayor a la inflación
  reportada por el Banco de México en el año anterior, respecto de la cantidad
  pactada como renta mensual.»*
* **Art. 2448 E** (printed heading `2428 (SIC) E`, canonical key `2448-e`,
  3 paragraphs). Punctual payment; a presumption of payment when receipts are
  missing for more than three months and the landlord made no demand; deposit
  of at most one month's rent.
* **Art. 2448 F** (5 paragraphs, fracciones I–X). Third and fourth paragraphs
  added by the same 28 Aug 2024 decree: the landlord registers the contract
  within 30 days of signing. Transitorios Segundo and Tercero, quoted in the
  engrose of SCJN Amparo en Revisión 546/2025: the registry mechanism is stood
  up within 30 days of *vigencia*, and contracts already running are registered
  within 90 days after that paragraph.

SCJN AR 546/2025 (engrose, `https://www2.scjn.gob.mx/juridica/engroses/3/2025/2/2_359032_7598_firmado.pdf`)
denies amparo against art. 2448 D ¶2 and art. 2448 F ¶3–4. This module does not
treat that judgment as a rewrite of the statutory formulas.

The **3.69%** figure (`369` basis points) is a reported 2025 inflation number
used in 2026 rent commentary (Expansión, 19 Feb 2026; Infobae, 26 Feb 2026).
It is not written into art. 2448 D.

The last section is an **iniciativa, not law**: Gaceta Parlamentaria del
Congreso de la CDMX núm. 623, 14 Oct 2026. Secondary reports describe an INEGI
base that would follow the dwelling across a change of tenant, and fines of
100–400 UMA. Those reports were not re-read from the gazette PDF here. Nothing
in that section is in force. The 2026 daily UMA is `MxLaw.SalarioMinimoCascada.uma2026`.

Amounts are centavos (`100 = $1.00 MXN`). Rates are basis points (`10000 = 100%`).
Not legal advice and not a determination of *vigencia*.
-/

namespace MxLaw.RentaCdmx

/-- Exact amount in centavos (`100 = $1.00 MXN`). -/
abbrev Centavos := Nat

/-- Exact rate in basis points (`10000 = 100%`, `369 = 3.69%`). -/
abbrev BasisPoints := Nat

/-! ## Art. 2448 D — one annual increase, capped by prior-year inflation -/

/-- One allowed annual update of the agreed monthly rent (art. 2448 D ¶2).
    The inflation share is truncated to whole centavos. `inflBps = 10000` is 100%. -/
def capRent (renta inflBps : Nat) : Centavos :=
  renta + renta * inflBps / 10000

/-- Two successive capped updates. Art. 2448 D ¶1 allows only one per year. -/
def capTwice (renta inflBps : Nat) : Centavos :=
  capRent (capRent renta inflBps) inflBps

/-- The centavo increment is exactly the truncated inflation share. -/
theorem increment_within_cap (r i : Nat) :
    capRent r i - r = r * i / 10000 := by
  unfold capRent
  exact Nat.add_sub_cancel_left r (r * i / 10000)

/-- Scaled by 10000, the capped rent does not exceed the unrounded inflation cap. -/
theorem cap_does_not_exceed_inflation (r i : Nat) :
    capRent r i * 10000 ≤ r * 10000 + r * i := by
  unfold capRent
  have hdiv : r * i / 10000 * 10000 ≤ r * i := Nat.div_mul_le_self (r * i) 10000
  rw [Nat.add_mul]
  exact Nat.add_le_add_left hdiv (r * 10000)

theorem capRent_mono_rent {r₁ r₂ i : Nat} (h : r₁ ≤ r₂) :
    capRent r₁ i ≤ capRent r₂ i := by
  unfold capRent
  have hmul : r₁ * i ≤ r₂ * i := Nat.mul_le_mul_right i h
  have hdiv : r₁ * i / 10000 ≤ r₂ * i / 10000 := Nat.div_le_div_right hmul
  exact Nat.add_le_add h hdiv

theorem capRent_mono_inflation {r i₁ i₂ : Nat} (h : i₁ ≤ i₂) :
    capRent r i₁ ≤ capRent r i₂ := by
  unfold capRent
  have hmul : r * i₁ ≤ r * i₂ := Nat.mul_le_mul_left r h
  have hdiv : r * i₁ / 10000 ≤ r * i₂ / 10000 := Nat.div_le_div_right hmul
  exact Nat.add_le_add_left hdiv r

/-- Soundness and monotonicity of the art. 2448 D cap, for every rent and every rate. -/
theorem tope_2448d_sound_and_monotone (r₁ r₂ i₁ i₂ : Nat) (hr : r₁ ≤ r₂) (hi : i₁ ≤ i₂) :
    capRent r₁ i₁ * 10000 ≤ r₁ * 10000 + r₁ * i₁ ∧
    capRent r₁ i₁ ≤ capRent r₂ i₂ ∧
    capRent r₁ i₁ - r₁ = r₁ * i₁ / 10000 := by
  refine ⟨cap_does_not_exceed_inflation r₁ i₁, ?_, increment_within_cap r₁ i₁⟩
  exact Nat.le_trans (capRent_mono_inflation hi) (capRent_mono_rent hr)

/-- A reported inflation of zero authorizes no increase. -/
theorem zero_inflation_is_identity (r : Nat) : capRent r 0 = r := by
  unfold capRent
  simp

/-- A second update in the same year, each within the cap of the rent then in
    force, is strictly above the single annual cap whenever the second step
    rounds to at least one centavo. Art. 2448 D ¶1 forbids that second step. -/
theorem second_increase_exceeds_single_annual_cap (r i : Nat)
    (h : 0 < capRent r i * i / 10000) :
    capRent r i < capTwice r i := by
  have hlt : capRent r i < capRent r i + capRent r i * i / 10000 :=
    Nat.lt_add_of_pos_right h
  simpa [capTwice, capRent] using hlt

/-- Reported 2026 cap: 3.69% (`369` basis points), applied to a `$10,000.00` rent.
    The statute does not contain this percentage. On this example the second
    capped step (`$10,751.61`) is strictly above the single annual cap (`$10,369.00`). -/
def reportedInflation2026Bps : BasisPoints := 369

theorem reported_2026_second_step :
    reportedInflation2026Bps = 369 ∧
    capRent 1000000 reportedInflation2026Bps = 1036900 ∧
    capRent 1000000 reportedInflation2026Bps - 1000000 = 36900 ∧
    capTwice 1000000 reportedInflation2026Bps = 1075161 ∧
    capRent 1000000 reportedInflation2026Bps <
      capTwice 1000000 reportedInflation2026Bps := by
  decide

/-- Rent agreed with a new tenant. Art. 2448 D ¶2 caps the increase of the
    `cantidad pactada` in the contract being updated. A new contract states a
    new `cantidad pactada`; the previous tenant's rent is not an input. -/
def rentaInicialNueva (nuevaPactada : Centavos) : Centavos :=
  nuevaPactada

/-! ## Iniciativa no vigente — Gaceta Parlamentaria 623 (14 oct 2026)

Not law. Not published in the Gaceta Oficial. Secondary reports of the
initiative (not re-verified against the gazette PDF in this commit) say the
draft cap would follow the dwelling *con independencia del cambio de la persona
arrendataria*, and that administrative fines would run from 100 to 400 UMA.
The definitions below are that reported reading, kept apart from the articles
in force. -/

/-- Reported pending rule: the cap survives a change of tenant. Not enacted. -/
def iniciativaTopeTrasCambio (rentaPrevia inflBps : Nat) : Centavos :=
  capRent rentaPrevia inflBps

/-- Reported pending fine bracket, in centavos, at the 2026 daily UMA
    (`MxLaw.SalarioMinimoCascada.uma2026` = `$117.31`). Not enacted, and the
    100–400 range was not re-read from Gaceta Parlamentaria 623. -/
def iniciativaMultaMinimaReportada : Centavos :=
  100 * MxLaw.SalarioMinimoCascada.uma2026

def iniciativaMultaMaximaReportada : Centavos :=
  400 * MxLaw.SalarioMinimoCascada.uma2026

theorem iniciativa_multas_uma_2026_reportadas :
    MxLaw.SalarioMinimoCascada.uma2026 = 11731 ∧
    iniciativaMultaMinimaReportada = 1173100 ∧
    iniciativaMultaMaximaReportada = 4692400 ∧
    iniciativaMultaMaximaReportada = 4 * iniciativaMultaMinimaReportada := by
  decide

/-- Under the text in force, a new agreed rent may sit strictly above the cap
    computed from the previous tenant's rent. The reported (not enacted)
    initiative would still cap that step at `capRent` of the previous rent. -/
theorem tenant_change_does_not_inherit_cap (previa nueva i : Nat)
    (h : capRent previa i < nueva) :
    capRent previa i < rentaInicialNueva nueva ∧
    iniciativaTopeTrasCambio previa i = capRent previa i ∧
    iniciativaTopeTrasCambio previa i < rentaInicialNueva nueva := by
  unfold rentaInicialNueva iniciativaTopeTrasCambio
  exact ⟨h, rfl, h⟩

/-! ## Art. 2448 E — deposit of at most one month, and the receipt presumption -/

/-- Art. 2448 E ¶3: the landlord may not demand more than one month as deposit. -/
def depositWithinCap (deposit monthly : Centavos) : Prop :=
  deposit ≤ monthly

/-- After one allowed increase, the one-month deposit ceiling moves with the
    new rent, and by exactly the allowed increment. One centavo more is over the cap. -/
theorem deposit_tracks_capped_rent (r i : Nat) :
    capRent r i - r = r * i / 10000 ∧
    depositWithinCap (capRent r i) (capRent r i) ∧
    ¬ depositWithinCap (capRent r i + 1) (capRent r i) := by
  refine ⟨increment_within_cap r i, Nat.le_refl _, ?_⟩
  intro h
  unfold depositWithinCap at h
  exact Nat.not_succ_le_self _ h

/-- Art. 2448 E ¶2: missing receipts for *more than* three months raise a
    presumption of payment, unless the landlord made the demand in time. -/
def paymentPresumed (monthsWithoutReceipt : Nat) (demandMade : Bool) : Bool :=
  decide (3 < monthsWithoutReceipt) && !demandMade

theorem receipt_presumption_starts_after_three_months :
    paymentPresumed 3 false = false ∧
    paymentPresumed 3 true = false ∧
    paymentPresumed 4 false = true ∧
    paymentPresumed 4 true = false := by
  decide

/-! ## Art. 2448 C — one year, and one further year if the tenant is current -/

/-- How much of *salvo convenio en contrario* the single sentence of art. 2448 C
    covers. Art. 2448 already strikes private stipulations contrary to the
    chapter; the proviso is itself statutory, so the open question is its scope.
    This module does not choose a reading. -/
inductive Lectura2448C where
  | convenioSobreTodoElPlazo
  | convenioSoloSobreLaProrroga
  deriving DecidableEq, Repr

/-- Statutory floor in months. `none` means that reading treats a contrary
    agreement as authorized, so the one-year floor does not bind. -/
def pisoMeses (lectura : Lectura2448C) (convenioEnContrario : Bool) : Option Nat :=
  match lectura, convenioEnContrario with
  | .convenioSoloSobreLaProrroga, _ => some 12
  | .convenioSobreTodoElPlazo, false => some 12
  | .convenioSobreTodoElPlazo, true => none

/-- The one-year extension is available only when the tenant is current and asks
    for it, and only when a contrary agreement has not waived it. -/
def prorrogaDisponible (alCorriente solicita renunciaPorConvenio : Bool) : Bool :=
  alCorriente && solicita && !renunciaPorConvenio

theorem art2448c_piso_diverge :
    pisoMeses .convenioSoloSobreLaProrroga true = some 12 ∧
    pisoMeses .convenioSobreTodoElPlazo true = none ∧
    pisoMeses .convenioSoloSobreLaProrroga false = some 12 ∧
    pisoMeses .convenioSobreTodoElPlazo false = some 12 := by
  decide

theorem prorroga_exige_estar_al_corriente :
    prorrogaDisponible false true false = false ∧
    prorrogaDisponible true true false = true ∧
    prorrogaDisponible true false false = false ∧
    prorrogaDisponible true true true = false := by
  decide

/-- Months under the statutory extension, ignoring a contrary agreement.
    Current and asking: 24. Otherwise the forced year ends at 12. -/
def mesesConProrroga (alCorriente solicita : Bool) : Nat :=
  if prorrogaDisponible alCorriente solicita false then 24 else 12

theorem prorroga_dos_anios_solo_al_corriente :
    mesesConProrroga true true = 24 ∧
    mesesConProrroga false true = 12 ∧
    mesesConProrroga true false = 12 := by
  decide

/-! ## Art. 2448 F and the 28 Aug 2024 transitorios — 30 days, then 90 -/

/-- Art. 2448 F ¶3: days after signing to register a contract. -/
def diasRegistroContratoNuevo : Nat := 30

/-- Transitorio Tercero, first paragraph: days after *vigencia* to stand up the mechanism. -/
def diasParaElMecanismo : Nat := 30

/-- Transitorio Tercero, second paragraph: days after the previous paragraph
    for contracts already running at *vigencia*. -/
def diasRegistroContratosEnCurso : Nat := 90

/-- Outer day count from *vigencia* when the mechanism uses the full 30 days
    and the 90 days run *posteriores a lo señalado* in that paragraph. -/
def diaExteriorContratosEnCurso : Nat :=
  diasParaElMecanismo + diasRegistroContratosEnCurso

theorem registry_outer_deadline :
    diasRegistroContratoNuevo = 30 ∧
    diasParaElMecanismo = 30 ∧
    diasRegistroContratosEnCurso = 90 ∧
    diaExteriorContratosEnCurso = 120 ∧
    diasRegistroContratoNuevo < diaExteriorContratosEnCurso := by
  decide

end MxLaw.RentaCdmx
