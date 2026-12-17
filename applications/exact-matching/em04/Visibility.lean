import Init

/- The scalar-spectrum criterion for a filled
   rectangle cut by two parallel diagonals. No graph hypotheses are derived. -/
namespace Visibility

def Spectrum (U V α β L H w : Int) : Prop :=
  ∃ x y : Int, 0 ≤ x ∧ x ≤ U ∧ 0 ≤ y ∧ y ≤ V ∧
    L ≤ x-y ∧ x-y ≤ H ∧ α*x + β*y = w

theorem slide (α β x y : Int) :
    α*(x-β) + β*(y+α) = α*x+β*y := by
  rw [Int.mul_sub, Int.mul_add, Int.mul_comm β α]
  omega

theorem down {U V α β L H w : Int} (ha : 0 < α) (hb : 0 < β)
    (wide : α+β ≤ H-L+1) (right : max (β-1) (U-V+α-1) ≤ H)
    (x y : Int) (hx : 0 ≤ x) (xu : x ≤ U) (hy : 0 ≤ y) (yv : y ≤ V)
    (lo : L ≤ x-y) (hw : α*x+β*y=w) (fuel : Nat)
    (room : x-y-H ≤ (fuel : Int)) : Spectrum U V α β L H w := by
  induction fuel generalizing x y with
  | zero => exact ⟨x,y,hx,xu,hy,yv,lo,by omega,hw⟩
  | succ n ih =>
    by_cases done : x-y ≤ H
    · exact ⟨x,y,hx,xu,hy,yv,lo,done,hw⟩
    have r1 : β-1 ≤ H := Int.le_trans (Int.le_max_left _ _) right
    have r2 : U-V+α-1 ≤ H := Int.le_trans (Int.le_max_right _ _) right
    exact ih (x-β) (y+α) (by omega) (by omega) (by omega) (by omega)
      (by omega) ((slide α β x y).trans hw) (by omega)

theorem swap {U V α β L H w : Int} (h : Spectrum U V α β L H w) :
    Spectrum V U β α (-H) (-L) w := by
  obtain ⟨x,y,hx,xu,hy,yv,lo,hi,eq⟩ := h
  exact ⟨y,x,hy,yv,hx,xu,by omega,by omega,by omega⟩

