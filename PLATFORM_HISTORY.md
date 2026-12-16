# Cold Queue

Work in progress: a matched-arrival-order diagnostic related to *Rethinking Compression for CXL Memory Expanders at Hyperscale*, by Haneul Park, Grant Ayers, Nam Sung Kim, Philip Levis and Brian Morris ([paper](https://sing.stanford.edu/site/assets/publications/park-micro26.pdf)).

The first workflow is a **platform preflight only**. It checks whether the authors’ archived x86-64 Linux gem5 binary can execute its published trace-cache configuration on an Ubuntu runner. Twelve authored requests are a compatibility fixture, not experimental evidence of any performance gain.

The intended study will hold memory requests and the inter-arrival-gap multiset fixed while changing their alignment. The scientific protocol, full inputs and comparisons will be frozen before measurements. No study result or deployed application is claimed at this stage. Raw private fleet traces are unavailable.

Source artifact: [COLA artifact branch](https://github.com/google-systems-research/cold-memory-model/tree/c82e43ec01b447ff7b43205bbeb1674de0d5be17), [archived release](https://doi.org/10.5281/zenodo.22137537). Source and simulator licenses remain with their authors; the workflow downloads them from those sources and retains their original notices. No downloaded paper or private execution history is included here.

Independent work by Harsh Kashyap. No affiliation or endorsement implied.

The first platform attempt (`49696446326`) stopped before simulation because Ubuntu lacked `libtcmalloc_minimal.so.4`. Its failed report and logs are retained. The follow-up installs Ubuntu’s `libtcmalloc-minimal4t64` package and records the linked-library inventory; it does not change the simulator, fixture or scientific outcomes.

The second attempt (`49696759263`) resolved the allocator but stopped before simulation for missing Protobuf and HDF5 shared libraries. Its `ldd` inventory identified all three remaining library files. The next environment correction installs their official Ubuntu runtime packages; the simulator checksum, request fixture and pass criteria remain unchanged.

The third attempt (`49697125366`) resolved the shared libraries, then stopped while mapping the published 64 GiB simulated address space. The fourth preflight enables Linux memory overcommit on the disposable runner and saves the before/after policy and memory inventory. This permits sparse virtual mapping; it does not provide 64 GiB of physical RAM or guarantee that full scientific runs will fit. The source hardware configuration and the twelve-request fixture are unchanged.

The fourth attempt (`49697817889`) stopped earlier during package-index acquisition: an unrelated preinstalled Microsoft repository returned HTTP 403. No compatibility fixture ran and no artifact was produced. The next attempt restricts APT to Ubuntu’s existing signed `ubuntu.sources`; signature verification remains enabled.

## Frozen study

The fifth platform attempt (`49698016310`) completed all twelve authored requests. The generator dependency preflight (`49698636334`) also passed on Ubuntu with the exact local package versions. These clear compatibility gates, not the scientific workload.

[Protocol](PROTOCOL.md) and [120-job manifest](STUDY_MANIFEST.json) are committed before scientific execution. Ten full released profiles, six configurations and two matched timing conditions are retained. A missing or incomplete primary job prevents the ten-profile aggregate; failed outputs remain visible. The study workflow is manual and has no automatic scientific retries. The application and scientific findings are still pending.
