# Objects and Map Files Guide

Maps are stored as YAML files in `MER/Maps/<MapName>.yml`. MER uses `YamlDotNet` with **underscored naming** (`snake_case`) and a custom `VectorConverter` that formats `Vector3` values as `(x, y, z)` (with 3 decimal places on save).

## Common Properties (All Objects)

Every object inherits from `SerializableObject`:

| Property (YAML) | Type | Default | Description |
| --- | --- | --- | --- |
| `position` | `Vector3` | `(0.000, 0.000, 0.000)` | Position relative to `room`, or world position for `SzExterior` |
| `rotation` | `Vector3` | `(0.000, 0.000, 0.000)` | Euler rotation in degrees (relative to `room`, or world for `SzExterior`) |
| `scale` | `Vector3` | `(1.000, 1.000, 1.000)` | Local scale (`Light` and `PlayerSpawnpoint` ignore `scale` in YAML) |
| `room` | `string` | `Unknown` | Format: `<FacilityZone>_<RoomShape>_<RoomName>` (e.g., `LightContainment_Straight_LczHallway`). Any non-3-part value falls back to `SzExterior`. |
| `index` | `int` | `-1` | `-1` spawns the object in **every** matching room. `0`, `1`, `2`, … spawns it only in that room index. |

## Color String Formats

Anywhere a `color` string is accepted (`Primitive`, `Light`, schematic blocks):

- **HTML / Hex:** `#FF0000`, `#00FF0080`, `red`, `white`, `cyan`
- **8-char hex without `#`:** `FF00AAFF` (auto-prefixed with `#`)
- **`R:G:B:A` format:** `255:128:0:1` (RGB are `0–255`, Alpha is `0.0–1.0`)
- Invalid colors fall back to bright magenta (`Color.magenta * 3` for primitives, `Color.magenta` for lights).

---

## All 15 Spawnable Object Types

### 1. `Primitive` (`primitives`)
Spawns a Unity `PrimitiveObjectToy` (Cube, Sphere, Capsule, Cylinder, Plane, Quad).

| Property | Default | Description |
| --- | --- | --- |
| `primitive_type` | `Cube` | `PrimitiveToyType` enum |
| `color` | `#FF0000` | Material color |
| `primitive_flags` | `3` | Bitflags (`Visible = 1`, `Collidable = 2`, so `3` = visible + collidable) |

```yaml
primitives:
  wall0001:
    primitive_type: Cube
    color: '50:50:200:0.7'
    primitive_flags: 3
    position: (0.000, 1.500, 2.000)
    rotation: (0.000, 0.000, 0.000)
    scale: (4.000, 3.000, 0.200)
    room: LightContainment_Straight_LczHallway
    index: 0
```

### 2. `Light` (`lights`)
Spawns a `LightSourceToy`.

| Property | Default | Description |
| --- | --- | --- |
| `color` | `white` | Light color |
| `intensity` | `1` | Brightness |
| `range` | `1` | Radius / distance |
| `shadows` | `Hard` | `LightShadows` (`None`, `Hard`, `Soft`) |
| `strength` | `0` | Shadow strength (`0` to `1`) |
| `light_type` | `Point` | `LightType` (`Spot`, `Directional`, `Point`) |
| `shape` | `Cone` | `LightShape` (`Cone`, `Pyramid`, `Box`) |
| `spot_angle` | `30` | Outer spot cone angle |
| `inner_spot_angle` | `0` | Inner spot cone angle |

```yaml
lights:
  lamp0001:
    color: '#FFAA44'
    intensity: 3.5
    range: 10
    shadows: Soft
    strength: 0.6
    light_type: Point
    position: (0.000, 3.000, 0.000)
    room: Surface_Undefined_SzExterior
    index: -1
```

### 3. `Door` (`doors`)
Spawns a new door **or** modifies an existing vanilla door if the dictionary key matches a vanilla door name (via `Door.Get(key)`).

