#!/usr/bin/env python3
"""
Automated CI workflow and SCP:SL reference consistency tests.

Run:
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
RELEASE_WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"
SL_ACTION = ROOT / ".github" / "actions" / "sl-references" / "action.yml"
SL_DLLS = ROOT / ".github" / "actions" / "sl-references" / "dlls.txt"
CSPROJ = ROOT / "MER" / "MER.csproj"


def read_dll_list() -> list[str]:
    lines = SL_DLLS.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]


def read_csproj_references() -> set[str]:
    root = ET.parse(CSPROJ).getroot()
    return {
        elem.attrib["Include"]
        for elem in root.findall(".//Reference")
        if elem.attrib.get("Include") and not elem.attrib["Include"].startswith("$(Pkg")
    }


class TestSlReferencesConsistency(unittest.TestCase):
    """Ensures .github/actions/sl-references stays aligned with MER.csproj."""

    def test_every_csproj_reference_is_in_dlls_txt(self) -> None:
        csproj_refs = read_csproj_references()
        dlls = set(read_dll_list())
        missing = sorted(csproj_refs - dlls)
        self.assertEqual(
            missing,
            [],
            f"MER.csproj references missing from .github/actions/sl-references/dlls.txt: {missing}",
        )

    def test_dlls_txt_has_no_duplicates(self) -> None:
        counts = Counter(read_dll_list())
        duplicates = sorted(dll for dll, count in counts.items() if count > 1)
        self.assertEqual(duplicates, [], f"Duplicate entries in dlls.txt: {duplicates}")

    def test_dlls_txt_ends_with_newline(self) -> None:
        raw = SL_DLLS.read_text(encoding="utf-8")
        self.assertTrue(raw.endswith("\n"), "dlls.txt should end with a trailing newline")

    def test_action_logs_available_dlls_when_missing(self) -> None:
        action = SL_ACTION.read_text(encoding="utf-8")
        self.assertRegex(
            action,
            r'if\s+\[\s+-d\s+"\$MANAGED"\s+\];\s+then',
            "action.yml should check that $MANAGED exists before listing it",
        )
        self.assertRegex(
            action,
            r'\bls\b.*"\$MANAGED"',
            "action.yml should list available DLLs in $MANAGED when expected DLLs are missing",
        )


class TestWorkflowBranchDefaults(unittest.TestCase):
    """Keeps CI/Release branch defaults consistent with a single source of truth."""

    def test_ci_workflow_defaults_sl_branch_to_public_beta(self) -> None:
        ci = CI_WORKFLOW.read_text(encoding="utf-8")
        match = re.search(r"SL_BRANCH:\s*\$\{\{\s*inputs\.sl_branch\s*\|\|\s*vars\.SL_BRANCH\s*\|\|\s*'([^']+)'", ci)
        self.assertIsNotNone(match, "Could not find SL_BRANCH fallback in ci.yml")
        self.assertEqual(
            match.group(1),
            "public-beta",
            "ci.yml should default SL_BRANCH to 'public-beta'",
        )
        self.assertIn(
            "#   3. public-beta",
            ci,
            "ci.yml fallback comment should match the 'public-beta' default",
        )

    def test_release_workflow_delegates_sl_branch_default_to_ci(self) -> None:
        release = RELEASE_WORKFLOW.read_text(encoding="utf-8")
        self.assertNotRegex(
            release,
            r"sl_branch:\s*\$\{\{\s*vars\.SL_BRANCH\s*\|\|",
            "release.yml should not duplicate the SL_BRANCH fallback defined in ci.yml",
        )

    def test_ci_workflow_runs_static_tests_before_sl_references_and_build(self) -> None:
        ci = CI_WORKFLOW.read_text(encoding="utf-8")
        test_pos = ci.find("python3 -m unittest discover -s tests")
        sl_pos = ci.find("./.github/actions/sl-references")
        build_pos = ci.find("dotnet build MER/MER.csproj")
        self.assertNotEqual(test_pos, -1, "Static test step not found in ci.yml")
        self.assertNotEqual(sl_pos, -1, "sl-references step not found in ci.yml")
        self.assertNotEqual(build_pos, -1, "Build step not found in ci.yml")
        self.assertLess(test_pos, sl_pos, "Static tests should run before downloading SL references")
        self.assertLess(sl_pos, build_pos, "sl-references should run before dotnet build")


if __name__ == "__main__":
    unittest.main()
