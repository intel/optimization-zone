# GNR (D-series v7) on Azure

Notes on Azure Dsv7 virtual machines, powered by Intel Xeon 6 (Granite Rapids) — focused on
NUMA/SNC3 topology, plus key features, and specifications versus prior generations.

See also: [GNR (8i) on AWS](aws_gnr.md), [GNR (C4) on GCP](gcp_gnr.md), and
[Cross-Cloud Comparison](cross_cloud.md).

> **Note** — this document refers to Azure D-series VM instances by using Dsv7 as the primary example; the guidance may extend to other VM instance types. Refer to the [Azure VM Instance Name Decoder](#azure-vm-instance-name-decoder) section for more details on instance differences.

---

## Contents

- [NUMA Topology](#numa-topology)
- [Azure VM Family Overview](#azure-vm-family-overview)
- [Azure Dsv7 Instances and Key Features](#azure-dsv7-instances-and-key-features)
- [Dsv7 Sizes](#dsv7-sizes)
- [Azure VM Instance Name Decoder](#azure-vm-instance-name-decoder)
- [Dsv5 and Dsv6 Comparison](#dsv5-and-dsv6-comparison)

---

## NUMA Topology

Dsv7 instances expose the Intel Xeon 6 SNC3 feature for best performance. Each socket is presented
to the OS as **3 NUMA nodes**, each with 32 cores and memory closer to those cores, giving the best
memory latencies for NUMA-aware applications.

> **Note** — the tables in this section use generation-neutral size names (for example,
> `Standard_D2s`) so the Dsv5, Dsv6, and Dsv7 columns can be compared side by side. The actual SKU
> name adds the generation suffix, for example `Standard_D2s_v7`.

### SNC3 architecture

Each GNR socket contains **3 compute dies** and **12 memory channels**. With **SNC3** enabled,
each compute die is presented as its own NUMA node:

![Dsv7 socket: 3 compute dies, each 32 cores / 64 threads, each its own NUMA node](images/azure-dsv7-snc3-topology.png)

- 32 cores / 64 threads per NUMA node
- Memory from 4 channels attached to each node
- Memory in the other clusters of the same socket is remote-cluster memory

### Per-socket comparison

| | Cores/socket | vCPUs/socket | NUMA nodes/socket |
| --- | --- | --- | --- |
| Dsv5 | 32* | 64* | 1 |
| Dsv6 | 52 | 104 | 1 |
| Dsv7 | 96 | 192 | **3** |

> *Dsv5 series VM instances may land on different generation of Intel platforms. Refer to the section [Dsv5 and Dsv6 Comparison](#dsv5-and-dsv6-comparison)

### Sockets by VM size

| VM size | Dsv5 sockets | Dsv6 sockets | Dsv7 sockets |
| --- | --- | --- | --- |
| `Standard_D2s` | 1 | 1 | 1 |
| `Standard_D4s` | 1 | 1 | 1 |
| `Standard_D8s` | 1 | 1 | 1 |
| `Standard_D16s` | 1 | 1 | 1 |
| `Standard_D32s` | 1 | 1 | 1 |
| `Standard_D48s` | 1 | 1 | 1 |
| `Standard_D64s` | 2 | 1 | 1 |
| `Standard_D96s` | 2 | 1 | 1 |
| `Standard_D128s` | NA | 2 | 1 |
| `Standard_D192s` | NA | 2 | 2 |
| `Standard_D248s` | NA | NA | 2 |
| `Standard_D372s` | NA | NA | 2 |

### NUMA nodes by VM size

| VM size | Dsv5 NUMA | Dsv6 NUMA | Dsv7 NUMA |
| --- | --- | --- | --- |
| `Standard_D2s` | 1 | 1 | 1 |
| `Standard_D4s` | 1 | 1 | 1 |
| `Standard_D8s` | 1 | 1 | 1 |
| `Standard_D16s` | 1 | 1 | 1 |
| `Standard_D32s` | 1 | 1 | 1 |
| `Standard_D48s` | 1 | 1 | 1 |
| `Standard_D64s` | 2 | 1 | 2 |
| `Standard_D96s` | 2 | 2 | 2 |
| `Standard_D128s` | NA | 2 | 3 |
| `Standard_D192s` | NA | 2 | 4 |
| `Standard_D248s` | NA | NA | 4 |
| `Standard_D372s` | NA | NA | 6 |

> The guest NUMA nodes on the Azure instances may span different sockets. It is highly recommended to run a NUMA latency test or any NUMA distance decode tool before deciding application design.

### Dsv7 NUMA node and compute die layout by VM size

| VM size | vCPUs | Sockets | NUMA nodes | vCPUs/node | Cores/node |
| --- | --- | --- | --- | --- | --- |
| `Standard_D2s` | 2 | 1 | 1 | 2 | 1 |
| `Standard_D4s` | 4 | 1 | 1 | 4 | 2 |
| `Standard_D8s` | 8 | 1 | 1 | 8 | 4 |
| `Standard_D16s` | 16 | 1 | 1 | 16 | 8 |
| `Standard_D32s` | 32 | 1 | 1 | 32 | 16 |
| `Standard_D48s` | 48 | 1 | 1 | 48 | 24 |
| `Standard_D64s` | 64 | *1 | 2 | 32 | 16 |
| `Standard_D96s` | 96 | *1 | 2 | 48 | 24 |
| `Standard_D128s` | 128 | *1 | 3 | 42 | 21 |
| `Standard_D192s` | 192 | 2 | 4 | 48 | 24 |
| `Standard_D248s` | 248 | 2 | 4 | 62 | 31 |
| `Standard_D372s` | 372 | 2 | 6 | 62 | 31 |

> **Note** — even though the guest perceived socket count is 1, the VM's perceived NUMA nodes may be mapped to different sockets on the host.
> **Note** — the vCPUs/node and Cores/node columns are derived (vCPUs ÷ NUMA nodes, halved for
> Hyper-Threading).

---

## Azure VM Family Overview

Azure's VM families trade off CPU and memory resources for different workload profiles. Dsv7 is a
general-purpose choice; the other families below are alternatives when a workload has a more
specific resource constraint.

| Family | Positioning | Typical fit |
| --- | --- | --- |
| **D** | Balanced general purpose; Dsv7 provides 4 GiB per vCPU | Web and application servers, enterprise workloads, and general-purpose databases |
| **E** | Memory optimized, with more memory per vCPU than D | Memory-intensive databases, analytics, and in-memory workloads |
| **M** | Very large memory and high vCPU capacities | Very large in-memory databases, SAP HANA, and database consolidation |
| **F (Fx)** | Compute optimized, with more CPU relative to memory | CPU-bound batch processing, analytics, and compute-heavy application servers |

The suffixes and capabilities vary by series and generation; compare the exact SKU specifications
before selecting a VM. Azure documents these as the [D family](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/d-family),
[E family](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/memory-optimized/e-family),
[M family](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/memory-optimized/m-family),
and [F family](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/compute-optimized/f-family).

---

## Azure Dsv7 Instances and Key Features

Dsv7 is a general-purpose Azure VM series powered by the Intel Xeon 6 6973PC (Granite Rapids).
Microsoft lists a 3.6 GHz all-core turbo frequency and a maximum turbo frequency of 4.2 GHz. The
processor supports Intel AVX-512 and Intel AMX. Dsv7 provides 4 GiB of memory per vCPU and sizes up
to 372 vCPUs.

- No temporary local storage; managed disks are attached separately (use the Ddsv7 series for temporary local storage disks).
- Supports Standard SSD, Standard HDD, Premium SSD, and Premium SSD v2 disks; Ultra Disk support
  depends on regional availability.
- Supports up to 200 Gbps network bandwidth, depending on VM size.
- Supports the MANA network interface.
- Dsv7 has higher networking and remote-storage limits than prior D-series generations; consult
  the size-specific tables for the selected SKU.

## Dsv7 Sizes

| VM size | vCPUs | Memory (GiB) |
| --- | ---: | ---: |
| `Standard_D2s_v7` | 2 | 8 |
| `Standard_D4s_v7` | 4 | 16 |
| `Standard_D8s_v7` | 8 | 32 |
| `Standard_D16s_v7` | 16 | 64 |
| `Standard_D32s_v7` | 32 | 128 |
| `Standard_D48s_v7` | 48 | 192 |
| `Standard_D64s_v7` | 64 | 256 |
| `Standard_D96s_v7` | 96 | 384 |
| `Standard_D128s_v7` | 128 | 512 |
| `Standard_D192s_v7` | 192 | 768 |
| `Standard_D248s_v7` | 248 | 992 |
| `Standard_D372s_v7` | 372 | 1,488 |

See Microsoft's [Dsv7 size-series documentation](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv7-series)
for the per-size storage and networking limits, feature support, and current availability.

---

## Azure VM Instance Name Decoder

Azure VM size names identify the family, vCPU count, selected features, and family version. For
example, `Standard_D16s_v7` breaks down as:

| Name part | Meaning |
| --- | --- |
| `Standard_` | Azure VM size SKU prefix |
| `D` | D family: general-purpose |
| `16` | 16 vCPUs |
| `s` | Premium Storage capable; it does not indicate local temporary storage |
| `v7` | D family version 7; the Dsv7 series documentation identifies Granite Rapids |

For the local-disk variant, `Standard_D16ds_v7`, the additional `d` means the size includes local
temporary storage. The `s` still means Premium Storage capable. Check the exact size-series
documentation for hardware and feature details; the version number alone does not identify the
processor model.

See Microsoft's [Azure VM naming conventions](https://learn.microsoft.com/en-us/azure/virtual-machines/vm-naming-conventions)
for the complete naming scheme.

---

## Dsv5 and Dsv6 Comparison

The table below gives a high-level comparison with the preceding D-series generations. Processor
availability can vary by Dsv5 size and region; check the exact SKU before drawing a generation-level
conclusion.

| | Dsv5 | Dsv6 | Dsv7 |
| --- | --- | --- | --- |
| Processor | Ice Lake, Sapphire Rapids, or Emerald Rapids, depending on SKU | Emerald Rapids | Granite Rapids |
| Max vCPUs | 96 | 192 | 372 |
| Max memory | 384 GiB | 768 GiB | 1,488 GiB |
| Memory per vCPU | 4 GiB | 4 GiB | 4 GiB |

Sources: [Dsv5 sizes](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv5-series),
[Dsv6 sizes](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv6-series),
and [Dsv7 sizes](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv7-series).
