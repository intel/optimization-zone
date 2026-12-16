---
applyTo: "software/**,workloads/**,tools/**,hardware/**"
---

# Reviewing changes to guides

AI agents find guides through `llms.txt` and the router skill in `skills/xeon-tuning/SKILL.md`, not by crawling the repo. Each guide's own Markdown stays as it is. When a pull request adds, moves, renames or deletes a guide (`*.md` under `software/`, `workloads/`, `tools/` or `hardware/`), check the wiring below. If something is missing, leave a review comment with the exact line or change to add.

## Check `llms.txt`
- **New guide:** it has a line in the section matching its top-level folder (Software, Workloads, Tools or Hardware), in this format:
  `- [Title](https://github.com/intel/optimization-zone/blob/main/<path>): what it covers. CPU: … · Workload: … · Keywords: … · See also: …`
- **Moved, renamed or deleted guide:** its `llms.txt` link points to the new path, or the line is removed.
- **CPU:** only what the guide itself states (e.g. `Xeon 6 (GNR 6980P)`), or `not stated`. Flag CPUs, versions or gains that the guide doesn't state.
- **Keywords:** include the product name, common abbreviations, key settings or flags, and any cloud instance families the guide covers.
- **See also:** if the guide links to or depends on a guide in another section (e.g. `hardware/NUMA`), list it.
- **Scope change:** if an edit changes which CPUs, platforms or products an existing guide covers, its `llms.txt` line should change to match.

## Check the README table of contents
New, moved or renamed guides appear in the table of contents in `README.md`.

## Check the router skill trigger
If the guide covers a product, platform or area that isn't named in the `description` of `skills/xeon-tuning/SKILL.md`, suggest adding it there. The description decides whether agents use the skill at all. It must stay under 1,536 characters, with the most important terms first.

## Don't flag
- Edits inside an existing guide that don't change its scope.
- Missing front matter. Guides don't need any.
