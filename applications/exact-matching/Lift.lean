import Init

/- Local arithmetic inside the one-anchor residue lift and the modular ring.
   No formal graph, matching algorithm, or packet extraction is assumed proved. -/
namespace BudgetLift

/-- Attainability by selecting a submultiset, retaining original order. -/
def Hit (xs : List Nat) (t : Nat) : Prop :=
  ∃ ys : List Nat, ys.Sublist xs ∧ ys.sum = t

def Filled (xs : List Nat) : Prop :=
  ∀ t : Nat, t ≤ xs.sum → Hit xs t

theorem fillStep {xs : List Nat} (h : Filled xs) (x : Nat)
    (size : x ≤ xs.sum + 1) : Filled (x :: xs) := by
  intro t ht
  rw [List.sum_cons] at ht
  by_cases small : t ≤ xs.sum
  · obtain ⟨ys, sub, total⟩ := h t small
    exact ⟨ys, .cons _ sub, total⟩
  · obtain ⟨ys, sub, total⟩ := h (t - x) (by omega)
    refine ⟨x :: ys, .cons_cons _ sub, ?_⟩
    rw [List.sum_cons]
    omega

theorem units (r : Nat) : Filled (List.replicate r 1) := by
  induction r with
  | zero =>
    intro t ht
    simp at ht
    exact ⟨[],.refl _, by simp [ht]⟩
  | succ r hr =>
    rw [List.replicate_succ]
    exact fillStep hr 1 (by omega)

theorem unitsTotal (r : Nat) : (List.replicate r 1).sum = r := by
  induction r with
  | zero => rfl
  | succ r h =>
    rw [List.replicate_succ, List.sum_cons, h]
    omega

/-- After scaling by d, each packet weighs at most H. -/
theorem packetFill (r H : Nat) (hr : H ≤ r + 1) (p : List Nat)
    (hp : ∀ x ∈ p, x ≤ H) : Filled (p ++ List.replicate r 1) := by
  induction p with
  | nil => exact units r
  | cons x xs ih =>
    have b := hp x (by simp)
    apply fillStep (ih (fun y hy => hp y (by simp [hy])))
    rw [List.sum_append, unitsTotal]
    omega

/-- Given the packet summary, the target belongs to the corrected spectrum. -/
theorem lift {a y t w U tail d h r : Nat} (p : List Nat)
    (dy : a ≤ y) (ty : y ≤ t) (central : t + (U + tail) ≤ a + w)
    (modOK : d ∣ (t - y)) (pos : 0 < d)
    (weight : w ≤ U + tail + d * (p.sum + r))
    (reserve : h ≤ r+1) (packet : ∀ x ∈ p, x ≤ h) :
    ∃ z, Hit (p ++ List.replicate r 1) z ∧ t = y + d*z := by
  obtain ⟨z, hz⟩ := modOK
  have bound : d*z ≤ d*(p.sum+r) := by omega
  refine ⟨z, packetFill r h reserve p packet z ?_, by omega⟩
  rw [List.sum_append, unitsTotal]
  exact Nat.le_of_mul_le_mul_left bound pos

/-- Conversion of c units into twos and threes using at most N stages. -/
theorem twoThree {N c : Nat} (lo : 2 ≤ c) (hi : c ≤ 2*N) :
    ∃ i j : Nat, i+j ≤ N ∧ 2*i+3*j = c := by
  by_cases even : c%2=0
  · exact ⟨c/2, 0, by omega, by omega⟩
  · exact ⟨(c-3)/2, 1, by omega, by omega⟩

theorem correction {k p b a h m : Nat} (big : 2*h+m<k)
    (marked : p≤h) (count : b ≤ k-p) (inv : 1 ≤ a ∧ a<m) :
    ∃ i j : Nat, i+j ≤ k-p ∧ k-2*p+b = a+2*i+3*j := by
  obtain ⟨i,j,cap,total⟩ := twoThree (N:=k-p) (c:=k-2*p+b-a)
    (by omega) (by omega)
  exact ⟨i,j,cap,by omega⟩

#print axioms packetFill
#print axioms lift
#print axioms twoThree
#print axioms correction
end BudgetLift

namespace BudgetLift

/-- Select a sublist of the given parity when every gain is at most two. -/
theorem parityPick {xs : List Nat} (cap : ∀ x ∈ xs, x ≤ 2)
    (t : Nat) (fit : t ≤ xs.sum) (par : t%2 = xs.sum%2) : Hit xs t := by
  induction xs generalizing t with
  | nil =>
    simp at fit
    exact ⟨[], .refl _, by simp [fit]⟩
  | cons x xs ih =>
    have b := cap x (by simp)
    have c : ∀ y ∈ xs, y ≤ 2 := fun y hy => cap y (by simp [hy])
    rw [List.sum_cons] at fit par
    by_cases small : x ≤ t
    · obtain ⟨ys, sub, total⟩ := ih c (t-x) (by omega) (by omega)
      exact ⟨x :: ys, .cons_cons _ sub, by rw [List.sum_cons]; omega⟩
    · by_cases zero : t=0
      · exact ⟨[], by simp, by simp [zero]⟩
      · obtain ⟨ys, sub, total⟩ := ih c t (by omega) (by omega)
        exact ⟨ys, .cons _ sub, total⟩

/-- Numeric implication of the lap identity. A nonpositive multiple of q
    from a legal solution forces no laps and no bonuses. -/
theorem isolate {q k t j z delta : Int} (q2 : 2 ≤ q) (kp : 0 < k)
    (nonneg : 0 ≤ t ∧ 0 ≤ j ∧ 0 ≤ z) (limit : j ≤ k)
    (empty : t = 0 → j = 0)
    (gain : delta = q*(t*k-2*j+z)+t)
    (cheap : delta ≤ 0) (res : q ∣ delta) : t=0 ∧ z=0 := by
  have nonnegative : 0 ≤ q := by omega
  by_cases hz : t=0
  · have := empty hz
    rw [hz, Int.zero_mul, this, Int.mul_zero, Int.sub_zero,
        Int.zero_add, Int.add_zero] at gain
    by_cases h : z=0
    · exact ⟨hz,h⟩
    · have low := Int.mul_le_mul_of_nonneg_left (show (1:Int) ≤ z by omega) nonnegative
      rw [Int.mul_one] at low
      omega
  · by_cases one : t=1
    · have multiple : q ∣ t := by
        have tmp := Int.dvd_sub res (Int.dvd_mul_right q (t*k-2*j+z))
        have eq : delta - q*(t*k-2*j+z) = t := by omega
        rwa [eq] at tmp
      rw [one] at multiple
      have := Int.le_of_dvd (show (0:Int)<1 by omega) multiple
      omega
    · have large := Int.mul_le_mul_of_nonneg_right (show (2:Int) ≤ t by omega)
        (show (0:Int) ≤ k by omega)
      have := Int.mul_nonneg nonnegative (show (0:Int) ≤ t*k-2*j+z by omega)
      omega

#print axioms parityPick
#print axioms isolate
end BudgetLift
