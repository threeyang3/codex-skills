# Reproducing official training defaults

Use this reference when the user requests the official recipe or upstream reproduction. For a project-defined experiment, use its own baseline and track intentional differences.

## Identify the baseline

Match the exact model variant, training method, dataset recipe and software release. Prefer an upstream config or example command, then release-specific documentation, then a checked-in project config that verifiably mirrors that version. Record the file or URL and revision with the run.

If the requested official baseline cannot be identified, explain the missing evidence and resolve the ambiguity before claiming or launching a reproduction. Continue independent setup and checks. Do not guess settings from a different model or a third-party tutorial.

## Compare effective settings

Resolve inherited defaults, preprocessing, data selection, optimization, objectives and framework behavior. Preserve upstream defaults when flags are omitted. Keep the official entrypoint and source configuration available for comparison.

- Record each explicit user override, its source and effect. Label a modified experiment accurately if it changes the comparison.
- Minimize necessary environment or interface changes, such as paths, cache locations, launcher wiring, host memory or dataset field names. Check that the adaptation preserves training semantics.
- A different loss, head, label set, effective batch, tokenizer, resolution, sequence length or sample distribution can change the experiment. Do not silently retune to fit resource limits. Use documented equivalent execution options or obtain direction when the trade-off is unresolved.

Before a formal reproduction, compare the resolved settings and preprocessing against the baseline. Resolve unexplained differences before launch. Save the original configuration, effective configuration, differences and reasons alongside the command, environment, code revision, dataset version, resource request, effective batch, seed and output location.
