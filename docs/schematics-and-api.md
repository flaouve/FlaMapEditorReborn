# Schematics and Developer API

## Schematic Folder Layout

Place custom schematics inside:

```text
<LabAPI Configs>/MER/Schematics/<SchematicName>/
├── <SchematicName>.json              # Required (Utf8Json format)
├── <SchematicName>-Rigidbodies.json  # Optional: Dictionary<int ObjectId, SerializableRigidbody>
└── <AnimatorBundleName>              # Optional: Unity AssetBundle containing a RuntimeAnimatorController
```

> If you accidentally drop `<SchematicName>.json` directly into `MER/Schematics/`, MER automatically creates the subfolder and moves the file into place the first time it loads it.

## Schematic Block Types (`BlockType`)

| Value | Name | Description & Special Properties |
| :---: | --- | --- |
| `0` | `Empty` | Invisible parent/pivot transform (`Scale == 0` defaults to `Vector3.one`). |
| `1` | `Primitive` | `PrimitiveType`, `Color`, `PrimitiveFlags` (falls back to visible + collidable if `Scale.x >= 0`), `Static`. |
| `2` | `Light` | `LightType`, `Color`, `Intensity`, `Range`, `ShadowType`, `Shape`, `SpotAngle`, `InnerSpotAngle`, `ShadowStrength` (or legacy `Shadows` bool), `Static`. |
| `3` | `Pickup` | `ItemType`, optional `Chance` (0–100%), `AttachmentsCode`, `Uses` (multi-use pickups), `Locked` (turns the pickup into an unpickupable **button** that fires `Schematic.ButtonInteracted`!). |
| `4` | `Workstation` | Optional `IsInteractable` bool. |
| `5` | `Schematic` | Marks a nested sub-schematic block (children skipped from duplicate spawn). |
| `6` | `Teleport` | `Id`, `Targets` (string list), `Cooldown` (float). Shares ID space with map teleports! |
| `7` | `Locker` | Enum value reserved for schematic lockers (currently spawns as empty fallback). |
| `8` | `Text` | `Text`, `DisplaySize` (`{ x, y }`, multiplied by `20` internally), `Static`. |
| `9` | `Interactable` | `Shape`, `InteractionDuration`, `IsLocked`. **Animation toggle support:** if you set `TargetAnimatorId` and `AnimationStateName` (and optional `AnimationStateName2`), interacting plays/toggles that state on the target block's `Animator`! |
| `10` | `Waypoint` | Optional `Priority` (`0–255`, defaults to `255`). Uses `Scale` as `NetworkBoundsSize`. |

### `Static` Flag Optimization

In `SchematicBlockData`, setting `"Static": true` inside a block's `Properties` causes MER to apply `adminToyBase.NetworkIsStatic = true` **after** `NetworkServer.Spawn()`. That prevents Mirror from sending per-tick transform updates for immovable blocks. You can verify it in-game with:

```text
mp staticcheck <SchematicName>
```

---

## Developer C# API

Other LabAPI plugins can reference `MER.dll` and spawn, animate, or react to schematics programmatically.

### 1. Spawning Objects (`MER.Features.ObjectSpawner`)

```csharp
using MER.Features;
using MER.Features.Objects;
using MER.Features.Serializable;
using UnityEngine;

// Spawn a schematic safely
if (ObjectSpawner.TrySpawnSchematic("MyCustomBossArena", new Vector3(0, 100, 0), Quaternion.Euler(0, 90, 0), Vector3.one, out SchematicObject schematic))
{
    // Destroy it later
    schematic.Destroy();
}

// Or spawn directly
SchematicObject spawned = ObjectSpawner.SpawnSchematic("MyProp", position, eulerAngles);

// Spawn a primitive
AdminToys.PrimitiveObjectToy cube = ObjectSpawner.SpawnPrimitive(new SerializablePrimitive
{
    PrimitiveType = AdminToys.PrimitiveToyType.Cube,
    Color = "#00FFAA",
    Position = new Vector3(0, 102, 0),
    Scale = new Vector3(2, 2, 2)
});
```

### 2. Managing Maps (`MER.Features.MapUtils`)

```csharp
using MER.Features;

MapUtils.LoadMap("EventArena");
MapUtils.UnloadMap("EventArena");
MapUtils.SaveMap("MyTempMap");

if (MapUtils.TryGetSchematicDataByName("MyProp", out var data))
{
    // Inspect data.Blocks
}
```

### 3. Playing Animations (`MER.Features.AnimationController`)

```csharp
using MER.Features;
using MER.Features.Objects;

AnimationController anim = schematic.AnimationController; // or AnimationController.Get(schematic)
anim.Play("OpenDoor");                  // Plays state on animator index 0
anim.Play("OpenDoor", "DoorAnimator");  // Plays state by animator GameObject name
anim.Play("IsOpen", true);              // Sets a bool parameter on animator index 0
anim.Stop();                            // Stops playback on animator index 0
```

### 4. Subscribing to Schematic Events (`MER.Events.Handlers.Schematic`)

| Event | EventArgs Properties | Notes |
| --- | --- | --- |
| `SchematicSpawning` | `Data`, `Name`, `IsAllowed` | Fired **before** spawning. Set `ev.IsAllowed = false` to cancel or modify `ev.Data`. |
| `SchematicSpawned` | `Schematic`, `Name` | Fired after all blocks, rigidbodies, and animators are initialized. |
| `ButtonInteracted` | `Pickup`, `Player`, `Schematic` | Fired when a player searches a schematic `Pickup` block that has the `Locked` property. |
| `SchematicDestroyed` | `Schematic`, `Name` | Fired inside `SchematicObject.OnDestroy()`. |

```csharp
using MER.Events.Arguments;
using MER.Events.Handlers;

public void RegisterEvents()
{
    Schematic.SchematicSpawning += OnSchematicSpawning;
    Schematic.SchematicSpawned += OnSchematicSpawned;
    Schematic.ButtonInteracted += OnButtonInteracted;
    Schematic.SchematicDestroyed += OnSchematicDestroyed;
}

private void OnSchematicSpawning(SchematicSpawningEventArgs ev)
{
    if (ev.Name == "BlockedSchematic")
        ev.IsAllowed = false;
}

private void OnSchematicSpawned(SchematicSpawnedEventArgs ev)
{
    LabApi.Features.Console.Logger.Info($"Spawned schematic: {ev.Name} with {ev.Schematic.AttachedBlocks.Count} blocks.");
}

private void OnButtonInteracted(ButtonInteractedEventArgs ev)
{
    ev.Player.SendHint($"You pressed a button on {ev.Schematic.Name}!");
}

private void OnSchematicDestroyed(SchematicDestroyedEventArgs ev)
{
    LabApi.Features.Console.Logger.Info($"Destroyed schematic: {ev.Name}");
}
```
