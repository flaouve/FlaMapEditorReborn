#!/usr/bin/env python3
"""
Automated project integrity, regression, and security checks for FlaProjectMER
(upgraded to Michal78900/MapEditorReborn 15.0 / MER structure).

Run:
    python3 -m unittest discover -s tests -v

Note:
    This environment does not have dotnet/mono/msbuild or a live SCP:SL server,
    so this suite verifies project metadata, assembly references, serialization
    invariants, and known bug/security/feature guards directly against the source tree.
"""

from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_text(rel_path: str) -> str:
    return (ROOT / rel_path).read_text(encoding="utf-8")


class TestProjectStructure(unittest.TestCase):
    """Validates MER 15.0 .csproj configuration, workflows, and namespace migration."""

    def setUp(self) -> None:
        self.csproj_path = ROOT / "MER" / "MER.csproj"
        self.tree = ET.parse(self.csproj_path)
        self.root = self.tree.getroot()

    def test_csproj_targets_net48(self) -> None:
        tf = self.root.findtext(".//TargetFramework")
        self.assertEqual(tf, "net48")

    def test_csproj_uses_harmony_and_publicizer_packages(self) -> None:
        refs = {
            elem.attrib.get("Include"): elem.attrib.get("Version")
            for elem in self.root.findall(".//PackageReference")
        }
        self.assertIn("Lib.Harmony", refs)
        self.assertEqual(refs["Lib.Harmony"], "2.3.6")
        self.assertIn("BepInEx.AssemblyPublicizer.MSBuild", refs)

    def test_csproj_has_scpsl_15_references(self) -> None:
        refs = {
            elem.attrib.get("Include"): elem.attrib
            for elem in self.root.findall(".//Reference")
        }
        self.assertIn("Northwood.SCPSL", refs)
        self.assertEqual(refs["Northwood.SCPSL"].get("Publicize"), "true")
        self.assertIn("DigitalDust", refs)
        self.assertIn("Utf8Json", refs)
        self.assertIn("LabApi", refs)

    def test_upstream_workflows_present_and_legacy_removed(self) -> None:
        self.assertTrue((ROOT / ".github" / "workflows" / "ci.yml").is_file())
        self.assertTrue((ROOT / ".github" / "workflows" / "release.yml").is_file())
        self.assertFalse((ROOT / ".github" / "workflows" / "build-and-release.yml").exists())

    def test_no_legacy_projectmer_root_files(self) -> None:
        self.assertFalse((ROOT / "ProjectMER.cs").exists())
        self.assertFalse((ROOT / "ProjectMER.csproj").exists())
        self.assertFalse((ROOT / "ProjectMER.sln").exists())

    def test_no_legacy_projectmer_references_in_mer_sources(self) -> None:
        hits: list[str] = []
        for cs_file in (ROOT / "MER").rglob("*.cs"):
            content = cs_file.read_text(encoding="utf-8", errors="ignore")
            if "ProjectMER" in content:
                hits.append(str(cs_file.relative_to(ROOT)))
        self.assertEqual(hits, [], f"Legacy ProjectMER references found in: {hits}")

    def test_parent_command_registers_staticcheck_and_version(self) -> None:
        src = read_text("MER/Commands/MapEditorParentCommand.cs")
        self.assertIn("RegisterCommand(new StaticCheck());", src)
        self.assertIn("RegisterCommand(new VersionCommand());", src)

    def test_config_defines_debug_option(self) -> None:
        src = read_text("MER/Configs/Config.cs")
        self.assertIn("public bool debug { get; set; } = false;", src)

    def test_unit_test_project_targets_mer_csproj(self) -> None:
        src = read_text("tests/ProjectMER.Tests/ProjectMER.Tests.csproj")
        self.assertIn(r"..\..\MER\MER.csproj", src)
        self.assertIn("<TargetFramework>net48</TargetFramework>", src)


