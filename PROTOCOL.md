# Cold Queue: matched timing in compressed CXL memory

Prospective protocol, 16 December 2026. No benchmark traces or scientific simulation outputs have been generated for this study at the time of freezing. The twelve-request compatibility fixture is separate from the study.

## Question

Does changing the alignment between memory requests and arrival gaps change the latency advantage of Zstd at 2 KiB relative to LZ4 at 4 KiB?

This extends Park, Ayers, Kim, Levis and Morris, *Rethinking Compression for CXL Memory Expanders at Hyperscale* (MICRO 2026). Their paper already studies temporal clustering, inflated bandwidth and delayed cache hits. Those ideas are attributed to the authors. Our addition is a controlled timing transformation, evaluated in their simulator.

## Inputs and execution

Use all ten released reduced profiles, tr0–tr9, at their unmodified working-set sizes. Source is pinned to `c82e43ec01b447ff7b43205bbeb1674de0d5be17`; the manifest records all profile and compressibility hashes. The six configurations are LZ4 and Zstd at 1, 2 and 4 KiB. No 512-byte results are planned because that compressibility table was not released. Original private fleet traces and the external benchmark trace tree are unavailable. These are generated workloads, not an exact reproduction of private fleet measurements.

Generate each profile once using the pinned source CLI, its original stable seeds, a clean checkout and an isolated cache. Retain the full generated request count; do not truncate a large profile or select a favorable seed. The source's reconstruction from released JSON rounds representative access counts and uses its own spatial/time models. Keep those semantics, page-remapping collisions and the code's bin definitions unchanged. The printed paper and pinned bin definitions differ; we use the pinned code rather than silently changing it. The generator's fallback `base` output is synthetic. Verify it equals `reduced` byte for byte and record only one compressed copy; never call it original fleet data.

Use the exact Python packages in `requirements.lock`, Python 3.14 and single-thread numerical environment variables. The local and Ubuntu dependency installations and source imports passed before freezing. The released JSON reconstruction does not invoke the access-count CP-SAT solver; do not switch to the config-generation path.

Use the archived x86-64 gem5 binary from Zenodo 22137537, SHA-256 `e1890b15120db4eca7ce05b627dc8f4c88bb84f6c03ff4051ac4342986fd6339`, and the unmodified 37-line fleet configuration, SHA-256 `b33b3b4d37289ce51e8fd876986fdd03a8d1039500674d04ff8eb8071ed63099`. No cache, memory, latency or simulator-tick parameter changes. Preserve source and simulator licenses.

The Ubuntu runtime requires the archived allocator, Protobuf and HDF5 libraries and sparse memory overcommit for its simulated 64 GiB address range. This does not supply 64 GiB of physical RAM. The compatibility run completed twelve authored requests; full-workload resource feasibility is still unproven. Execute isolated cloud profile jobs, at most two concurrently, without affecting the separate local training study. Local disk headroom is approximately 14 GiB, so do not generate all workload trees on this laptop.

## Matched timing

For each configuration, preserve addresses, request order, compression ratios, decompression fields and the number of requests. Parse source microsecond timestamps into exact integer nanoseconds. Preserve the first timestamp. Rotate the N−1 adjacent gaps left by floor((N−1)/2), then cumulatively reconstruct timestamps. Check the exact gap multiset, first and last times, request payload hash and total duration. No random permutation or search over rotation offsets.

Across all six configurations of a profile, check identical addresses, arrival timestamps and request ordering before simulation. Compression fields may differ as intended. This transformation changes conditional timing/locality alignment while preserving marginal gaps; it does not preserve every temporal property.

## Jobs, failures and completion

The manifest enumerates all 120 jobs: 10 profiles × 6 configurations × 2 timing conditions. Run each scientific job once, with a fixed 1,200-second wall budget and a 3,600-second generation budget per profile. No automatic retry, fallback, reduced workload or favorable-output rerun. A preparation failure leaves all affected planned jobs recorded as not run. Preserve failures, stdout, stderr, simulator configuration, statistics and raw request rows.

Primary eligibility requires successful exit, the full-completion marker and every expected request row. Each profile needs all four primary jobs, and the aggregate requires all ten profiles. If any are missing or incomplete, label the primary incomplete and do not calculate an average over survivors. The source's 99.99% completion gate is retained only as a separately labelled descriptive flag; it does not qualify a primary job. No common-prefix replacement of the primary endpoint.

Read latency from saved request rows, not rounded simulator summaries. Keep zero-latency rows, including the initial zero observed in the compatibility fixture. Require all four final DRAM read-byte counters and a positive total. Use nearest-rank P95/P99 and the last counter value for each controller. A timeout or parse failure cannot become a valid primary result just because a partial log exists.

## Endpoints

For each profile and timing, define latency benefit as 100 × (mean latency of LZ4/4 KiB − mean latency of Zstd/2 KiB) / mean latency of LZ4/4 KiB. The primary profile value is rotated benefit minus original benefit, in percentage points. Report all ten values, their mean, median and range. If all ten qualify, report a percentile interval from 10,000 profile bootstrap draws with NumPy seed 834715. This is conditional descriptive evidence from ten fixed released profiles and one generation per profile, not a general fleet or hardware guarantee.

Keep all six configurations, failures, completion counts, mean/P95/P99 latency, hit/miss counts, zero-latency counts, memory traffic and bandwidth inflation available as secondary evidence. Preference reversals and the best observed configuration are secondary; an oracle winner is not a deployable learned selector. No claim of a better codec, a new temporal-clustering discovery or production speedup.

## Preservation and validation

Save the first outputs before inspecting scientific outcomes. Gzip generated evidence with deterministic headers; verify its decompressed SHA-256 before removing the generated raw copy. Record raw/compressed hashes and lengths. Keep original failed attempts and protocol changes visible. Retrieve cloud artifacts and bind each to the exact execution commit and profile. Independently check request accounting, timing invariants, latency sums/tails, controller totals and primary arithmetic. A same-code fresh aggregation is a reproducibility check, not an independent simulator implementation.

Build the website only from terminal validated evidence. It will distinguish saved simulation from live hardware, show the primary finding and limitations first, and provide a practical trace-design review desk with charts, a memory-path SVG, timing comparison, notes and exports. Perform UI/copy, native interaction, responsive, recovery and export checks. GitHub creation, CI success, Pages deployment and hosted file equality are separate gates. No outreach is authorized.