| Property | Default | Description |
| --- | --- | --- |
| `door_type` | `Lcz` | `Lcz` (`0`), `Hcz` (`1`), `Ez` (`2`), `Bulkdoor` (`3`), `Gate` (`4`) |
| `is_open` | `false` | Initial open/closed state |
| `is_locked` | `false` | Locks the door with `DoorLockReason.SpecialDoorFeature` |
| `required_permissions` | `None` | `DoorPermissionFlags` bitmask |
| `require_all` | `true` | `true` = player needs all flags, `false` = any single flag |

```yaml
doors:
  gate_custom:
    door_type: Gate
    is_open: false
    is_locked: false
    required_permissions: ExitGates
    require_all: true
    position: (12.000, 100.000, -4.000)
    rotation: (0.000, 90.000, 0.000)
    scale: (1.000, 1.000, 1.000)
    room: Surface_Undefined_SzExterior
    index: -1
```

### 4. `Workstation` (`workstations`)
Spawns a weapon attachment workstation.

| Property | Default | Description |
| --- | --- | --- |
| `is_interactable` | `true` | `true` = status `0` (usable), `false` = status `4` (disabled/prop) |

### 5. `ItemSpawnpoint` (`item_spawnpoints`)
Spawns one or more item pickups at a location, with optional multi-use pickup support!

| Property | Default | Description |
| --- | --- | --- |
| `item_type` | `Lantern` | `ItemType` enum |
| `weight` | `-1` | Custom item weight (`-1` keeps default) |
| `attachments_code` | `"-1"` | Firearm attachments code (`-1` or non-uint gives random attachments) |
| `number_of_items` | `1` | How many copies of the item to spawn |
| `number_of_uses` | `1` | How many times players can pick up this item before it disappears (works for both items and ammo!) |
| `use_gravity` | `true` | `false` makes the pickup kinematic (floats in place) |
| `can_be_picked_up` | `true` | `false` locks the pickup as a decorative prop |

```yaml
item_spawnpoints:
  infinite_medkit:
    item_type: Medkit
    weight: -1
    number_of_items: 1
    number_of_uses: 99
    use_gravity: false
    can_be_picked_up: true
    position: (0.000, 1.200, 0.000)
    room: Surface_Undefined_SzExterior
    index: -1
```

### 6. `PlayerSpawnpoint` (`player_spawnpoints`)
Overrides the spawn location and look direction for players spawning as any role listed in `roles`. If multiple spawnpoints match a role, one is picked at random.

| Property | Default | Description |
| --- | --- | --- |
| `roles` | `[]` | List of `RoleTypeId` values (e.g., `ClassD`, `Scientist`, `Scp173`) |

```yaml
player_spawnpoints:
  classd_custom:
    roles:
      - ClassD
    position: (5.000, 100.050, 2.000)
    rotation: (0.000, 180.000, 0.000)
    room: Surface_Undefined_SzExterior
    index: -1
```

### 7. `Capybara` (`capybaras`)
Spawns a collidable `CapybaraToy`. Uses only common properties (`position`, `rotation`, `scale`, `room`, `index`).

### 8. `Text` (`texts`)
Spawns a world-space `TextToy` (supports TextMeshPro rich text tags).

| Property | Default | Description |
| --- | --- | --- |
| `text` | `Custom Text` | Displayed text string |
| `display_size` | `TextToy.DefaultDisplaySize` | Display area size (`Vector3`) |

### 9. `Interactable` (`interactables`)
Spawns an `InvisibleInteractableToy` (useful as an invisible trigger zone / button).

| Property | Default | Description |
| --- | --- | --- |
| `collider_shape` | `Box` | `Box`, `Sphere`, or `Capsule` |
| `interaction_duration` | `0` | Seconds the player must hold `E` (`0` = instant) |
| `is_locked` | `false` | Disables interaction when `true` |

### 10. `Scp079Camera` (`scp079_cameras`)
Spawns a working SCP-079 camera.

