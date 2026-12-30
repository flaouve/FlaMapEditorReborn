# GEMINI.md — FlaMapEditorReborn

Project guidelines, fork rules, and verification conventions for AI agents and contributors working in this repository.

## Repositories

- **Fork (`origin`):** `https://github.com/flaouve/FlaMapEditorReborn.git`
- **Upstream (main repo):** `https://github.com/Michal78900/MapEditorReborn.git`
- **Last synced upstream commit:** `a85d574` (`chore(release): 2026.12.29.1`)

Always treat this repo as a fork of `Michal78900/MapEditorReborn`: inspect upstream updates cleanly before merging, and preserve fork customizations listed below.

## Tech Stack & Layout

- **Target:** SCP: Secret Laboratory (`LabAPI`) plugin
- **Language / Runtime:** C# 12, `.NET Framework 4.8` (`net48`)
- **Key Packages:** `Lib.Harmony 2.3.6`, `BepInEx.AssemblyPublicizer.MSBuild 0.4.3`
- **Key Paths:**
  - `MER/` — Plugin source (`MER/MER.csproj`, `MER/MER.cs`, commands, features, patches)
  - `tests/test_projectmer_static.py` — Python stdlib static/integrity/regression tests
  - `tests/test_ci_workflows.py` — Python stdlib CI workflow & `sl-references` consistency tests
  - `tests/ProjectMER.Tests/` — C# unit test project targeting `..\..\MER\MER.csproj` (`net48`)
  - `.github/workflows/ci.yml` — Primary CI workflow (single source of truth for `SL_BRANCH`)
  - `.github/workflows/release.yml` — Tag-triggered release workflow (delegates to `ci.yml`)
  - `.github/actions/sl-references/` — Downloads SCP:SL dedicated server DLLs via DepotDownloader
  - `docs/` — Bilingual documentation (English + Turkish `*_tr.md`)

## Testing & Verification

This environment typically does **not** have `dotnet`, `mono`, or `msbuild` installed. Run the static test suite before every commit or push:

```bash
python3 -m unittest discover -s tests -v
```

Rules:
- Executable test scripts in `tests/*.py` must use **only the Python 3 standard library** (no third-party dependencies like `PyYAML` or `pytest`).
- Follow TDD for bug fixes and new checks: write a failing test first, verify it fails for the expected reason, implement the minimal fix, then run the full suite.
- Do not claim `dotnet build` or live in-game SCP:SL behavior is verified unless it was actually run.

## CI & Workflow Rules

- **Default SCP:SL branch:** Keep `SL_BRANCH` defaulting to `'public-beta'` in `.github/workflows/ci.yml` (and keep its comment `#   3. public-beta` in sync).
- **Single source of truth:** Do **not** duplicate the `SL_BRANCH` / `sl_branch` fallback in `.github/workflows/release.yml`; let it inherit from `ci.yml`.
- **Fast-fail order:** In `.github/workflows/ci.yml`, `Run static checks` must run **before** `./.github/actions/sl-references` and `Build`.
- **Reference alignment:** Every SCP:SL `<Reference>` in `MER/MER.csproj` must be listed in `.github/actions/sl-references/dlls.txt` (no duplicates, trailing newline required).
- **Diagnostics:** `.github/actions/sl-references/action.yml` must check `[ -d "$MANAGED" ]` and list downloaded files when expected DLLs are missing.

## Fork Customizations to Preserve

When merging or rebasing from `Michal78900/MapEditorReborn`, do not silently drop these fork additions/invariants:

- **Commands:** `StaticCheck` (`mp staticcheck`) and `VersionCommand` (`mp version`) registered in `MER/Commands/MapEditorParentCommand.cs`.
- **Config:** `public bool debug { get; set; } = false;` in `MER/Configs/Config.cs`.
- **Security & Robustness:**
  - `MapUtils.GetValidatedPath(...)` directory traversal checks in `MER/Features/MapUtils.cs` and `MER/Commands/Utility/Merge.cs`.
  - `StringBuilderPool.Shared.Return(sb)` / `ToStringReturn(sb)` before any early return in `MER/Commands/Utility/StaticCheck.cs`.
  - `YamlParser` keeps `.DisableAliases()` and `.WithTypeConverter(new VectorConverter())`.
  - `TeleportObject` guards `Base.Targets.Count == 0`.
  - No hardcoded secrets or tokens in `.cs` files.
- **Harmony & Lifecycle:**
  - Single `_harmony.PatchAll();` on enable and single `_harmony.UnpatchAll(_harmony.Id);` on disable in `MER/MER.cs`.
  - Map file watcher uses `Path.GetFileNameWithoutExtension(ev.Name)` (handles dots in filenames).
- **Schematics & NetworkIsStatic:**
  - Apply `adminToyBase.NetworkIsStatic = block.IsStatic;` **after** `NetworkServer.Spawn(gameObject);` in `MER/Features/Objects/SchematicObject.cs`.
  - Guard duplicate `ObjectId` keys before inserting into `ObjectFromId`.
  - Keep `NetworkIsStatic = false` defaults on `SerializableSchematic`, `SerializableLight`, `SerializablePrimitive`, `SerializableText`.
  - Preserve `IsStatic`, pickup (`AttachmentsCode`, `Uses`, `Locked`), interactable (`TargetAnimatorId`, `AnimationStateName`, `AnimationStateName2`), and waypoint (`Priority`) handling in `SchematicBlockData.cs`.

## Syncing With Upstream

To check upstream updates without modifying the working tree or local branches:

```bash
git fetch https://github.com/Michal78900/MapEditorReborn.git main
git log --oneline a85d574..FETCH_HEAD
```

Before merging upstream:
- Pay special attention to `MER/MER.csproj` (e.g., embedded NuGet `<Reference Include="$(Pkg...)">` entries should be distinguished from SCP:SL DLLs in `tests/test_ci_workflows.py`).
- Carefully reconcile any overlapping edits in `MER/Commands/MapEditorParentCommand.cs`, `MER/Commands/Utility/Merge.cs`, `MER/Features/MapUtils.cs`, `MER/Features/Objects/SchematicObject.cs`, `MER/Features/Serializable/Schematics/SchematicBlockData.cs`, `MER/Features/Serializable/Schematics/SerializableSchematic.cs`, and `MER/MER.cs`.

## Code & Docs Conventions

- Follow `.editorconfig` (`CS8618` and `CS0618` are set to `silent` for `*.cs`).
- Do **not** reintroduce legacy `ProjectMER` root files or references inside `MER/`.
- When changing user-facing features, commands, or config options, update both English and Turkish docs in `docs/`.
- Keep `MER/MER.cs` `Version` aligned with release tags (checked by `.github/workflows/release.yml`).
- Never push or force-push changes unless explicitly requested by the user.
