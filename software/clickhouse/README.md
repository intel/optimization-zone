# ClickHouse DEFLATE_QPL with Intel® In-Memory Analytics Accelerator (Intel® IAA)

## Contents

- [Overview](#overview)
- [Files](#files)
- [Environment](#environment)
- [Dependencies and IAA checks](#dependencies-and-iaa-checks)
- [Build and patch](#build-and-patch)
- [Generate the SSB data](#generate-the-ssb-data)
- [Create and load the tables](#create-and-load-the-tables)
- [GNR benchmark configuration](#gnr-benchmark-configuration)
- [Run the software baseline](#run-the-software-baseline)
- [Run with IAA](#run-with-iaa)
- [Results](#results)
- [Validation and cleanup](#validation-and-cleanup)

## Overview

This guide describes a six-instance Star Schema Benchmark (SSB) comparison of ClickHouse `DEFLATE_QPL` on an Intel Xeon 6980P (GNR) system. It records software-only and IAA-enabled results using the same patched binary, dataset, query set, and runtime settings.

The software-only run hides devices for the Intel® Data Streaming Accelerator (Intel(R) DSA) only in a private mount namespace. The IAA run uses enabled IAA user work queues. Results are from one run per mode and are a reproducibility reference, not a production guarantee.

- `[CLICKHOUSE_EXE]` is the full path to the QPL-enabled ClickHouse executable.
- `$BENCH_DIR` is the benchmark directory. In the measured GNR environment it was `/mnt/nvme2/clickhouse_ssb`.
- The codec used for both runs in this document is `DEFLATE_QPL`.
- **Software baseline** means the same patched binary and codec, with DSA devices hidden from the benchmark's private mount namespace. No IAA work is submitted in this baseline.
- **GNR IAA** means that same binary and codec, with the IAA devices and user work queues visible and enabled.

## Files

The benchmark harness and generated data are prepared separately on the target machine; they are not included in this guide directory. The measurements used these harness files:

- `client_scripts/queries_ssb.sql`: SSB query workload used by the benchmark.
- `client_scripts/client_stressing_multi.py`: multi-instance stress client.
- `benchmark_sample_upstream/database_dir/deflate/config_deflate.xml`: server config with the `deflate_qpl` compression method.
- `host_gnrap_6inst.env`: six-instance CPU and NUMA binding profile.
- `source_build/clickhouse/build_recipe.md`: source build instructions.
- `12_run_multi.sh`: benchmark runner used for the six-instance measurements.

Keep the raw result logs and metadata beside the benchmark run. Do not rely on the runner's filename label for JIT state; verify `compile_expressions` from every server's runtime settings.

## Environment

The recorded test environment was:

- **Platform**: GNR AP, Intel Xeon 6980P, SNC3, one socket online.
- **Operating system**: Ubuntu 24.04.3 LTS.
- **Kernel**: `6.8.0-71-generic`.
- **CPU topology**: 128 cores per socket, two hardware threads per core, six NUMA nodes visible to Linux.
- **ClickHouse source**: `v25.8.33.6-lts`, commit `65eaf18b4a939f3e02aad50b7fbb2711b09495a0`.
- **Runtime version string**: `25.8.33.1`. The source tag is `25.8.33.6-lts`; the binary's runtime string comes from the tag's version metadata.
- **QPL**: Intel® Query Processing Library (Intel® QPL) 1.6.0.
- **Benchmark topology**: six server instances, `max_threads=40` each; all instances used `compile_expressions=true`.
- **Dataset per instance**: 119,994,608 rows in `lineorder_flat`, seven active parts at measurement time.

The machine was set to the `performance` CPU frequency governor. C6 and C6P idle states were disabled for these runs. Use settings appropriate for the target system when reproducing outside this benchmark environment.

## Dependencies and IAA checks

Install and configure the Intel IDXD/IAA driver and `accel-config` using the instructions for the target distribution and platform. BIOS and kernel requirements vary; verify them against the platform and QPL documentation instead of copying settings from another generation.

Check that IAA devices and user work queues are enabled:

```bash
accel-config list
```

Confirm that the executable registers the expected codec:

```bash
[CLICKHOUSE_EXE] local --query \
    "SELECT name FROM system.codecs WHERE name = 'DEFLATE_QPL'"
```

For the IAA run, verify the `iax` devices and shared user work queues are enabled before starting ClickHouse. For the software baseline, hide DSA devices only inside a private mount namespace; do not change the host's IAA configuration.

## Build and patch

Build ClickHouse from the source tag and commit listed above with QPL enabled. From the ClickHouse source root, apply the patch included beside this README:

```bash
git apply /path/to/optimization-zone/software/clickhouse/clickhouse-25.8.33.6-qpl-async-decompress-fix.patch
```

The measured binary contained a local asynchronous-decompression fix in these files:

- `src/Compression/CompressedReadBufferFromFile.cpp`: use the asynchronous block reader so blocks spanning input buffers are not submitted with reusable input memory.
- `src/Compression/CompressionCodecDeflateQpl.h`: retain the QPL job and the original source/destination ranges for each asynchronous request.
- `src/Compression/CompressionCodecDeflateQpl.cpp`: after a failed asynchronous job, release it and run software fallback against the original complete input range.

These are local changes used for this GNR comparison and are not present in the unmodified official binary. The patch is a proposed fix for the asynchronous IAA failure reported in [ClickHouse issue #144737](https://github.com/ClickHouse/ClickHouse/issues/144737); it is not an upstream release. Record the source revision and patch when rebuilding.

## Generate the SSB data

Generate the raw SSB tables using `ssb-dbgen` with scale factor 20:

```bash
git clone https://github.com/vadimtk/ssb-dbgen.git
cd ssb-dbgen
make
./dbgen -s 20 -T c
./dbgen -s 20 -T p
./dbgen -s 20 -T s
./dbgen -s 20 -T d
./dbgen -s 20 -T l
```

The generated input files include `customer.tbl`, `part.tbl`, `supplier.tbl`, and `lineorder.tbl`.

## Create and load the tables

Start one server using the DEFLATE_QPL configuration:

```bash
cd "$BENCH_DIR/database_dir/deflate"
[CLICKHOUSE_EXE] server -C config_deflate.xml
```

In a second terminal, create the standard SSB tables (`customer`, `part`, `supplier`, and `lineorder`) using the schema from the [ClickHouse SSB example](https://clickhouse.com/docs/getting-started/example-datasets/star-schema/). Create `lineorder_flat` with the joins described in that example. The server config selects QPL DEFLATE:

```xml
<compression>
        <case>
                <method>deflate_qpl</method>
        </case>
</compression>
```

Load the raw tables:

```bash
[CLICKHOUSE_EXE] client --query "INSERT INTO customer FORMAT CSV" < "$BENCH_DIR/ssb-dbgen/customer.tbl"
[CLICKHOUSE_EXE] client --query "INSERT INTO part FORMAT CSV" < "$BENCH_DIR/ssb-dbgen/part.tbl"
[CLICKHOUSE_EXE] client --query "INSERT INTO supplier FORMAT CSV" < "$BENCH_DIR/ssb-dbgen/supplier.tbl"
[CLICKHOUSE_EXE] client --query "INSERT INTO lineorder FORMAT CSV" < "$BENCH_DIR/ssb-dbgen/lineorder.tbl"
```

Create `lineorder_flat` using the SSB example query. Check the dataset before benchmarking:

```sql
SELECT count() FROM lineorder_flat;
```

Expected row count: `119994608`.

For six instances, prepare one isolated database directory per instance with the same data and schema. Confirm all six instances report the same row count and active-part count before starting the client.

## GNR benchmark configuration

Each instance was pinned using this CPU and memory placement:

| Instance | CPU list | Memory node |
|---|---|---:|
| 1 | `0-19,256-275` | 0 |
| 2 | `20-39,276-295` | 0 |
| 3 | `43-62,299-318` | 1 |
| 4 | `63-82,319-338` | 1 |
| 5 | `86-105,342-361` | 2 |
| 6 | `106-125,362-381` | 2 |

The client used the remaining assigned CPUs: `40-42,83-85,126-127,296-298,339-341,382-383`.

Use the port-adjusted configuration for each instance. The measured server settings were:

```xml
<default>
        <max_threads>40</max_threads>
</default>
```

Verify `compile_expressions=true` on every server with `getSetting('compile_expressions')` before measuring. The runner used six instances and `queries_ssb.sql`; it reported QPS per query after warmup.

## Run the software baseline

Use the same QPL-enabled binary and table data as the IAA run. Run the full benchmark, including its server processes, inside a private mount namespace where DSA devices are hidden. This disables hardware access for this test process without changing host IAA state.

The measured software run used the `host_gnrap_6inst.env` profile with `JIT_OFF` overridden to an empty value, so JIT remained enabled. Confirm the runtime setting on all six instances rather than trusting the runner's static filename label.

Example invocation for the benchmark harness:

```bash
unshare --mount --propagation private bash
mount -t tmpfs tmpfs /sys/bus/dsa/devices
accel-config list
HOST_ENV=/path/to/gnr_6inst_jiton.env \
    bash "$BENCH_DIR/12_run_multi.sh" deflate gnr_baseline
```

Inside the namespace, `accel-config list` should show no DSA devices. The benchmark profile must point `CH` to `[CLICKHOUSE_EXE]`, preserve the CPU bindings above, and leave the JIT override empty.

## Run with IAA

Run the same benchmark profile and executable on the host, without hiding DSA devices:

```bash
HOST_ENV=/path/to/gnr_6inst_jiton.env \
    bash "$BENCH_DIR/12_run_multi.sh" deflate gnr_iaa
```

Before starting, confirm IAA devices and user work queues are enabled. Keep the table, query list, CPU bindings, JIT setting, instance count, and thread count identical to the software baseline.

## Results

Both runs used the GNR setup and DEFLATE_QPL codec described above. QPS is shown per query. The change column is `(IAA QPS / software QPS - 1) × 100%`.

| Query | GNR software baseline QPS | GNR IAA QPS | IAA QPS change | Baseline avg latency (ms) | IAA avg latency (ms) | Baseline P95 (ms) | IAA P95 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1.1 | 265.20 | 292.96 | +10.5% | 3.77 | 3.41 | 25.94 | 22.07 |
| Q2.1 | 42.85 | 48.41 | +13.0% | 23.34 | 20.66 | 144.62 | 124.77 |
| Q2.2 | 49.06 | 53.50 | +9.1% | 20.38 | 18.69 | 126.76 | 113.27 |
| Q2.3 | 50.85 | 55.08 | +8.3% | 19.66 | 18.16 | 121.94 | 110.94 |
| Q3.1 | 45.38 | 60.20 | +32.7% | 22.03 | 16.61 | 137.54 | 103.11 |
| Q3.2 | 43.81 | 53.42 | +21.9% | 22.83 | 18.72 | 142.52 | 113.71 |
| Q3.3 | 63.61 | 81.50 | +28.1% | 15.72 | 12.27 | 97.18 | 76.25 |
| Q4.1 | 30.25 | 38.57 | +27.5% | 33.06 | 25.93 | 204.02 | 156.31 |
| Q4.2 | 83.96 | 112.80 | +34.3% | 11.91 | 8.87 | 76.21 | 54.54 |
| Q4.3 | 84.31 | 106.53 | +26.4% | 11.86 | 9.39 | 76.25 | 57.70 |
| **Arithmetic mean of per-query QPS** | **75.93** | **90.30** | **+18.9%** | **18.46** | **15.27** | — | — |

The arithmetic mean of per-query QPS is descriptive; it is not aggregate cluster throughput. Across this single run, IAA QPS was higher for all ten queries. Average query latency across the ten per-query measurements was 18.46 ms for the software baseline and 15.27 ms for IAA. Repeat both runs in alternating order before using the difference for capacity planning.

Run metadata recorded server CPU at 72.4% for the software baseline and 79.1% for IAA. Peak RSS across the six servers was 7.8 GiB and 7.5 GiB respectively; the metadata rounds per-instance RSS to 0.1 GiB. Other/client CPU was about 0.1 logical CPU in both runs. These are single-run measurements, not statistically significant resource deltas.

## Validation and cleanup

For each run:

1. Confirm all six instances return `119994608` rows and seven active parts before the test.
2. Verify JIT and `max_threads` on every server.
3. Check that all ten query records have `###Completed!` and that the client log contains no exceptions.
4. For the baseline, verify DSA is hidden only inside the private namespace. For IAA, verify the host work queues are enabled.
5. Stop all benchmark servers and confirm the client, server processes, and benchmark ports have been released.
6. Preserve the raw `.log` and `.meta` files with the run label and source/build information.

The reported query success verifies that this workload completed. It is not a byte-for-byte checksum comparison of each decompressed block. For changes to compression or asynchronous decompression, add focused block-level differential tests covering asynchronous input boundaries and software fallback.

## References

- [ClickHouse SSB example dataset](https://clickhouse.com/docs/getting-started/example-datasets/star-schema/)
- [Intel® Query Processing Library (Intel® QPL) v1.6.0](https://github.com/intel/qpl/releases#release-v1.6.0)
- [Intel IDXD configuration tools](https://github.com/intel/idxd-config)
- [SSB data generator](https://github.com/vadimtk/ssb-dbgen)
