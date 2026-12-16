import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import FepSketches.decision_risk

/-! The report is retained while a post-processing channel corrupts its tag.
A statistically reproducible tag can be generated from the report alone. -/
namespace GnnBenchmarksDomain

open FEP FEP.FiniteInformation FEP.DecisionRisk

variable {X Y A B : Type*} [Fintype X] [Fintype Y] [Fintype A] [Fintype B]

/-- Further randomized processing of a flag cannot improve information about the
hidden state even when the report itself remains available to the processor. -/
theorem additional_tag_noise_information
    (prior : FiniteLaw X) (tagged : FiniteKernel X (Y × A))
    (corrupt : FiniteKernel (Y × A) (Y × B)) :
    mutualInformation ((FiniteKernel.comp corrupt tagged).joint prior) ≤
      mutualInformation (tagged.joint prior) :=
  @finiteMutualInformation_mono_under_observationGarbling X (Y × A) (Y × B)
    _ _ _ ⊤ ⊤ ⊤ inferInstance inferInstance inferInstance prior tagged corrupt

/-- If the tag can be reconstructed at the channel-law level using only the
retained report, revealing the tag adds zero information. -/
theorem reproducible_tag_information
    (prior : FiniteLaw X) (tagged : FiniteKernel X (Y × A))
    (discard : FiniteKernel (Y × A) Y) (regenerate : FiniteKernel Y (Y × A))
    (recover : FiniteKernel.comp regenerate (FiniteKernel.comp discard tagged) = tagged) :
    mutualInformation (tagged.joint prior) =
      mutualInformation ((FiniteKernel.comp discard tagged).joint prior) := by
  apply le_antisymm
  · have h := @finiteMutualInformation_mono_under_observationGarbling X Y (Y × A)
      _ _ _ ⊤ ⊤ ⊤ inferInstance inferInstance inferInstance prior
      (FiniteKernel.comp discard tagged) regenerate
    rw [recover] at h
    exact h
  · exact @finiteMutualInformation_mono_under_observationGarbling X (Y × A) Y
      _ _ _ ⊤ ⊤ ⊤ inferInstance inferInstance inferInstance prior tagged discard

#print axioms additional_tag_noise_information
#print axioms reproducible_tag_information

/-- When the true conditional probability is p, matched quadratic risk is
optimal and misspecification pays exactly the squared posterior displacement. -/
def quadratic (p q : ℝ) : ℝ := p * (1 - q)^2 + (1 - p) * q^2

theorem calibration_regret (p q : ℝ) :
    quadratic p q - quadratic p p = (q-p)^2 := by
  unfold quadratic
  ring

/-- Under drift, ignoring a tag wins exactly when its posterior is closer to p. -/
theorem ignore_tag_iff (p blind stale : ℝ) :
    quadratic p blind < quadratic p stale ↔ (blind-p)^2 < (stale-p)^2 := by
  rw [← calibration_regret, ← calibration_regret, sub_lt_sub_iff_right]

/-- A positive decision costs a false alarm of one unit. -/
theorem asymmetric_action (p miss : ℝ) (h : 0 ≤ miss) :
    1 - p < miss * p ↔ 1 / (1 + miss) < p := by
  rw [div_lt_iff₀ (by linarith : 0 < 1 + miss)]
  rw [mul_add, mul_one, mul_comm p miss]
  constructor <;> intro a <;> linarith

#print axioms calibration_regret
#print axioms ignore_tag_iff
#print axioms asymmetric_action

end GnnBenchmarksDomain
