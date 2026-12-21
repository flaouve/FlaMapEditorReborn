# FlaProjectMER Test & Verification Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish automated static/structural/regression tests that run immediately in this environment (Python stdlib `unittest`), plus ready-to-run in-game / C# verification plans for SCP: Secret Laboratory (`net4.8` LabAPI).

**Architecture:** Because this environment has `python3` but no `dotnet`/`mono`/`msbuild` SDK (and no live Unity/SCP:SL server), the runnable suite validates `.csproj` integrity, assembly references, serialization schemas, and regression guards against the defects found during code/security review. Pure C# unit test targets (`StructExtensions`, `VectorConverter`, `ActionOnEventHandlers`, `MapUtils` path validation) are scoped for `dotnet test` once an SDK is available.

**Tech Stack:** Python 3 (`unittest`, `xml.etree.ElementTree`, `re`, `pathlib`) for immediate execution; target project is C# 12 / `.NET Framework 4.8` / `LabAPI` / `Lib.Harmony 2.3.6` / `YamlDotNet` / `Utf8Json`.

**Spec:** User request — analyze `FlaProjectMER` across correctness, quality, and security, then write test scripts.

## Global Constraints

- Do not modify production `.cs` files unless explicitly requested.
- Target environment currently lacks `dotnet`, `mono`, `msbuild`, `nuget`, and `pytest`.
- Executable test scripts must use only the Python 3 standard library so they run anywhere with zero installs.
- Report exact unverified runtime gaps (Harmony patches, Mirror `NetworkServer.Spawn`, Unity `GameObject` lifecycle).

## Review Focus

1. **Double Harmony initialization/unpatching** in `ProjectMER.cs` (`Enable()` overwrites `_harmony`, leaving the first Harmony instance patched forever).
2. **Wrong recursive call & delimiter bug** in `ActionOnEventHandlers.cs` (`HandleMapUnloading` calls `HandleMapLoading`; `Split('|', '|')` splits on single `|`; `Split(':')` breaks on colons inside console commands and crashes if no colon exists).
3. **Path traversal** in `MapUtils.cs` (`GetMapData`, `SaveMap`, `GetSchematicDataByName`) and `Commands/Utility/Merge.cs` — `mapName` / `schematicName` are combined directly into `MapsDir` / `SchematicsDir` without canonical boundary checks.
4. **Object-pool leak** in `Commands/Utility/StaticCheck.cs` — `StringBuilderPool.Shared.Rent()` is not returned on early `return false` branches.
5. **Post-spawn `NetworkIsStatic` ordering** in `Features/Objects/SchematicObject.cs` — must remain after `NetworkServer.Spawn(gameObject)` so Mirror SyncVars are not lost.

---

### Task 1: Project Integrity & Regression Test Script (Python)

**Files:**
- Create: `tests/test_projectmer_static.py`

**Interfaces:**
- Consumes: `ProjectMER.csproj`, `References/*.dll`, `ProjectMER.cs`, `Features/MapUtils.cs`, `Features/Objects/SchematicObject.cs`, `Events/Handlers/Internal/ActionOnEventHandlers.cs`, `Commands/Utility/StaticCheck.cs`, `Commands/Utility/Merge.cs`, `Features/Objects/TeleportObject.cs`.
- Produces: Exit code 0/1 from `python3 -m unittest discover -s tests -v`.

- [ ] **Step 1: Create `tests/test_projectmer_static.py`** covering:
  - `.csproj` validity, `TargetFramework == net4.8`, `Lib.Harmony` package reference, and every `HintPath` DLL existing in `References/`.
  - `SchematicObject.CreateObject` keeps `adminToyBase.NetworkIsStatic = block.IsStatic` after `NetworkServer.Spawn(gameObject)`.
  - `TeleportObject.GetRandomTarget` guards against `Base.Targets.Count == 0`.
  - Regression/defect-detection tests (marked clearly) for known issues:
    - Double `_harmony.PatchAll()` / `_harmony.UnpatchAll()` in `ProjectMER.cs`.
    - `HandleMapUnloading` calling `HandleMapLoading` and `Split('|', '|')` in `ActionOnEventHandlers.cs`.
    - Unvalidated `Path.Combine` in `MapUtils.cs` and `Merge.cs`.
    - Early-return `StringBuilderPool` leak in `StaticCheck.cs`.
    - `ev.Name.Split('.')[0]` in `ProjectMER.cs` `OnMapFileChanged`.
- [ ] **Step 2: Run the test script**
  Run: `python3 -m unittest discover -s tests -v`
  Expected: Structural checks pass; defect/security checks fail (RED) to document each real bug in the codebase (TDD baseline) until fixed.

### Task 2: Pure C# Unit Tests (Future / When `.NET SDK` Is Available)

Target files to test with `xUnit` or `NUnit` once `dotnet`/`mono` is installed:
- `Features/Extensions/StructExtensions.cs`: `GetColorFromString` (hex, RGB:A, invalid input, empty string), `ToVector3`, `TryParseToFloat`, `TryGetVector`.
- `Features/Extensions/DictionaryExtensions.cs`: `TryAdd`, `AddRange` (duplicate keys).
- `Features/VectorConverter.cs`: YAML round-trip serialization for `Vector3`.
- `Events/Handlers/Internal/ActionOnEventHandlers.cs`: extract parsing helpers (`load:a,b`, `unload:a||b`, `console:/bc 10 12:00`, missing colon).
- `Features/MapUtils.cs`: path containment validation (`../../evil`, `valid_map`, `sub/dir`).

### Task 3: In-Game SCP:SL / LabAPI Smoke Test Checklist

Requires a live SCP:SL server with `LabAPI` + `0Harmony.dll` (`2.3.6.0`) + `ProjectMER.dll`:
1. Plugin enables cleanly with zero Harmony duplicate-patch warnings and creates `Maps/` and `Schematics/`.
2. Spawn a schematic containing static & non-static primitives, then run `mp staticcheck <schematicName>` — verify `NetworkIsStatic=true` matches blocks with `Static: true`.
3. Spawn two linked `TeleportObject`s and one with empty `Targets` — verify no exception on `OnTriggerEnter`.
4. Configure `OnRoundStarted` with `unload:MapA,MapB` and `load:MapA||MapB` — verify unloading does not reload maps.
5. Modify a loaded map `.yml` with `EnableFileSystemWatcher: true` (including a filename containing a dot) and confirm clean reload.
