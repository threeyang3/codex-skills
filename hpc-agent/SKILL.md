---
name: hpc-agent
description: Submit, track, or recover jobs on the shared h100-15 cluster through its HPC Agent and Slurm. Use when the user, project configuration or existing job identifies this cluster. Skip other hosts, local runs, model discussions and code-only tasks.
---

# HPC Agent

## Select the target before connecting

Use this workflow only for the shared `h100-15` cluster. Resolve the destination from the current request, project configuration or existing job record, in that order. A robotics, GPU, inference or training task alone does not select a host. If the target is unclear, continue local inspection and resolve any material ambiguity before remote work. Planning alone needs no SSH.

## Operate the selected job

- For live cluster work, check the existing job and run `ssh h100-15 '~/hpc-agent/bin/hpc-agent recovery-check'` once per relevant session. Report actionable findings for the requested scope. Leave unrelated jobs untouched.
- Use `~/hpc-agent/bin/hpc-agent` for task state and Slurm actions. Run all GPU workloads through Slurm. Register long tasks, use `run-detached` for durable non-GPU work and keep predetermined stages remote.
- Before submission, inspect project changes and task state, protect uncommitted work, run CPU preflight and let `hpc-agent submit` perform its locked duplicate check. If smoke and formal runs belong together, use `--smoke-command` and `--command` in one allocation. Summarize the plan and proceed with an authorized ordinary submission without repeated confirmation.
- Use medium priority by default and low priority for explicitly non-urgent work. Require explicit approval for high priority, increased QOS, very large or long allocations, 24 or more GPUs, interrupting a normal job, destructive changes, starting over or changing the experiment. Urgency alone cannot raise QOS.
- Keep status checks read-only. Respect a user stop until the user requests continuation. When continuation is authorized, rule out a competing restart and resume the same run from a verified checkpoint within the approved resources and remaining budget. No repeat approval is needed.
- Preserve the requested model, loss, batch size, learning rate, resolution, data filters, LoRA rank, metrics and training strategy. Do not push Git changes unless requested. Report the task ID, observed status, output location and any unresolved issues.
