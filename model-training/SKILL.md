---
name: model-training
description: Prepare, launch or resume an actual training, fine-tuning or pretraining run using the selected local, remote or cluster environment. Support official reproduction and project-defined experiments. Skip generic ML advice, inference, evaluation and data-only work.
---

# Model training

## Establish the experiment

Follow the user's requested target, then the project configuration or existing run. Do not connect to a cluster, transfer data or allocate compute merely to plan a run. Resolve material ambiguity before spending resources. Reuse the existing experiment identity when resuming.

- **Official reproduction.** For a request to reproduce upstream results or use official defaults, follow [official defaults](references/official-defaults.md). Preserve the versioned recipe and document authorized or necessary deviations.
- **Project experiment.** Use the requested hypothesis, checked-in configuration and run history. Preserve the project baseline and record deliberate changes. For a new experiment without an upstream recipe, choose justified settings within the requested scope and make assumptions explicit. Ask only about unresolved choices affecting the experiment, data permissions or cost.
- **Resume.** Start from the original run configuration, data and checkpoint. Apply [recovery checks](references/recovery.md) before continuing. Never silently change the objective, data, effective batch, optimizer or schedule.

## Use the selected environment

Honor local device and resource limits, or the selected remote host's scheduler and project rules.

### Only on the shared `h100-15` cluster

Use the `hpc-agent` skill for submission, resource approvals and recovery. Only if the skill is absent, apply current cluster rules and this fallback.

- Run `ssh h100-15 '~/hpc-agent/bin/hpc-agent recovery-check'` for live work unless already checked. Use that CLI for task state and its locked duplicate check, Slurm for all GPU work, and registered tasks for durable stages. Keep smoke and formal training in one allocation when practical.
- Default to medium priority, or low for explicitly non-urgent work. Resume only within the approved resources and budget. Require explicit approval for 24 or more GPUs, very large or long allocations, priority or QOS increases, interrupting valid jobs, destructive changes, starting over or changing the experiment. If limits are unclear, use only explicitly approved resources.

## Validate and launch

1. Inspect current run state and avoid duplicate jobs. Record the effective configuration, command, code revision, environment, dataset identity and relevant preprocessing. Protect uncommitted work. Use a fresh output directory unless resuming a verified run.
2. Test data loading, forward and backward passes on a representative small sample. For durable runs, verify checkpoint writing and restoration, including optimizer, scheduler, scaler, step, random and sampler state when supported. Keep smoke outputs separate.
3. Check the available recovery mechanism using [recovery checks](references/recovery.md) for durable or unattended runs. Match retry limits to the authorized budget. Summarize the baseline, deviations, resources, checkpoint path and tested recovery level. Proceed with authorized work without redundant approval.
4. Report actual progress, output paths and limitations. A submitted job still needs an observed result before claiming training completed. Push code or artifacts only when requested.
