# Experiment protocol and evidence ledger

Use one record per experiment, adapted to the project's existing files. Fill the protocol before execution and complete its result fields afterward. An absent measurement stays unknown. This template authorizes no run, budget extension, reset of a closed budget or external publication.

## Protocol

Before a scientific training/evaluation launch, complete six items in the existing contract or `runs/<experiment>/protocol.md`:

| Item | Required meaning |
| --- | --- |
| Question/hypothesis | Scope, mechanism or expected contrast; source of any baseline number. An exploratory question is labeled as such, not disguised as confirmation. |
| Success rule | Main metric, denominator/independent unit, effect or condition, frozen evaluation and uncertainty appropriate to the claim. |
| Failure/stop rule | Ordinary no-gain decision at specified exposure/evaluation, engineering invalidity and severe protection separately; absence of early success need not stop learning. |
| Maximum runtime | Explicit clock, cumulative scope, absolute cap, compute budget, evaluation/cleanup reserve; any adaptive continuation trigger/cap frozen in advance. |
| Default after failure/timeout | Stop and preserve/report, bounded authorized retry, or hold the affected action for a decision; specify the cause each response applies to. |
| Baseline and intervention | Comparator, changed and held variables, planned contrasts. Single factor, factorial or system comparison as appropriate; unchanged frozen reevaluation is also valid. |

Map these to the fields below or link exact approved values. Retrieve verified facts and prior decisions before asking; missing material choices remain unresolved, while routine implementation details can be completed within authorization. Do not fabricate thresholds or unmeasured baseline values. These are necessary conditions, not run authorization. Routine software regressions reuse their existing test contract; no six-field paperwork for each unit test.

For new runs, keep `protocol.md` (frozen before launch), append-only `decisions.md` (intent then actual intervention/evidence), and a roughly one-page `summary.md` (at closeout, including interruptions). Existing PROTOCOL/REPORT/STATUS files can fulfill these roles by precise links or summary sections; do not move historical evidence or duplicate authoritative values. Give prospective protocol revisions distinct versions and preserve the original acceptance and data.

```yaml
identity:
  question: null                 # scoped question; falsifiable hypothesis when applicable
  question_type: null            # exploration / mechanism / recipe / capability
  task_and_capability_level: null # current milestone, final goal and diagnostic scope
  code_config_assets: null       # version, commit, dirty diff and relevant hashes
  checkpoint_lineage: null       # initializer, retained updates, optimizer/normalizer state
  evidence_locations: []         # private project paths; sanitize before sharing
design:
  hypothesis: null
  alternatives: []
  falsifying_observation: null
  intended_intervention: null
  comparison_design: null       # single factor / factorial / system / unchanged reevaluation
  planned_contrasts: []         # attribution and interaction claims; limits for bundles
  matched_control: null
  fixed_variables: []            # exogenous task, state, information, actions, constraints
  privileges_and_extra_compute: []
  actual_optimizer_and_objective: null # inspected implementation/version, not a label
  predicted_mechanism: null      # event -> objective -> gradient -> update -> function
data:
  independent_unit: null         # source trajectory / collection batch / independent trial
  source_groups_and_splits: null # isolate related clips; identify development reuse
  events_clips_independent_sources: null # separate counts, not interchangeable N
  leakage_and_reset_audit: null  # verified evidence, risk or unknown
  coverage_axes: []             # position, timing, direction, speed, racket, ready/recovery
  storage_plan: null            # expected full output/temporary cost, save cadence, retention purpose, review trigger; experiment-storage
exposure:
  arms_seeds_initial_states: null
  samples_updates_epochs: null
  maximum_runtime: null        # explicit value, clock, cumulative scope; required before launch
  budget_and_authorization: null # train/diagnostic/eval reserve, resource/time limits
  repair_budget_and_exit: null   # bounded engineering allowance; protect planned train/eval
  adaptive_continuation_rule: null # none or predeclared trigger, finite cap and eval handling
  evaluation_points: []
  comparable_exposure_rule: null # handling unequal early stops and selected checkpoints
decisions:
  implementation_data_validity: null
  hard_severe_event_protection: null
  ordinary_learning_failure_response: null
  functional_metrics_and_denominators: null
  minimum_meaningful_effect: null # task-specific; when comparing functional gains
  promotion_rule: null
  stop_loss_rule: null          # ordinary failure line, minimum exposure and evaluation point
  default_action_after_failure: null # required before launch; ordinary vs severe, retry bounds
  post_stop_diagnostic_or_evaluation: null # only if validity and authorization permit
  next_action_for_each_outcome: null
  inconclusive_rule: null        # insufficient exposure/evaluation; no automatic extension
```

Derive thresholds, seeds, exposure and budgets from the task's constraints and baseline. Do not fill these fields with historical constants by default. Record any revision, its reason and timing; a new criterion does not erase an earlier failed registered criterion. Map fields into the existing project record and omit irrelevant ones with a reason; this is not an additional form for every discussion.

