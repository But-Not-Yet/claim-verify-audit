import Mathlib

set_option linter.style.header false

namespace InannaV9

def arcTotal (mm _ml _lm ll : ℚ) : ℚ := mm - ll

def arcAlloc (mm ml lm ll : ℚ) : ℚ :=
  ((ml - ll) + (mm - lm)) / 2

def arcRank (mm ml lm ll : ℚ) : ℚ :=
  ((mm - ml) + (lm - ll)) / 2

def arcInteraction (mm ml lm ll : ℚ) : ℚ :=
  mm - ml - lm + ll

theorem arc_decomposition (mm ml lm ll : ℚ) :
    arcTotal mm ml lm ll = arcAlloc mm ml lm ll + arcRank mm ml lm ll := by
  unfold arcTotal arcAlloc arcRank
  ring

theorem kitagawa_identity (J1 J0 TP1 TP0 : ℚ) (hJ1 : J1 ≠ 0) (hJ0 : J0 ≠ 0) :
    TP1 - TP0 =
      (J1 - J0) * ((TP1 / J1 + TP0 / J0) / 2) +
      ((TP1 / J1 - TP0 / J0) * ((J1 + J0) / 2)) := by
  field_simp [hJ1, hJ0]
  ring

theorem worst_case_bounds (d u a k xM xL : ℤ)
    (hxM0 : 0 ≤ xM) (hxM : xM ≤ a - u)
    (hxL0 : 0 ≤ xL) (hxL : xL ≤ k - u) :
    d - (k - u) ≤ d + xM - xL ∧
      d + xM - xL ≤ d + (a - u) := by
  omega

theorem bounds_u51 (xM xL : ℤ)
    (hxM0 : 0 ≤ xM) (hxM : xM ≤ 170 - 51)
    (hxL0 : 0 ≤ xL) (hxL : xL ≤ 276 - 51) :
    -209 ≤ 16 + xM - xL ∧ 16 + xM - xL ≤ 135 := by
  have h := worst_case_bounds 16 51 170 276 xM xL hxM0 hxM hxL0 hxL
  norm_num at h ⊢
  exact h

def loss (C h b FP FN : ℚ) : ℚ := C + h * FP + b * FN

theorem loss_difference (C1 C0 h b FP1 FP0 FN1 FN0 : ℚ) :
    loss C1 h b FP1 FN1 - loss C0 h b FP0 FN0 =
      (C1 - C0) + h * (FP1 - FP0) + b * (FN1 - FN0) := by
  unfold loss
  ring

def cacheDelta (dIunc dIwrite dIread dO dR dCg dFP dTP α γ ρ κ h b : ℚ) : ℚ :=
  dIunc + α * dIwrite + γ * dIread + ρ * dO + κ * dR + dCg + h * dFP - b * dTP

theorem cache_loss_difference
    (C1 C0 h b FP1 FP0 FN1 FN0 : ℚ)
    (dIunc dIwrite dIread dO dR dCg dFP dTP α γ ρ κ : ℚ)
    (hC : C1 - C0 = dIunc + α * dIwrite + γ * dIread + ρ * dO + κ * dR + dCg)
    (hFP : FP1 - FP0 = dFP)
    (hFN : FN1 - FN0 = -dTP) :
    loss C1 h b FP1 FN1 - loss C0 h b FP0 FN0 =
      cacheDelta dIunc dIwrite dIread dO dR dCg dFP dTP α γ ρ κ h b := by
  rw [loss_difference, hC, hFP, hFN]
  unfold cacheDelta
  ring

#print axioms arc_decomposition
#print axioms kitagawa_identity
#print axioms worst_case_bounds
#print axioms bounds_u51
#print axioms loss_difference
#print axioms cache_loss_difference

end InannaV9
