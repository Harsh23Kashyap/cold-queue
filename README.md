# Cold Queue

A completion-sensitive timing audit of CXL compression simulation, with a saved-job review desk and a separate local gap-rotation lab.

[Interactive review](https://harsh23kashyap.github.io/cold-queue/) · [Original protocol](PROTOCOL.md) · [Unrun-only follow-up](UNRUN_PROFILE_FOLLOWUP.md) · [Findings](FINDINGS.md)

**Both strict primaries are incomplete.** The original attempt qualified five of ten profiles. A separately frozen follow-up ran only the previously unexecuted tr7/tr8 profiles and raised the labelled secondary collection to seven of ten. tr3/tr4/tr6 still omit expected latency rows. There is no survivor-average primary mean or bootstrap interval.

All 120 saved jobs in the combined labelled secondary collection meet the source-style 99.99% descriptive completion flag. They are missing 164 latency rows in total. The flag does not meet this audit’s registered all-request gate. Means, P95/P99, zero-latency counts and traffic describe the saved rows only; no absent tail is imputed or silently removed.

## Source and research scope

Haneul Park, Grant Ayers, Nam Sung Kim, Philip Levis and Brian Morris, [Rethinking Compression for CXL Memory Expanders at Hyperscale](https://sing.stanford.edu/site/assets/publications/park-micro26.pdf), MICRO 2026. The full 15-page paper, 18 figures and three tables were read. [Pinned COLA source](https://github.com/google-systems-research/cold-memory-model/tree/c82e43ec01b447ff7b43205bbeb1674de0d5be17) and [archived release](https://doi.org/10.5281/zenodo.22137537). This uses all ten released synthetic reduced profiles, not private fleet traces, source hardware or unavailable external benchmarks.

The registered transform rotates adjacent arrival gaps by a fixed offset while retaining request order/payload, first/last timestamps, total duration and exact gap multiset. It changes timing/locality alignment without preserving every temporal property. The paper already studies locality and timing; this is not claimed as a newly discovered phenomenon, improved codec or production speedup. All six LZ4/Zstd × 1/2/4 KiB controls remain available.

The original tr7/tr8 download failures occurred before simulation. The one-time prospectively frozen follow-up changed no runner, source, binary, generation seed, timing transform or budget. It ran unexecuted scientific jobs, not repeats of completed ones. Original and follow-up run/commit/artifact receipts remain separate. No scientific retry loop, common-prefix replacement or favorable-output selection was used.

## Review application

Inspect every saved profile/job, full-request and 99.99% gates, exact denominator, missing count, means/tails, zero rows, hits/misses, four controllers and simulated read traffic. Exports carry the paired timing job, both incomplete primary states, notes, limits and artifact hashes. The completion matrix does not round missing rows into “100% complete.” Notes stay local.

The separate local lab accepts up to 200 integer nanosecond gaps and illustrates the fixed rotation from a stated 0 ns start. Exact timestamps and a shared-axis figure show what is preserved. It is authored/user-entered data, not a measured trace, simulator or latency/codec predictor. It uploads nothing.

## Verification

Independent streaming checks recomputed all 120 saved metric records, verified 960 gzip archives and 60 exact timing pairs. They retained zero-latency rows and final counters, without storing duplicate raw uncompressed trees. The checks independently verify accounting/transformation invariants, not gem5 itself or a hardware model. Raw ZIPs remain retained separately with digests; they are not runtime assets or included as gigabytes in the repository.

Python 3.12+, NumPy for the original aggregator, and Node for local-lab verification:

```sh
python3 validate_release.py
python3 check_gap_lab.py
node --check site/app.js
python3 scripts/build_site.py
python3 -m http.server 4723 --directory site
```

The release validator checks 30 scientific seals, all 120 projected jobs, cohort provenance and both failed primary gates. Pages checks saved evidence; it does not run the simulator. The raw archive check scripts require the retained ZIPs under the documented original/follow-up QA directories; their exact artifact IDs/digests are in the receipts. GitHub artifact availability is time-limited, so those checks are not represented as a self-contained raw-data rerun from the compact website alone.

The prospective original science release was14899312f4bbf0d9aa6a84bb08074c8e4a9de7e3, workflow49699129001. The unrun-only follow-up freeze was4ec8f2842462c35561c5a8d53a58dfd8fbfc82ad, workflow49717755500. The site is a later presentation release. Original platform failures remain in PLATFORM_HISTORY.md and repository history. Source and archived simulator notices remain separate; paper figures/private inputs are not redistributed.

Native checks cover actual completion deficits, follow-up provenance, all selector axes, notes Undo, actual JSON/Markdown readback, invalid/exact gap inputs, responsive and large-text repairs, evidence recovery and editor Cancel/rebind. Spoken screen reader, real device/full browser zoom, OS reduced motion, denied storage, complete contrast and performance audits remain gaps. No scores are invented. No outreach is sent.
