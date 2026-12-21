import InannaV9.Core

set_option linter.style.header false

namespace InannaV9.PaperChecks

structure Cell where
  tp : ℚ
  j : ℚ

def cov (n o : Cell) : ℚ :=
  (n.j - o.j) * ((n.tp / n.j + o.tp / o.j) / 2)

def prec (n o : Cell) : ℚ :=
  (n.tp / n.j - o.tp / o.j) * ((n.j + o.j) / 2)

theorem edge (n o : Cell) (hn : n.j ≠ 0) (ho : o.j ≠ 0) :
    n.tp - o.tp = cov n o + prec n o :=
  kitagawa_identity n.j o.j n.tp o.tp hn ho

def allocPart (f : Cell → Cell → ℚ) (mm ml lm ll : Cell) : ℚ :=
  (f ml ll + f mm lm) / 2

def rankPart (f : Cell → Cell → ℚ) (mm ml lm ll : Cell) : ℚ :=
  (f mm ml + f lm ll) / 2

theorem four_parts (mm ml lm ll : Cell)
    (a : mm.j ≠ 0) (b : ml.j ≠ 0) (c : lm.j ≠ 0) (d : ll.j ≠ 0) :
    mm.tp - ll.tp =
      (allocPart cov mm ml lm ll + allocPart prec mm ml lm ll) +
      (rankPart cov mm ml lm ll + rankPart prec mm ml lm ll) := by
  change arcTotal mm.tp ml.tp lm.tp ll.tp = _
  rw [arc_decomposition]
  unfold arcAlloc arcRank allocPart rankPart
  rw [edge ml ll b d, edge mm lm a c, edge mm ml a b, edge lm ll c d]
  ring

theorem interaction (mm ml lm ll : ℚ) :
    arcInteraction mm ml lm ll = (mm - lm) - (ml - ll) ∧
    arcInteraction mm ml lm ll = (mm - ml) - (lm - ll) := by
  unfold arcInteraction
  constructor <;> ring

theorem equal_coverage (n o : Cell) (h : n.j = o.j) : cov n o = 0 := by
  simp [cov, h]

def MM : Cell := ⟨69, 256⟩
def ML : Cell := ⟨78, 248⟩
def LM : Cell := ⟨47, 158⟩
def LL : Cell := ⟨53, 150⟩

theorem table_x :
    arcTotal MM.tp ML.tp LM.tp LL.tp = 16 ∧
    arcAlloc MM.tp ML.tp LM.tp LL.tp = 47 / 2 ∧
    arcRank MM.tp ML.tp LM.tp LL.tp = -15 / 2 ∧
    arcInteraction MM.tp ML.tp LM.tp LL.tp = -3 ∧
    allocPart cov MM ML LM LL = 2845115959 / 94041600 ∧
    allocPart prec MM ML LM LL = -635138359 / 94041600 ∧
    rankPart cov MM ML LM LL = 58063591 / 23510400 ∧
    rankPart prec MM ML LM LL = -234391591 / 23510400 ∧
    allocPart cov MM ML LM LL + rankPart cov MM ML LM LL = 3077370323 / 94041600 ∧
    allocPart prec MM ML LM LL + rankPart prec MM ML LM LL = -1572704723 / 94041600 ∧
    cov MM LL = 633827 / 19200 := by
  norm_num [arcTotal, arcAlloc, arcRank, arcInteraction, allocPart, rankPart,
    cov, prec, MM, ML, LM, LL]

theorem cancel_shared (m l shared xM xL : ℤ) :
    (m + shared + xM) - (l + shared + xL) = m - l + xM - xL := by
  omega

theorem exact_range_u51 (z : ℤ) :
    (∃ xM xL : ℤ, 0 ≤ xM ∧ xM ≤ 170 - 51 ∧ 0 ≤ xL ∧ xL ≤ 276 - 51 ∧
      z = 16 + xM - xL) ↔ -209 ≤ z ∧ z ≤ 135 := by
  constructor
  · rintro ⟨xM, xL, hm0, hm, hl0, hl, rfl⟩
    exact bounds_u51 xM xL hm0 hm hl0 hl
  · intro h
    by_cases hle : z ≤ 16
    · exact ⟨0, 16 - z, by omega⟩
    · exact ⟨z - 16, 0, by omega⟩

theorem fixed_pool (TP1 TP0 FN1 FN0 : ℚ)
    (hp : TP1 + FN1 = TP0 + FN0) :
    FN1 - FN0 = -(TP1 - TP0) := by
  calc
    FN1 - FN0 = TP1 + FN1 - TP1 - FN0 := by ring
    _ = -(TP1 - TP0) := by rw [hp]; ring

theorem decision (C1 C0 h b FP1 FP0 FN1 FN0 TP1 TP0 : ℚ)
    (dIunc dIwrite dIread dO dR dCg α γ ρ κ : ℚ)
    (hC : C1 - C0 = dIunc + α * dIwrite + γ * dIread + ρ * dO + κ * dR + dCg)
    (hp : TP1 + FN1 = TP0 + FN0) :
    loss C1 h b FP1 FN1 < loss C0 h b FP0 FN0 ↔
      cacheDelta dIunc dIwrite dIread dO dR dCg (FP1 - FP0) (TP1 - TP0)
        α γ ρ κ h b < 0 := by
  rw [← sub_neg, cache_loss_difference C1 C0 h b FP1 FP0 FN1 FN0
    dIunc dIwrite dIread dO dR dCg (FP1 - FP0) (TP1 - TP0) α γ ρ κ
    hC rfl (fixed_pool TP1 TP0 FN1 FN0 hp)]

#print axioms edge
#print axioms four_parts
#print axioms interaction
#print axioms equal_coverage
#print axioms table_x
#print axioms cancel_shared
#print axioms exact_range_u51
#print axioms fixed_pool
#print axioms decision

end InannaV9.PaperChecks