| Property | Default | Description |
| --- | --- | --- |
| `camera_type` | `Lcz` | `Lcz` (`0`), `Hcz` (`1`), `Ez` (`2`), `EzArm` (`3`), `Sz` (`4`) |
| `label` | `CustomCamera` | Label shown to SCP-079 |

### 11. `ShootingTarget` (`shooting_targets`)
Spawns a shooting target (interaction/settings menu is blocked on MER-spawned targets so players can't tamper with them).

| Property | Default | Description |
| --- | --- | --- |
| `target_type` | `ClassD` | `Sport` (`0`), `ClassD` (`1`), `Binary` (`2`) |

### 12. `Schematic` (`schematics`)
Spawns a custom schematic from `MER/Schematics/<SchematicName>/<SchematicName>.json`.

| Property | Default | Description |
| --- | --- | --- |
| `schematic_name` | `None` | Folder/file name of the schematic |

### 13. `Teleport` (`teleports`)
Creates an invisible trigger box that teleports any player who walks into it to a random target teleport ID. Map teleports and schematic teleports **share one ID space**.

| Property | Default | Description |
| --- | --- | --- |
| `targets` | `[]` | List of destination teleport IDs (a random one is chosen on each use) |
| `cooldown` | `5` | Cooldown in seconds applied to **both** the source and destination teleports so players don't bounce back immediately |

**Target priority resolution:**
1. If inside a schematic: prefers another teleport with the target ID in the **same schematic**.
2. If on a map: prefers another teleport with the target ID in the **same map and room**.
3. Otherwise falls back to **any** loaded teleport with that ID.

```yaml
teleports:
  tp_a:
    targets:
      - tp_b
    cooldown: 3
    position: (0.000, 1.000, 0.000)
    rotation: (0.000, 0.000, 0.000)
    scale: (2.000, 2.000, 2.000)
    room: Surface_Undefined_SzExterior
    index: -1
  tp_b:
    targets:
      - tp_a
    cooldown: 3
    position: (20.000, 1.000, 0.000)
    rotation: (0.000, 180.000, 0.000)
    scale: (2.000, 2.000, 2.000)
    room: Surface_Undefined_SzExterior
    index: -1
```

### 14. `Locker` (`lockers`)
Spawns any SCP:SL locker or SCP pedestal with custom loot tables and chamber settings.

| Property | Default | Description |
| --- | --- | --- |
| `locker_type` | `PedestalScp500` | `PedestalScp500`, `LargeGun`, `RifleRack`, `Misc`, `Medkit`, `Adrenaline`, `PedestalScp018`, `PedestalScp207`, `PedestalScp244`, `PedestalScp268`, `PedestalScp1853`, `PedestalScp2176`, `PedestalScpScp1576`, `PedestalAntiScp207`, `PedestalScp1344`, `ExperimentalWeapon` |
| `loot` | `[]` | List of `{ target_item, remaining_uses, min_per_chamber, max_per_chamber, probability_points }` |
| `chambers` | `[]` | List of `{ acceptable_items, is_open, required_permissions }` |

Changing `locker_type` automatically populates `loot` and `chambers` with that locker's default vanilla configuration.

### 15. `Waypoint` (`waypoints`)
Spawns a `WaypointToy` (with `bounds_size = Scale` and `visualize_bounds = true`). Used for network culling / bounds visualization.

---

## Built-In Harmony Patches

MER automatically applies 3 Harmony patches when enabled:

1. **`AlphaWarheadCanBeDetonatedFix`** — Allows players to survive/die correctly based on zone/elevator bounds when the warhead detonates (supports custom rooms/elevators).
2. **`ExperimentalWeaponLockerGlobalLimitsPatch`** — For MER-spawned `ExperimentalWeapon` lockers, properly respects `RemainingUses`, `AcceptableItems`, `ProbabilityPoints`, `MinPerChamber`, and `MaxPerChamber`.
3. **`PocketDimensionExitDoorPatch`** — Prevents SCP-106's pocket dimension exit finder from picking MER-spawned doors as exit doors.
