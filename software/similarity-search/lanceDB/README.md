
# Lance IVF_PQ Exact Partition Assignment Optimization Guide

This guide describes how Lance and LanceDB accelerate IVF_PQ index construction on Intel Xeon 6 processors by using Intel Advanced Matrix Extensions with FP16 (`AMX-FP16`) for exact partition assignment.

Starting with Lance v11.0.0, supported workloads automatically replace the default approximate HNSW search over IVF centroids with an exact, batched vector-to-centroid calculation. No application code or configuration changes are required.

## Table of Contents

- [Overview](#overview)
- [Key Benefits](#key-benefits)
- [Requirements and Configuration](#requirements-and-configuration)
- [How It Works](#how-it-works)
- [Performance Tuning](#performance-tuning)
- [Benchmarks](#benchmarks)
- [Verification and Reproduction](#verification-and-reproduction)
- [FAQ](#faq)
- [References](#references)

## Overview

When building an IVF index, Lance must assign every vector to its nearest partition centroid. The original path builds a small HNSW graph over the centroids and searches that graph for each vector. Because the search is approximate, some vectors can be assigned to a non-nearest partition.

The optimized path introduced by [lance-format/lance#8540](https://github.com/lance-format/lance/pull/8540) calculates the distance from every vector to every centroid. It batches 32 vectors and uses an AMX-FP16 GEMM kernel to make exact assignment practical at production scale.

```text
Default:    1 vector  -> HNSW search over K centroids -> approximate nearest partition
Optimized: 32 vectors x K centroids -> AMX-FP16 GEMM -> exact nearest partition
```

### Key Benefits

- **Lower search latency:** 1.60x-2.14x lower p50 query latency at equal recall@10 targets from 0.90 to 0.97 in the tested 100M-vector, 10,000-centroid workload.
- **Practical exact index construction:** Virtually the same end-to-end IVF_PQ build time as the default HNSW approximate assignment path (1,678 s vs. 1,641 s), while avoiding the 2.67x build slowdown (4,488 s) of exact assignment on AVX-512 without AMX.
- **Higher recall at identical query settings:** Exact assignment consistently achieves higher recall@10 than the default approximate path at the same `nprobes` and `refine_factor` across all 84 tested operating points.
- **Transparent enablement:** The optimized path is selected automatically when the data, binary, operating system, and processor meet the requirements.

## Requirements and Configuration

### Supported Software

| Component          | Requirement                                                                   |
| ------------------ | ----------------------------------------------------------------------------- |
| Lance              | v11.0.0 or later                                                              |
| LanceDB Python SDK | v0.38.0 or later, bundling Lance 11.0.0                                       |
| Operating system   | Linux x86_64                                                                  |
| Python wheel       | `manylinux_2_28` wheel includes the AMX kernel; `manylinux_2_17` does not |

### Supported Hardware

The optimized path requires an Intel Xeon 6 P-core processor with AMX-FP16 support, such as Granite Rapids. It was tested on an Intel Xeon 6983P-C.

Intel Xeon processors from generations 4 and 5 support AMX-BF16 and AMX-INT8, but not AMX-FP16, so Lance keeps the default path on those processors.

### Workload Requirements

The exact AMX path is selected only when all of the following conditions are met:

| Requirement         | Value                                                   |
| ------------------- | ------------------------------------------------------- |
| Vector type         | `fp16`                                                |
| Distance metric     | Dot product                                             |
| Vector dimension    | At least 32                                             |
| Number of centroids | At least 32                                             |
| Processor features  | `amx-tile` and `amx-fp16`                           |
| AMX permission      | Linux grants `XTILEDATA` through `arch_prctl`       |
| Disable switch      | `LANCE_DISABLE_AMX` is not `1`, `true`, or `on` |

If any condition is not met, Lance uses the default path and behaves as before.

### Build Requirements

At build time, Lance tries the following compilers in order:

1. The compiler specified by `LANCE_AMX_FP16_CC`, if set.
2. The default `cc` compiler.
3. `clang-18`, `clang-17`, and `clang-16`.

The kernel requires Clang 16 or later, or GCC 13 or later. No Cargo feature is required. If no compatible compiler is found, Lance skips the AMX-FP16 kernel and emits a warning.

### A/B Testing and Rollback

Disable the optimized path for index construction with:

```bash
export LANCE_DISABLE_AMX=1
```

The variable is read once per process. Build the same dataset once with the default setting and once with `LANCE_DISABLE_AMX=1`, then compare search latency at equal recall.

## How It Works

### Default Approximate Assignment

The default path creates an HNSW graph over the IVF centroids and searches the graph independently for every input vector. Its graph parameters are fixed at `ef=15`, `ef_construction=15`, and 12 edges per node.

Because graph traversal can stop at a local candidate, the selected centroid is not always the true nearest centroid. A vector assigned to the wrong partition can require a larger `nprobes` value during search, increasing the amount of data scanned per query.

### Exact Assignment with AMX-FP16

PR #8540 converts partition assignment into a batched matrix multiplication:

```text
N input vectors x K centroids -> vector-to-centroid dot products -> exact nearest centroid
```

The implementation uses:

- AMX-FP16 tile matrix multiplication with FP16 inputs and FP32 accumulation.
- Blocks of 32 vectors, allowing the centroid table to be reused across the batch.
- The same AMX kernel for k-means assignment during IVF training.

An AMX tile instruction calculates a 16 x 16 block of dot products. Processing one vector at a time uses only one of the 16 result columns, while a batched matrix multiplication can use the full tile.

### Interaction with Other AMX Users

The kernel loads its tile configuration on entry and releases it on exit. This allows the same process to use other AMX-enabled libraries, such as oneDNN through PyTorch or ONNX Runtime, without leaving a conflicting tile configuration active.

### Search-Time Behavior

At query time, Lance compares the query with every centroid to select the nearest `nprobes` partitions. The optimized implementation can process centroids with AMX, but a single query uses only a small fraction of each tile. Most of the measured search improvement therefore comes from better partition assignment during index construction rather than from query-kernel acceleration.

## Performance Tuning

### Choose the Centroid Count Based on Build and Search Priorities

Exact assignment performs work proportional to `N x K`, where `N` is the number of vectors and `K` is the number of IVF centroids. The default graph path scales approximately with `N x log(K)`. As a result, the build-time cost of exact assignment grows linearly with the centroid count.

The benchmark below evaluated 10,000 centroids (`centroid for IVFPQ = 10000`).

### Compare at Equal Recall

Do not compare two indexes using only a single `nprobes` value. Exact and approximate assignment produce different partition layouts. Instead:

1. Sweep `nprobes` and `refine_factor` for both indexes.
2. Select the lowest-latency operating point that reaches the target recall.
3. Compare p50 latency at the same recall target (and compare recall@10 at identical `(nprobes, refine_factor)` pairs).

The benchmark used:

```text
nprobes       = {5, 8, 12, 16, 20, 25, 32, 40, 50, 65, 80, 100}
refine_factor = {10, 15, 20, 25, 30, 40, 50}
```

This creates 84 operating points per index.

## Benchmarks

### Test Environment

| Item             | Configuration                                                                       |
| ---------------- | ----------------------------------------------------------------------------------- |
| Machine          | Tencent Cloud S9e cloud instance                                                    |
| Processor        | Intel Xeon 6983P-C, Granite Rapids (1 NUMA node)                                    |
| CPU allocation   | 64 vCPUs (threads)                                                                  |
| Memory           | 256 GB (4 GB/vCPU)                                                                  |
| Storage          | 300 GB direct-attached NVMe SSD                                                     |
| Operating system | Ubuntu 26.04 LTS, Linux kernel `7.0.0-14-generic`                                   |
| Toolchain        | `rustc 1.97.0`, `gcc 15.2.0`, `lance-index` (PR #8540)                              |
| Dataset          | LAION-100M, 100,000,000 vectors                                                     |
| Vector shape     | 768-dimensional FP16                                                                |
| Index            | IVF_PQ, 10,000 centroids, 192 sub-vectors x 8 bits                                  |
| Metric           | Dot product                                                                         |
| Queries          | 1,000 queries with exact top-10 ground truth                                        |
| Query load       | 64 concurrent clients, 84 `(nprobes, refine_factor)` operating points per arm       |
| Configurations   | `exact.amx_on` (AMX-FP16 exact), `approx.avx512` (default HNSW approx), `exact.avx512` (AVX-512 exact) |

### Index Build Time

Build and shuffle stage durations at 10,000 centroids, in seconds:

| Stage            | `exact.amx_on` | `approx.avx512` (Default) | `exact.avx512` | `exact.avx512` vs. `exact.amx_on` |
| ---------------- | -------------: | ------------------------: | -------------: | --------------------------------: |
| Build total time |        1,678 s |           1,641 s (0.98x) |        4,488 s |                      2.67x slower |
| Shuffle stage    |          942 s |             905 s (0.96x) |        3,663 s |                      3.89x slower |

With AMX-FP16 enabled, exact assignment achieves virtually the same end-to-end build time as the default HNSW approximate assignment path (1,678 s vs. 1,641 s). Without AMX, exact assignment on AVX-512 increases shuffle time by 3.89x (3,663 s vs. 942 s) and end-to-end build time by 2.67x (4,488 s vs. 1,678 s). This is why Lance retains approximate assignment on processors without AMX-FP16.

### Search at Equal Recall@10

Best p50 query latency across the 84-point `(nprobes, refine_factor)` grid with 64 concurrent clients:

| Recall@10 target | `exact.amx_on` p50 | `approx.avx512` (Default) p50 | `exact.avx512` p50 | Speedup (`exact.amx_on` vs. Default) |
| ---------------: | -----------------: | ----------------------------: | -----------------: | -----------------------------------: |
|             0.90 |              91 ms |                        146 ms |              96 ms |                                1.60x |
|             0.95 |             168 ms |                        313 ms |             180 ms |                                1.86x |
|             0.97 |             291 ms |                        622 ms |             309 ms |                                2.14x |

Both exact-assignment configurations (`exact.amx_on` and `exact.avx512`) achieve similar p50 search latency (within 5-7%), confirming that the 1.60x-2.14x search latency reduction comes primarily from higher partition quality rather than query-time AMX acceleration.

### Recall@10 at Identical Operating Points

Comparing recall@10 at the same `(nprobes, refine_factor)` settings (no recall threshold applied) shows that `exact.amx_on` consistently returns more true nearest neighbors than the default approximate path across the grid:

| `nprobes` | `exact.amx_on` (`refine=10`) | `approx.avx512` (`refine=10`) | `exact.amx_on` (`refine=50`) | `approx.avx512` (`refine=50`) |
| --------: | ---------------------------: | ----------------------------: | ---------------------------: | ----------------------------: |
|         5 |                       0.8365 |                        0.7857 |                       0.8565 |                        0.8066 |
|         8 |                       0.8776 |                        0.8324 |                       0.8994 |                        0.8556 |
|        12 |                       0.9019 |                        0.8615 |                       0.9242 |                        0.8858 |
|        16 |                       0.9173 |                        0.8805 |                       0.9401 |                        0.9052 |
|        20 |                       0.9263 |                        0.8926 |                       0.9491 |                        0.9176 |
|        25 |                       0.9334 |                        0.9048 |                       0.9562 |                        0.9299 |
|        32 |                       0.9405 |                        0.9152 |                       0.9636 |                        0.9405 |
|        40 |                       0.9456 |                        0.9247 |                       0.9689 |                        0.9503 |
|        50 |                       0.9492 |                        0.9316 |                       0.9729 |                        0.9575 |
|        65 |                       0.9537 |                        0.9373 |                       0.9775 |                        0.9635 |
|        80 |                       0.9557 |                        0.9422 |                       0.9796 |                        0.9685 |
|       100 |                       0.9573 |                        0.9458 |                       0.9814 |                        0.9721 |

Note: k-means initialization in Lance is unseeded, so repeated builds produce independent partition layouts; small recall differences (under ~0.003) fall within build-to-build variance.

## Verification and Reproduction

### Check Processor Support

AMX-FP16 is indicated by CPUID leaf 7, sub-leaf 1, EAX bit 21. Older Linux kernels, including some 5.15 builds, may not display `amx_fp16` in `lscpu` or `/proc/cpuinfo` even when the processor supports it. Lance checks CPUID directly.

### Check Whether the Kernel Is Present

```bash
llvm-objdump -d lance.abi3.so | grep -c tdpfp16ps
```

A non-zero result indicates that the AMX-FP16 kernel is present. GNU `objdump` 2.38 does not decode `TDPFP16PS`; with that version, count `ldtilecfg` instructions instead.

### Confirm Which Route Was Used

Enable debug logging during index construction:

```bash
RUST_LOG=lance_index=debug <your-index-build-command> 2>&1 | grep num_centroids
```

Expected routes:

```text
AMX path:     route=flat+amx
Default path: route=hnsw
```

### Run a Controlled A/B Test

1. Use the same binary, dataset, index parameters, and CPU allocation.
2. Build the optimized index with the default environment.
3. Build the baseline index with `LANCE_DISABLE_AMX=1`.
4. Run the same `nprobes x refine_factor` grid against both indexes.
5. Compare p50 latency at equal recall, and compare recall@10 at identical `(nprobes, refine_factor)` settings.

Do not use `LANCE_USE_HNSW_SPEEDUP_INDEXING=enabled` to emulate the default path.

## FAQ

### Do I need to change application code?

No. Lance selects the AMX path automatically when all runtime and workload requirements are satisfied.

### Does this optimization accelerate every Lance vector index?

No. It applies to IVF training and assignment for FP16 vectors using dot-product distance, with dimensions and centroid counts of at least 32, on supported Linux x86_64 systems.

### Why can exact assignment improve query performance?

A vector stored in its true nearest partition is more likely to be found with fewer partition probes. This reduces data scanning and lowers query latency at the same recall.

### Why not use exact assignment on AVX-512 processors?

In the measured 10,000-centroid test, exact assignment on AVX-512 increased shuffle time by 3.89x (3,663 s vs. 942 s) and end-to-end build time by 2.67x (4,488 s vs. 1,678 s) relative to AMX-FP16.

### Does the AMX query kernel explain the search speedup?

Only to a limited extent. A single query does not fully utilize an AMX tile. The primary benefit comes from the higher-quality index created by exact partition assignment.

### How can I disable the optimization?

Set `LANCE_DISABLE_AMX=1` before starting the process and building the index.

## References

- [Lance AMX acceleration documentation](https://github.com/lance-format/lance/blob/main/docs/src/guide/performance.md#amx-acceleration)
- [Rendered Lance performance guide](https://lance.org/guide/performance/#amx-acceleration)
- [PR #8540: Route FP16 IVF partition assignment through an AMX-FP16 GEMM](https://github.com/lance-format/lance/pull/8540)
- [Lance repository](https://github.com/lance-format/lance)
- [LanceDB repository](https://github.com/lancedb/lancedb)
