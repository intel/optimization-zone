# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: MIT

"""Check the README guide table of contents and the agent guide index."""

from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import unquote

GUIDE_ROOTS = {"software", "workloads", "tools", "hardware"}
INDEX_URL = "https://github.com/intel/optimization-zone/blob/main/"
INDEX_ENTRY = re.compile(r"^- \[[^\]]+\]\(([^)]+)\):")
MARKDOWN_LINK = re.compile(r"\]\((?:<([^>\n]+)>|([^\s)]+))(?:[ \t]+[^)\n]+)?\)")
TOC = re.compile(r"^## Table of Contents[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)


def markdown_targets(text: str) -> list[str]:
    return [unquote((match[1] or match[2]).partition("#")[0]) for match in MARKDOWN_LINK.finditer(text)]


def guide_path(target: str) -> PurePosixPath | None:
    path = PurePosixPath(target)
    if path.parts and path.parts[0] in GUIDE_ROOTS and ".." not in path.parts:
        return path
    return None


def check_readme(root: Path, readme: str, errors: list[str]) -> set[PurePosixPath]:
    toc = TOC.search(readme)
    if toc is None:
        errors.append("README.md: missing Table of Contents")
        return set()

    guides = set()
    for target in markdown_targets(toc[1]):
        path = guide_path(target)
        if path is None:
            continue
        if not path.suffix or target.endswith("/") or (root / path).is_dir():
            path /= "README.md"
        if path.suffix == ".md":
            guides.add(path)
            if not (root / path).is_file():
                errors.append(f"README.md: missing guide target: {path}")
    if not guides:
        errors.append("README.md: no guide links in the Table of Contents")
    return guides


def related_guide_exists(root: Path, reference: str) -> bool:
    path = guide_path(unquote(reference))
    if path is None:
        return False
    if path.suffix == ".md":
        return (root / path).is_file()
    return (root / path / "README.md").is_file() or (root / f"{path}.md").is_file()


def check_index(root: Path, index: Path, errors: list[str]) -> set[PurePosixPath]:
    indexed = set()
    for number, line in enumerate(index.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("- ["):
            continue
        entry = INDEX_ENTRY.match(line)
        url = entry[1] if entry else ""
        path = guide_path(unquote(url[len(INDEX_URL):])) if url.startswith(INDEX_URL) else None
        if path is None or path.suffix != ".md" or not (root / path).is_file():
            errors.append(f"llms.txt:{number}: invalid or missing guide target: {url or line}")
        elif path in indexed:
            errors.append(f"llms.txt:{number}: duplicate guide entry: {path}")
        else:
            indexed.add(path)

        _, marker, related = line.partition(" · See also:")
        if marker:
            for value in related.split(","):
                reference = value.strip()
                if not related_guide_exists(root, reference):
                    errors.append(f"llms.txt:{number}: invalid or missing See also target: {reference!r}")
    return indexed


def check_repository(root: Path) -> list[str]:
    errors: list[str] = []
    readme = (root / "README.md").read_text(encoding="utf-8")
    guides = check_readme(root, readme, errors)
    index = root / "llms.txt"
    if index.is_file():
        indexed = check_index(root, index, errors)
        for path in sorted(guides - indexed):
            errors.append(f"README.md: guide missing from llms.txt: {path}")
    elif {"llms.txt", "./llms.txt"}.intersection(markdown_targets(readme)):
        errors.append("README.md: links to missing llms.txt")
    return errors


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[1]
    diagnostics = check_repository(repo)
    if diagnostics:
        print("\n".join(diagnostics), file=sys.stderr)
        sys.exit(1)
    print("Guide index checks passed." if (repo / "llms.txt").is_file() else "README guide links passed.")