## Results in the same record

```yaml
results:
  actual_intervention: null     # measured activation, exposure and deviations
  deviations_and_revisions: []  # decision timestamps, planned vs exploratory, inference impact
  actual_samples_and_budget: null # consumed vs retained training; no pooling unlike lineages
  actual_optimizer_steps: null
  independent_functional_evaluation: null
  outcomes_and_uncertainty: null # per-arm/seed, confidence appropriate to independent units
  all_terminations: null        # success/failure/truncated/unknown, counts and denominator
  selected_checkpoint_and_rule: null # distinguish endpoint and posthoc best selection
  artifacts: []                # raw episodes, manifest, command, hashes; stay in project
  implementation_status: null
  experiment_validity: null
  capability_gate_status: null
  budget_status: null           # open/closed under actual authorization
  storage_review: null          # required closeout check: scope/time, bytes/growth, consumers, action, verification/loss or explicit pending reason; experiment-storage
inference:
  observations: []
  conclusion_and_scope: null   # supported / scoped negative / unresolved; existing project vocabulary
  supported_conclusions: []
  unsupported_conclusions: []
  confounds_and_unresolved_alternatives: []
  decision_and_scope: null      # retain / stop / repair / defer; practical decision vs causal claim
  follow_through: null          # responsible role, proposed/implemented/blocked, evidence pointer
  missing_discriminating_evidence: [] # why unresolved; not a reflex request for more runtime
  next_falsifying_experiment: null # optional bounded proposal; no obligation or permission to run
```

## Compact claim ledger

| Claim and scope | Type | Evidence and counterevidence | Independent unit / exposure | Status and limit | Next falsifier |
| --- | --- | --- | --- | --- | --- |
| State a task/version/distribution-specific claim | Observation / causal attribution / hypothesis | Exact artifact and measurement; include contrary results | Source groups, seeds, retained lineage and comparable budget | Supported / contradicted / untested; what is not established | Smallest experiment that could overturn the judgment |

Preserve this distinction in prose: “The objective activated and parameters changed” is an observation; “the intervention improved return quality versus matched controls” requires functional outcome evidence and uncertainty; “a shared gradient caused the failure” remains a hypothesis without a discriminating intervention.

## One-page decision summary

Use a concise summary, with detailed data/plots/logs linked rather than deleted to meet the length target:

- **Conclusion and scope:** supported, scoped negative, or unresolved in the project's vocabulary; state the evidence and task/version/distribution. List execution validity separately. A failed promotion rule is not proof of universal ineffectiveness; invalid or interrupted execution does not falsify the hypothesis.
- **Key comparison:** baseline and candidate, actual exposure, metrics with full denominators and appropriate uncertainty, all terminations/unknowns, selected-checkpoint rule; link the frozen evaluation and raw evidence. No plot is required if a table/log answers the question.
- **Anomalies and adjustments:** engineering failures, retries, tuning and protocol revisions, cumulative cost, retained vs discarded updates, and their effect on comparability.
- **Decision and next action:** zero to two actions within the current scope, owner and implemented/proposed/blocked status. For unresolved evidence, name the specific gap and what would distinguish alternatives. A stop/retain decision is sufficient; do not invent two new experiments to fill the template.

Do not interpret the three conclusion labels as proof that a general hypothesis is true or false. Keep implementation validity, scientific inference, capability promotion and authorization distinct. A wider interval and an interval that excludes a meaningful gain support different decisions even when both point estimates are small.

## Closeout review

- Does the actual intervention match the hypothesis and control, including initial states, clocks, privileges and exposure?
- Do measurements establish the named capability level, and are all terminations and unknown endings accounted for?
- What improved relative to both the matched control and starting checkpoint? What remains unsupported?
- Did the experiment distinguish the live explanations? If not, specify the confound or missing measurement rather than inventing a cause.
- What decision follows, who owns it, and has it actually been implemented? A valid negative result can close a recipe without identifying a unique root cause; preserve inconclusive evidence as such. Do not relabel a new recommendation as a historical action.
- Is the next action within existing authorization and an open budget? A tested narrow repair can proceed within scope; a stopped/closed campaign does not restart itself.
- Was [experiment storage](../../experiment-storage/SKILL.md) checked for this completed, failed or interrupted run? Record actual growth and retained uses, verified cleanup or no action, and any unresolved scope. No baseline means unknown growth; a written skill alone is not an executed check. Review only this run/shared dependencies unless broader accumulation justifies a full scan.

For public skill maintenance, distill only reusable methods and necessary de-identified examples. Keep raw logs, weights, credentials, personal/company details and internal records in the project. Put any retained historical version defect or numerical threshold in a labeled non-default case with its applicability and unresolved limits.
