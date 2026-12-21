# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: MIT

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_guide_index import INDEX_URL, check_repository


class GuideIndexTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.write("README.md", '## Table of Contents\n\n- [Guide](software/app/ "Guide")\n')
        self.write("software/app/README.md", "# Guide\n")

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def test_readme_only_checkout(self):
        self.assertEqual(check_repository(self.root), [])
        (self.root / "software/app/README.md").unlink()
        self.assertIn("README.md: missing guide target: software/app/README.md", check_repository(self.root))

    def test_index_with_relative_related_paths_and_shorthand(self):
        self.write("hardware/NUMA/README.md", "# NUMA\n")
        self.write("software/app/settings.md", "# Settings\n")
        self.write(
            "llms.txt",
            f"- [Guide]({INDEX_URL}software/app/README.md): Summary"
            " · See also: hardware/NUMA, software/app/settings, software/app/settings.md\n",
        )
        self.assertEqual(check_repository(self.root), [])

    def test_stale_reference_and_missing_entry(self):
        self.write("software/new/README.md", "# New guide\n")
        with (self.root / "README.md").open("a", encoding="utf-8") as readme:
            readme.write("- [New guide](software/new/README.md#overview)\n")
        self.write(
            "llms.txt",
            f"- [Guide]({INDEX_URL}software/app/README.md): Summary · See also: software/old/SKILL.md\n",
        )
        diagnostics = check_repository(self.root)
        self.assertIn("llms.txt:1: invalid or missing See also target: 'software/old/SKILL.md'", diagnostics)
        self.assertIn("README.md: guide missing from llms.txt: software/new/README.md", diagnostics)

    def test_duplicate_and_deleted_primary_paths(self):
        entry = f"- [Guide]({INDEX_URL}software/app/README.md): Summary\n"
        removed = f"- [Deleted]({INDEX_URL}software/removed/README.md): Summary\n"
        self.write("llms.txt", entry + entry + removed)
        diagnostics = check_repository(self.root)
        self.assertIn("llms.txt:2: duplicate guide entry: software/app/README.md", diagnostics)
        self.assertIn(f"llms.txt:3: invalid or missing guide target: {INDEX_URL}software/removed/README.md", diagnostics)

    def test_missing_index_linked_by_readme(self):
        with (self.root / "README.md").open("a", encoding="utf-8") as readme:
            readme.write("\n## Agents\n\nSee [the index](llms.txt).\n")
        self.assertIn("README.md: links to missing llms.txt", check_repository(self.root))
