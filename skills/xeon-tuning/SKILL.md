---
name: xeon-tuning
description: "Tune, configure, profile or benchmark software, workloads, BIOS/OS settings or performance tools on Intel Xeon, including Intel-based cloud instances (AWS m7i/m8i/c7i/r8i, GCP C3/C4, Azure) (Granite Rapids/Xeon 6, Emerald/Sapphire Rapids, Sierra Forest; AMX, QAT, IAA, SNC/NUMA, Priority Core Turbo). Routes to the matching Intel Optimization Zone guide, e.g. MySQL, PostgreSQL, Cassandra, Kafka, Spark, Gluten, NGINX, Envoy, Kubernetes, vLLM, TensorFlow, NumPy, scikit-learn, XGBoost, Redis vector search, zstd/zlib, VTune, PerfSpect, PCM, perf/PMU counter availability on cloud VMs."
---
<!-- TODO(expert): review the trigger wording in `description` above. -->

# Intel Optimization Zone router

This skill tells you **where** Intel's tuning guidance lives. It does not contain the guidance itself. Load as little as possible: one index line, then one guide.

## 1. Locate the guides

- **Local (preferred):** if `${CLAUDE_PLUGIN_ROOT}/llms.txt` exists, the whole repo is installed at `${CLAUDE_PLUGIN_ROOT}`. Read guides from `${CLAUDE_PLUGIN_ROOT}/<path>`.
- **Remote (fallback):** if that path is missing, or the text above still literally says `CLAUDE_PLUGIN_ROOT`, fetch the index from `https://raw.githubusercontent.com/intel/optimization-zone/main/llms.txt`. Fetch guides from `https://raw.githubusercontent.com/intel/optimization-zone/main/<path>`.

## 2. Find the one matching guide

Search `llms.txt` for the user's software or workload (e.g. `kafka`, `postgres`, `vllm`, `qat`). Don't read the whole file. Each line gives the guide path, the CPUs it states, the workload, keywords and **See also** (related guides in other sections).

The sections match the repo:
- `software/`: per-application guides. Start here when the task names a product.
- `workloads/`: benchmark harnesses: TPC-H, TPC-DS, cassandra-stress, HPC.
- `tools/`: performance analysis and monitoring: PerfSpect, VTune, PCM, gProfiler.
- `hardware/`: NUMA/SNC, PMU availability on cloud, Priority Core Turbo, E-core prefetch, scaling.

Read the matching guide. Open a **See also** guide only when the task needs it, for example multi-socket/SNC placement, BIOS or power settings, profiling, or scaling problems. Many software guides already include their own NUMA advice.

## 3. Apply it safely

1. Check the guide's stated CPU/platform against the target (`lscpu`, `numactl -H`). If they differ, say so before recommending anything.
2. Change one setting per run, and measure before and after with the guide's method.
3. Get explicit user consent before any BIOS, MSR, CLOS/SST, kernel-boot or sysctl change, or anything that needs a reboot.
4. Cite the guide path for every recommendation. If the guide doesn't state a gain or risk, say so; don't invent one.