class TestKnownAndPortedFeatures(unittest.TestCase):
    """Guards for upstream 15.0 invariants and ported fork features."""

    def test_schematic_object_applies_network_is_static_after_spawn(self) -> None:
        src = read_text("MER/Features/Objects/SchematicObject.cs")
        spawn_pos = src.find("NetworkServer.Spawn(gameObject);")
        static_pos = src.find("adminToyBase.NetworkIsStatic = block.IsStatic;")
        self.assertNotEqual(spawn_pos, -1, "NetworkServer.Spawn(gameObject) not found")
        self.assertNotEqual(static_pos, -1, "NetworkIsStatic assignment not found")
        self.assertGreater(
            static_pos,
            spawn_pos,
            "NetworkIsStatic must be applied AFTER NetworkServer.Spawn(gameObject)",
        )

    def test_schematic_object_guards_duplicate_object_ids(self) -> None:
        src = read_text("MER/Features/Objects/SchematicObject.cs")
        self.assertIn("if (!ObjectFromId.ContainsKey(block.ObjectId))", src)

    def test_schematic_block_data_supports_is_static_pickup_interactable_waypoint(self) -> None:
        src = read_text("MER/Features/Serializable/Schematics/SchematicBlockData.cs")
        self.assertIn("public bool IsStatic =>", src)
        self.assertIn('"AttachmentsCode"', src)
        self.assertIn("PickupEventsHandler.PickupUsesLeft[pickup.Serial] = uses;", src)
        self.assertIn('"TargetAnimatorId"', src)
        self.assertIn('"AnimationStateName"', src)
        self.assertIn('"AnimationStateName2"', src)
        self.assertIn("interactable.OnInteracted += action;", src)
        self.assertIn("interactable.OnSearched += action;", src)
        self.assertIn('"Priority"', src)

    def test_serializable_objects_disable_network_is_static_by_default(self) -> None:
        files = [
            ("MER/Features/Serializable/Schematics/SerializableSchematic.cs", "schematic.NetworkIsStatic = false;"),
            ("MER/Features/Serializable/SerializableLight.cs", "light.NetworkIsStatic = false;"),
            ("MER/Features/Serializable/SerializablePrimitive.cs", "primitive.NetworkIsStatic = false;"),
            ("MER/Features/Serializable/SerializableText.cs", "text.NetworkIsStatic = false;"),
        ]
        for path, snippet in files:
            with self.subTest(path=path):
                self.assertIn(snippet, read_text(path))

    def test_teleport_get_random_target_guards_empty_list(self) -> None:
        src = read_text("MER/Features/Objects/TeleportObject.cs")
        self.assertIn("if (Base.Targets.Count == 0)", src)

    def test_yaml_parser_disables_aliases_and_registers_vector_converter(self) -> None:
        src = read_text("MER/Features/YamlParser.cs")
        self.assertIn(".DisableAliases()", src)
        self.assertIn(".WithTypeConverter(new VectorConverter())", src)

    def test_no_hardcoded_secrets_or_tokens_in_cs_files(self) -> None:
        secret_patterns = [
            re.compile(r"(api[_-]?key|secret|password|token)\s*=\s*\"[^\"]{12,}\"", re.I),
            re.compile(r"BEGIN (RSA|EC|OPENSSH) PRIVATE KEY"),
        ]
        hits: list[str] = []
        for cs_file in ROOT.rglob("*.cs"):
            content = cs_file.read_text(encoding="utf-8", errors="ignore")
            for pat in secret_patterns:
                if pat.search(content):
                    hits.append(str(cs_file.relative_to(ROOT)))
        self.assertEqual(hits, [], f"Potential hardcoded secrets in: {hits}")


class TestRegressionAndSecurityGuards(unittest.TestCase):
    """Regression guards for bug fixes and security hardening."""

    def test_mer_enable_patches_harmony_once(self) -> None:
        src = read_text("MER/MER.cs")
        self.assertEqual(src.count("_harmony.PatchAll();"), 1)

    def test_mer_disable_unpatches_only_own_harmony_id_once(self) -> None:
        src = read_text("MER/MER.cs")
        self.assertEqual(src.count("_harmony.UnpatchAll(_harmony.Id);"), 1)

    def test_map_file_watcher_handles_dots_in_filename(self) -> None:
        src = read_text("MER/MER.cs")
        self.assertNotIn("ev.Name.Split('.')[0]", src)
        self.assertIn("Path.GetFileNameWithoutExtension(ev.Name)", src)

    def test_action_handler_unload_calls_unload_map(self) -> None:
        src = read_text("MER/Events/Handlers/Internal/ActionOnEventHandlers.cs")
        self.assertIn('case "unload":', src)
        self.assertIn("MapUtils.UnloadMap(x)", src)

    def test_action_handler_splits_double_pipe_and_preserves_colons(self) -> None:
        src = read_text("MER/Events/Handlers/Internal/ActionOnEventHandlers.cs")
        self.assertIn('element.Split([\':\'], 2)', src)
        self.assertIn('group.Split(["||"]', src)
        self.assertNotIn("Split('|', '|')", src)
        self.assertNotIn("element.Split(':');", src)

    def test_staticcheck_returns_stringbuilder_before_early_return(self) -> None:
        src = read_text("MER/Commands/Utility/StaticCheck.cs")
        rent_idx = src.find("StringBuilderPool.Shared.Rent()")
        self.assertNotEqual(rent_idx, -1)
        after_rent = src[rent_idx:]
        early_returns = list(re.finditer(r"return\s+false;", after_rent))
        leaked = [
            m.start()
            for m in early_returns
            if "StringBuilderPool.Shared.Return(sb)" not in after_rent[: m.start()]
            and "StringBuilderPool.Shared.ToStringReturn(sb)" not in after_rent[: m.start()]
        ]
        self.assertEqual(
            leaked,
            [],
            "StaticCheck.cs returns early after Rent() without returning sb to StringBuilderPool",
        )

    def test_maputils_validates_paths_against_directory_traversal(self) -> None:
        src = read_text("MER/Features/MapUtils.cs")
        self.assertIn("GetValidatedPath(", src)
        self.assertIn("GetFullPath", src)
        self.assertIn("StartsWith", src)
        self.assertIn("GetInvalidFileNameChars", src)

    def test_merge_command_validates_output_map_path(self) -> None:
        src = read_text("MER/Commands/Utility/Merge.cs")
        self.assertIn("GetValidatedPath", src)


if __name__ == "__main__":
    unittest.main()
