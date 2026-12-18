---
name: review-experiment
description: Challenge and correct robotics/RL experiment designs, and review logs, checkpoints and reports for validity, causal attribution and capability evidence. Use for run-card (RUNCARD) preflight, revision review, questioning a training direction, auditing results, or choosing a discriminating next experiment.
---

# Review experiment

Review within the assigned role. Start with the user-designated evidence, current project instructions, and the applicable protocol, card and revisions. A profile in `references/` is supplementary and applies only to its named project and version. Do not edit the reviewed files during read-only review.

Apply [research decision closeout](../research-decision-closeout/SKILL.md) to keep the question, evidence scope and resulting decision aligned, following its scope and output exceptions. Distinguish a valid negative result from insufficient evidence and an invalid run. A scoped decision to stop a recipe does not require a unique root cause; an inconclusive result does not automatically authorize more diagnostics or training.

When reviewing a protocol or autonomy rule, check for contradictory permissions and inference: missing facts versus missing human choices; single-factor attribution versus legitimate factorial/system comparisons; permitted tuning versus a frozen confirmatory comparison; and general time/retry ceilings versus the protocol's registered stops. Use the shared six-item protocol and one-page summary rather than creating another checklist. Budget exhaustion, incomplete evaluation and ordinary learning failure must not be collapsed into "hypothesis false."

For optimization, conditioning, dataset independence or demonstration-prior claims, read [the causal and data audit](references/causal-review.md). For racket-return milestones and selecting the next feasibility/learning experiment, read [the progression guide](references/racket-progression.md). Record the review against the same [experiment protocol and evidence ledger](../research-cycle/references/experiment-record.md) used for planning, rather than creating a competing status ledger.

For assumptions, competing explanations, or a proposed training direction, use [design challenge](references/design-challenge.md). When correction and execution are already authorized, carry the reviewed plan into the bounded experiment; do not stop at listing objections. For an evidenced defect in the skills themselves, use `reflect-skills` when maintenance is authorized.

Before judging an early-stage negative result, apply [early-stage training](../research-cycle/references/early-stage-training.md): audit actual reward contributions and fresh exposure, distinguish a frozen-head pilot from full-policy learning, and classify simulator episode-local failure separately from global validity. Do not demand micro-ablation before an authorized coherent redesign or use report completion as a reason to idle healthy training.

Check:

1. Identity: task, checkpoint, commit plus dirty diff, config and asset/reference hashes, seed, device, sample count and output paths.
2. Implementation exposure: what commands, phase transitions, offsets, rewards and contacts actually occurred, not just requested flags or training steps.
3. Contract: observation/action dimensions and ordering, coordinate/quaternion conventions, raw action scale, reset and auto-reset provenance, release/contact clocks and actual runtime geometry/filter configuration.
4. Measurement: raw episode outcomes, units, all termination reasons and denominators, failure codes and relevant confidence/coverage. Keep paired A/B initial states matched. Treat truncation or an unknown ending as its own category, not an observed success or failure. Use domain-appropriate events; do not import shuttle/racket metrics into ball grasp/throw/catch experiments.
5. Inference: distinguish measured facts, supported interpretation, unresolved alternatives and invalid-run conditions. A negative outcome does not automatically imply optimizer failure; first verify the intended intervention executed. Updates occurring, effective learning and sufficient optimization are separate claims. Training across different versions/tasks/initializers cannot be summed as convergence evidence; same-input local replay cannot establish whole-policy or closed-loop causality.
6. Gate decision: state the applicable milestone, status, what the run establishes or unlocks, the smallest blocker, and whether one diagnostic or further coverage is justified. Do not substitute process completion or reward for gate evidence.

For inherited-policy training, reconstruct the selected checkpoint's actual ancestry and retained updates separately from consumed budget, rollbacks, and diagnostics. Compare learning outcomes at matched exposure. A parent-output drift monitor measures change, not task degradation; distinguish it from an auxiliary retention loss and from physical failure. Check whether a stop skipped final frozen evaluation or the final standard log row. Rollout metrics recorded after update N usually describe trajectories collected by the policy before update N, unless explicitly measured otherwise.

Check the amplitude and provenance of evaluation noise against the actor's own training std. Separate deterministic task performance, own-noise behavior and additional stress tolerance. A stress-only failure must not be relabeled as training-distribution collapse; an own-noise pass does not erase a registered stress-gate failure.

For simulator lifecycle fixes, require relevant regression evidence and a bounded actual runtime check. Preserve raw data and corrections to earlier claims. If dirty=true, preserve the diff required to reproduce the result. Missing measurements remain unknown, never zero.

Use the project's existing status vocabulary. Separate implementation status from experiment validity and capability pass/fail. Report actionable findings with evidence location and impact, then a proportionate next step; do not launch additional runs as part of a read-only review.

For a run-card preflight, name the version and amendments reviewed, inputs and effective hashes, checks actually performed and remaining prerequisites. A draft or static GO covers that review only. Record device availability, missing execution authority and pending live checks separately. A review never grants launch permission.

Classify a finding as blocking only when executing as written would (a) produce invalid or misleading results that cannot be detected afterwards, (b) risk data loss, overwriting results, or leaving uncontrolled processes/containers, or (c) be impossible. A mitigation warrants a note only if it is authorized, preserves the evidence and can be verified before any dependent action. Name the check and its failure action. Preserve explicit project stops. A tooling fix requires permission and regression evidence. Frozen items, including pinned helpers, require an applicable revision.

Review correctness, hard protection, ordinary learning outcomes, scientific promotion and authorization separately. Distinguish measured physical penetration from FK-only geometric overlap. Retain severe-event protections while allowing valid, authorized learning below final product criteria. State whether a suspected defect is verified, contradicted or untested; do not publish a risk as a confirmed defect. Scope retained historical numbers and version-specific defects to a clearly labeled case, never a default rule.

For sustained-training reviews, inspect both the stated plan and the actual loop/exit branches. Report separately a training-block checkpoint result, learning sufficiency/convergence, and the scheduler's ability to resume. Read loss/KL/exploration and complete task trends before attributing a negative checkpoint to a failed recipe; neither a wall-clock block ending nor the word `final` is such evidence. Verify incomplete evaluation is not accidentally treated as a shared-system fault. Check the latest user stop before proposing or executing continuation.