theorem move {U V α β L H L' H' w : Int} (ha : 0 < α) (hb : 0 < β)
    (wide : α+β ≤ H'-L'+1)
    (left : max L (min (1-α) (U-V+1-β)) = max L' (min (1-α) (U-V+1-β)))
    (right : min H (max (β-1) (U-V+α-1)) = min H' (max (β-1) (U-V+α-1)))
    (h : Spectrum U V α β L H w) : Spectrum U V α β L' H' w := by
  obtain ⟨x,y,hx,xu,hy,yv,lo,hi,eq⟩ := h
  by_cases above : H' < x-y
  · exact down ha hb wide (by omega) x y hx xu hy yv (by omega) eq
      (x-y-H').toNat (by omega)
  by_cases below : x-y < L'
  · have hit : Spectrum V U β α (-H') (-L') w :=
      down hb ha (by omega) (by omega) y x hy yv hx xu (by omega) (by omega)
        (y-x+L').toNat (by omega)
    have h' := swap hit
    simpa using h'
  exact ⟨x,y,hx,xu,hy,yv,by omega,by omega,eq⟩

def Primitive (α β : Int) : Prop := ∀ x y u v : Int,
  α*u+β*v = α*x+β*y → ∃ z : Int, u=x+β*z ∧ v=y-α*z

def Canon (U V L H : Int) : Prop :=
  -V≤L ∧ L≤0 ∧ L≤U-V ∧ 0≤H ∧ U-V≤H ∧ H≤U

theorem shiftBound {α β x y u v : Int} (ha : 0<α) (hb : 0<β) (prim : Primitive α β)
    (eq : α*u+β*v=α*x+β*y) (less : u-v < x-y) :
    u ≤ x-β ∧ y+α ≤ v := by
  obtain ⟨z,h1,h2⟩ := prim x y u v eq
  by_cases pos : 0≤z
  · have := Int.mul_nonneg (a:=α) (by omega) pos
    have := Int.mul_nonneg (a:=β) (by omega) pos
    omega
  have a1 := Int.mul_le_mul_of_nonneg_left (show z ≤ -1 by omega) (show 0≤α by omega)
  have b1 := Int.mul_le_mul_of_nonneg_left (show z ≤ -1 by omega) (show 0≤β by omega)
  rw [Int.mul_neg_one] at a1 b1
  omega

theorem lowerTop {U V α β L H L' H' : Int} (ha : 0 < α) (hb : 0 < β)
    (prim : Primitive α β)
    (c : Canon U V L H) (c' : Canon U V L' H')
    (incl : ∀ w, Spectrum U V α β L H w → Spectrum U V α β L' H' w)
    (less : H' < H) :
    α+β ≤ H'-L'+1 ∧ β-1≤H' ∧ U-V+α-1≤H' := by
  unfold Canon at c c'
  let d := H'+1
  obtain ⟨x,y,xpos,_,_,_,lo,hi,eq⟩ :=
    incl (α*d+β*0) ⟨d,0,by omega,by omega,by omega,by omega,by omega,by omega,rfl⟩
  have h := shiftBound ha hb prim eq (by omega)
  obtain ⟨u,v,_,_,_,vmax,_,hi',eq'⟩ :=
    incl (α*U+β*(U-d)) ⟨U,U-d,by omega,by omega,by omega,by omega,by omega,by omega,rfl⟩
  have h' := shiftBound ha hb prim eq' (by omega)
  omega

theorem swapPrim {α β : Int} (h : Primitive α β) : Primitive β α := by
  intro x y u v e
  obtain ⟨z,h1,h2⟩ := h y x v u (by omega)
  refine ⟨-z,?_,?_⟩ <;> rw [Int.mul_neg] <;> omega

theorem raiseBottom {U V α β L H L' H' : Int} (ha : 0 < α) (hb : 0 < β)
    (prim : Primitive α β)
    (c : Canon U V L H) (c' : Canon U V L' H')
    (incl : ∀ w, Spectrum U V α β L H w → Spectrum U V α β L' H' w)
    (lt : L < L') :
    α+β ≤ H'-L'+1 ∧ L'≤1-α ∧ L'≤U-V+1-β := by
  have reverse : ∀ w, Spectrum V U β α (-H) (-L) w →
      Spectrum V U β α (-H') (-L') w := by
    intro w h
    exact swap (incl w (by simpa using swap h))
  unfold Canon at c c'
  have h := lowerTop hb ha (swapPrim prim) (by unfold Canon; omega)
    (by unfold Canon; omega) reverse (by omega)
  omega

theorem primitiveOfBezout {α β r t : Int} (bez : α*r+β*t=1) :
    Primitive α β := by
  intro x y u v eq
  have e : α*(u-x)=β*(y-v) := by rw [Int.mul_sub,Int.mul_sub]; omega
  let z := t*(u-x)+r*(y-v)
  have b : β*z=u-x := by
    calc
      β*z = β*t*(u-x) + r*(β*(y-v)) := by unfold z; rw [Int.mul_add]; ac_rfl
      _ = (α*r+β*t)*(u-x) := by rw [← e,Int.add_mul]; ac_rfl
      _ = u-x := by rw [bez,Int.one_mul]
  have a : α*z=y-v := by
    calc
      α*z = t*(α*(u-x))+α*r*(y-v) := by unfold z; rw [Int.mul_add]; ac_rfl
      _ = (α*r+β*t)*(y-v) := by rw [e,Int.add_mul]; ac_rfl
      _ = y-v := by rw [bez,Int.one_mul]
  exact ⟨z,by omega,by omega⟩

theorem criterion {U V α β L H L' H' r t : Int} (ha : 0 < α) (hb : 0 < β)
    (bez : α*r+β*t=1) (c : Canon U V L H) (c' : Canon U V L' H') :
    (∀ w, Spectrum U V α β L H w ↔ Spectrum U V α β L' H' w) ↔
    (L=L' ∧ H=H') ∨
    (α+β ≤ H-L+1 ∧ α+β ≤ H'-L'+1 ∧
    max L (min (1-α) (U-V+1-β)) = max L' (min (1-α) (U-V+1-β)) ∧
    min H (max (β-1) (U-V+α-1)) = min H' (max (β-1) (U-V+α-1))) := by
  constructor
  · intro eq
    have p := primitiveOfBezout bez
    have q := lowerTop ha hb p c c' (fun w => (eq w).mp)
    have q' := lowerTop ha hb p c' c (fun w => (eq w).mpr)
    have u := raiseBottom ha hb p c c' (fun w => (eq w).mp)
    have u' := raiseBottom ha hb p c' c (fun w => (eq w).mpr)
    omega
  · rintro (⟨rfl,rfl⟩|⟨wide,wide',lo,hi⟩)
    · exact fun _ => Iff.rfl
    · exact fun _ => ⟨move ha hb wide' lo hi, move ha hb wide lo.symm hi.symm⟩

#print axioms criterion
end Visibility
