# AGENTS.md

This repo is Intel Optimization Zone: Markdown tuning guides for Intel Xeon. There is no code to build or test.

## Finding guidance
- **`llms.txt` is the index.** It has one line per guide, listing the stated CPUs, the workload, keywords and **See also** (related guides in other sections). Search it for the task (e.g. `grep -i kafka llms.txt`) rather than reading it all, then open only the matching guide.
- The sections are the repo's top-level folders:
  - `software/`: per-application guides
  - `workloads/`: benchmarks such as TPC-H, TPC-DS, cassandra-stress and HPC
  - `tools/`: performance analysis and monitoring
  - `hardware/`: NUMA/SNC, PMU availability on cloud, Priority Core Turbo, E-core prefetch, scaling
- Open a See also guide only when the task needs it. Many software guides already include their own NUMA advice.

## Applying a guide
1. Check the guide's stated CPU or platform against the target (`lscpu`, `numactl -H`).
2. Change one setting per run, and measure before and after.
3. Get explicit consent before any BIOS, MSR, CLOS/SST, kernel-boot or sysctl change.
4. Cite the guide path. Don't invent gains or risks the guide doesn't state.

## Editing this repo
- When you add, move or rename a guide, update its line in `llms.txt` and the README table of contents. If the guide covers a product or area that `skills/xeon-tuning/SKILL.md` doesn't name in its `description`, add it there too. See "Adding or changing a guide" in CONTRIBUTING.md.
- The router skill is `skills/xeon-tuning/SKILL.md`, and the plugin config is in `.claude-plugin/`.
- Commits need a DCO sign-off (`git commit -s`). See CONTRIBUTING.md.
