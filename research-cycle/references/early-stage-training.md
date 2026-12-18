# Early-stage RL: redesign, train, then judge

Use when the task has not been learned, the user challenges conservative experiments, or a simulator training run stops on an individual episode. This supplements the existing experiment record; it is not another approval checklist or a grant of compute/real-robot permission.

## Match intervention scale to the research stage

A non-converged system need not be restricted to tiny coefficients, a frozen base or small residual heads. Start from the task bottleneck: reward, observation/target geometry, timing, action authority, architecture, curriculum and optimizer. When within the user's scope, make a coherent substantial redesign, train it adequately and compare it against a retained baseline. Name the bundle and its changed assumptions; use follow-up ablations for component attribution instead of making every early step an isolated micro-ablation. Avoid turning repeated small diagnostics into a substitute for learning.

## Audit the effective objective first

Before concluding that the algorithm or architecture cannot learn, inspect the actual optimized loss and observed weighted reward contributions: units and dt scaling, event frequency, phase activation, saturation/near-zero regions, termination effects, return/advantage normalization and task/prior/regularization competition. Where useful, compare gradients or action-response sensitivity. A coefficient table alone neither proves imbalance nor adequate signal. Investigate reward-weight imbalance early, but do not assert it as fact without evidence. Repair lost task signal or a conflicting prior at a meaningful scale; do not increase every weight blindly.

## Give learning enough experience

Separate (1) engineering smoke tests, (2) development learning curves, (3) capability confirmation. Record fresh transitions, effective target-bearing samples, episode coverage, accepted optimizer updates, epochs/reuse and independent seeds separately from evaluation episodes and consumed time. A few dozen episodes or eight updates are a pilot, not a universal negative result or convergence test.

Measure throughput and choose task-appropriate exposure/evaluation milestones within the actual budget. Continue an authorized healthy run through planned learning-curve checkpoints; do not stop merely because an early checkpoint misses the final skill. Use a learnable curriculum with feasible targets and adequate reaction time, then add sensing noise/dropout and broader domain coverage. Disclose privileged targets and never equate their success with causal perception. Keep a held-out final evaluation, appropriate repeats and uncertainty before a capability claim. Freezing the base is a design factor, not a permanent requirement: consider training or progressively unfreezing task-relevant parameters with stability monitoring when authorized.

## Simulator failure containment, not automatic global shutdown

In simulation, a finite, isolated environment's fall, miss, joint-limit or speed violation normally ends that episode, records its terminal failure and resets that environment. Keep the numerical thresholds and actual violation evidence. Do not continue stepping an unsafe episode merely to collect reward. Verify reset restores state, caches, history and contact bookkeeping and that the failure cannot contaminate other slots or the optimizer. Record terminal observations/rewards and correct termination versus time-limit bootstrap; never replace failure with a successful reset state or remove it from the denominator.

The severity of an episode outcome and the scope of the required shutdown are different axes. The name `hard` in an old wrapper does not by itself justify stopping all training. Global/worker stop is appropriate for a demonstrated or unresolved shared-system fault: non-finite solver/state/gradient propagation, cross-environment contamination, failed reset/isolation, broken action mapping/protection, corrupt data, unknown resource ownership, or a predeclared batch-level failure-rate/budget limit. Isolate a non-finite slot only when the implementation proves it cannot spread; otherwise apply the registered worker-stop procedure. Only the authorized operator may stop an identified worker. A read-only monitor immediately reports the fault and preserves evidence within its remit. Never apply simulator auto-reset reasoning to real-robot safety stops.

For a legacy wrapper that raises a process-wide exception on every local violation, propose an environment-local termination/reset path. Implement and test it prospectively when the plan allows the change. Preserve the old stopped attempt and its costs. Do not blindly catch all exceptions, change limits, rewrite history or resume a frozen executable unchanged.

## Keep the training path moving

Use a stable validated runner. Batch normal units under one explicit experiment plan with automated checks; do not require a new package or prose review for every ordinary unit or checkpoint. Run read-only analysis, evidence review and reporting alongside healthy training where resources are isolated. New algorithm/termination changes and systemic faults need proportionate tests/review; that review should address the changed risk, not duplicate every past check. Record a concrete blocker when continuation is unsafe or outside budget, and resume authorized independent work. Preserve old results, all failures, permissions and shared resource limits.

## Training blocks are not scientific endpoints (2026-11-14 clarification)

A timed block, rotation, checkpoint named `final`, process exit or review tranche is an execution boundary, not evidence of learning sufficiency. Early development evaluation is useful; label it as a checkpoint observation and continue only within current authorization. Before a convergence/route-failure claim, inspect actual optimization and task trends (policy/value losses, KL, entropy/std, accepted/rejected updates, effective task exposure, phase rewards, complete comparable evaluations). Missing metrics remain missing. A flat PPO surrogate or minimum update count alone does not establish convergence; persistent low capability requires mechanism review, not relabeling as successful convergence.

If a user authorizes sustained blockwise training, verify the scheduler actually restores full continuation state and has an executable next-block/renewal path with ownership and bounded resource protection. A terminal review event followed by process exit is not autonomous continuation. Administrative evaluation censoring is separate from a broken model/runtime; do not let a completeness assertion silently become a scientific global-stop rule. Prepare fixes prospectively without changing frozen execution history. A later user stop overrides prior continuation authority immediately; do not deploy or invoke a renewal mechanism until reauthorized.
