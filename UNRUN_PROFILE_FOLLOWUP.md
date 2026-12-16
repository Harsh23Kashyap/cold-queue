# Prospective infrastructure follow-up for previously unrun profiles

Recorded after first workflow49699129001became terminal and after inspecting ONLY the preparation-failure artifacts fortr7/tr8. The other eight profiles’ scientific measurements have not been inspected. Original protocol/results remain unchanged. This is an explicit one-time follow-up, not an automatic retry loop or a replacement of the original primary.

Both failed profiles reached no trace generation or simulator call:tr7timed out requesting the official Zenodo record;tr8receivedHTTP504while acquiring the pinned binary. All24 scientific jobs were recorded not_run_due_preparation_failure. They therefore have no scientific execution to rerun. Preserve those first statuses and their artifacts.

Execute ONLYtr7/tr8 once in a new workflow, using the exact original runner, manifest, source, binary hash, config, Python/dependency locks, generation seeds, two-profile concurrency and all budgets. Change only the workflow matrix and artifact name, so old evidence cannot be overwritten. Do not modify the runner to add retries or use another binary. If preparation fails again, retain that state; do not loop. No completed or attempted simulation from the first eight profiles may be repeated.

The original primary remains incomplete. After the follow-up is terminal, a separately labelled follow-up collection may combine the untouched original eight profile ledgers with the first scientific executions of these two profiles. Preserve provenance per profile/run and still apply the original strict full-completion requirements. If any required simulation is incomplete, report that follow-up primary incomplete too; no survivor mean/common-prefix replacement. Do not label the combined set as the original uninterrupted first run. No configuration selection or inference tuning may use the successful profiles’ outcomes.

The first-run data and failures will remain separately accessible and hashed. No new hypothesis, timing transformation, endpoint, workload, source version, prefix or codec setting is introduced. No fleet/hardware/production claim or outreach.
