# Checkpoint recovery

## Determine the available recovery level

Inspect the selected environment and the current project's launcher, scheduler and supervision capabilities. Check existing evidence for the actual version and run configuration. Do not infer support or its absence from an old CLI snapshot.

- **Checkpoint saved.** Confirm a complete readable file in durable storage. This alone establishes neither resumability nor restart capability.
- **Verified resume.** Validate an explicit resume command on a small test or equivalent recent evidence. Document who or what must invoke it.
- **Verified unattended recovery.** Confirm durable supervision or an equivalent restart mechanism that survives the client, re-launches the same stage, selects a valid checkpoint and continues without interaction. Verify this end to end in an isolated test or use equivalent evidence. Scheduler requeue by itself may only restart the script.

If unattended recovery is required but unverified, continue independent validation and explain what is missing. Resolve whether supervised manual resume is acceptable before starting a run that requires unattended recovery. For ordinary runs, use the supported mechanism and disclose its limits.

## Validate continuity

Match the task, stage, dataset, code revision, configuration and output lineage. Preserve the original files. Prefer the newest complete, readable checkpoint. Verify model weights, optimizer, scheduler, scaler, global step, random state and data or sampler progress where supported. Check that the first resumed step continues the recorded run and does not overwrite prior artifacts.

If only weights are available, describe the result as a warm start. If exact recovery is impossible, ambiguous or corrupt, preserve the evidence and identify the state at risk before seeking a restart decision. Never silently restart from step zero.

## Recover within scope and budget

- Track one logical task and append recovery events. Verify no competing job or existing supervisor is already resuming it. Respect user stops, host restrictions, scheduler rules and cost limits.
- For transient preemption, host or storage failure, check service health and checkpoint integrity, then use bounded backoff on approved resources. Requeue or resume only within the existing authorization. Stop repeated identical failures with no new corrective action.
- Confirm host-memory exhaustion from scheduler evidence. Adjust host memory only within approved resource limits. For GPU memory pressure, preserve the intended training semantics. An official reproduction requires a documented equivalent execution mode.
- On divergence, persistent NaNs, invalid data, suspected leakage or objective errors, stop further spending and diagnose before retrying. Do not raise priority, add GPUs, cancel another job, overwrite outputs or start a new experiment as an automatic recovery action.
- For the same failure, allow at most two automatic configuration corrections that resubmit a job or consume training resources. Offline diagnosis and reversible local edits may continue while new evidence supports them. Respect stricter project or user limits. Validate continuation with the smallest useful check and report any decision needed.
