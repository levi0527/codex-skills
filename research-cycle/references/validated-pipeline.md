# Validated robotics/RL pipeline and delivery

Use this reference when reproducing a contact-rich training workflow or closing a selected policy for deployment. The bundled `scripts/bounded_pipeline.py` executes frozen, finite stages; `assets/pipeline-template.json` describes the protocol and needs a task adapter. It does not choose a reward, confer hardware authorization, or automatically run training.

## Decisions for contact-rich tasks

- Establish the deployable observation/action/reference contract before optimizing performance. Same dimensions can hide different phase encoding, joint ordering, clocks or history semantics. For an exported controller, compare pre-inference sensor/observation/history and post-action targets over the complete course, not just random ONNX inputs. Preserve normalization, action transforms and stateful rate limits.
- Separate geometry feasibility from policy robustness. A positive palm gap can coexist with finger penetration. Define a feasible reset distribution before using placement or size randomization as a learning test; do not silently narrow a failed grid and report the original domain as passed.
- Distinguish shape acquisition, contact retention, physical release and recovery. A motion reference is a prior; missing human-to-robot finger channels require an explicit control design. Event rewards should be checked against the measured release/flight clock, and full-episode failures retained even after later success.
- Phase-local rewards do not imply independent actor gradients. A throw gain can accompany posture loss with zero ball reward in recovery. Inspect measured stage returns, actual pose and the shared optimization; do not infer a unique cause from total return or presume that increasing a weight fixes it.
- Choose a valid observation horizon. A brief diagnostic can expose wiring or numerical faults, but task regression early in a bounded run does not by itself disprove later learning. Register budget/stop rules and evaluate the final frozen checkpoint after a stop. Neither longer training nor smaller curriculum steps is universally superior.
- Select the checkpoint against physical and recovery outcomes, then evaluate on an unused noise stream/domain. Mean clones are reproducibility checks, not independent domain trials. Own-policy noise and additional stress noise require separate conclusions.
- Preserve the actual checkpoint ancestry and entry state. Target-only continuation can retain critic/Adam; changed termination or privileged observation semantics need explicit migration checks. Choose which optimizer state to restore from the actual change and checkpoint lineage.
- Freeze actual training-source hashes. If the working tree later changes, retrieve the verified source snapshot rather than overwrite local work or claim the current checkout produced the model. Archive failed attempts and posthoc selection honestly.

## Executable protocol

`python scripts/bounded_pipeline.py freeze --plan PLAN --root PROJECT --output NEW_RUN` copies listed source files and records hashes. Each `run --output NEW_RUN --stage NAME` checks dependencies and identity, executes an argv list in frozen source, enforces a wall timeout and cleans the process group. `close --output NEW_RUN` rechecks evidence/checkpoint identities. No automatic retry or continuation. Training adapters must enforce the passed `{max_updates}` inside their update loop; the supervisor checks reported actual updates but cannot prevent an opaque trainer from exceeding them. Do not describe that report check as a hard in-loop update limiter.

Report fields: `status: completed`, integer `actual_updates`, and task-specific metrics checked by dot-path predicates `eq/le/ge`. Train additionally provides a nonempty checkpoint and its SHA256. Exit code zero without a complete report fails. Nontraining stages force W&B disabled. Environment/driver/device provenance and coverage remain the adapter's responsibility; a source snapshot is not an environment image. Stage timeouts sum within the registered worker-time budget; process cleanup adds a small overhead.

The template's `task_adapter.py` must be implemented for the active project; do not run it as if already available. Keep task-specific thresholds, seeds, action dimensions, targets and physics in the project plan. Existing well-tested campaign supervisors can be used instead of this runner; reuse proven lifecycle/capacity evidence when inputs have not changed.

## Delivery boundary

Package model, normalization, exact reference, runtime action adapter, named joint contract, timing/FSM interface, raw parity trace, integrity manifest and usage instructions. Verify an independently extracted copy. Separate software parity, physical-contact closed-loop sim2sim, visual acceptance and hardware trials; recorded state playback is not a new physical simulation. Leave unknown SDK signs/zeros explicitly uncalibrated, never invent deployable mappings from simulator indices. A transport-free interface does not replace a validated communication/stop system.
