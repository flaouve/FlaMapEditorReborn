# Commands Reference

All commands run through the **Remote Admin** parent command:

- Base command: `mapeditor`
- Aliases: `mer`, `mp`

In the examples below, `mp` is used for brevity (you can always replace it with `mer` or `mapeditor`).

Every command checks a permission in the format `mpr.<command>`. Note that `position`, `rotation`, and `scale` subcommands (`set`, `add`, `bring`, `grab`) all check the parent permission (`mpr.position`, `mpr.rotation`, `mpr.scale`).

Running `mp` with no arguments lists all subcommands you have permission to use.

---

## Map Management Commands

### `mp load <mapName>`
- **Aliases:** `l`
- **Permission:** `mpr.load`
- **What it does:** Loads `MER/Maps/<mapName>.yml` into the game. If the map is already loaded, it unloads and reloads it with the latest file contents.

```text
mp load CoolMap
mp l Arena
```

### `mp save <mapName>`
- **Aliases:** `s`
- **Permission:** `mpr.save`
- **What it does:** Merges everything currently in the temporary `Untitled` map into `<mapName>` (whether `<mapName>` is already loaded, exists on disk, or is brand new), writes `MER/Maps/<mapName>.yml`, clears `Untitled`, and reloads `<mapName>`.
- **Note:** The name `Untitled` is reserved and cannot be saved to.

```text
mp save CoolMap
mp s LobbyDecoration
```

### `mp unload [mapName]`
- **Aliases:** `unl`
- **Permission:** `mpr.unload`
- **What it does:** Unloads a specific loaded map, destroying all of its spawned objects. If you omit `<mapName>`, it **unloads all currently loaded maps**.

```text
mp unload CoolMap    # Unloads only CoolMap
mp unload            # Unloads ALL loaded maps
```

### `mp list`
- **Aliases:** `li`, `ls`
- **Permission:** `mpr.list`
- **What it does:** Lists all saved and loaded maps along with their status:
  - `(loaded, saved)` — green
  - `(loaded, not saved)` — red (map has unsaved changes / `IsDirty = true`)
  - `(unloaded)` — grey
  Also lists all available schematic names found under `MER/Schematics/`.

```text
mp list
mp ls
```

### `mp merge <outputMapName> <inputMap1> <inputMap2> [inputMap3 ...]`
- **Aliases:** none
- **Permission:** `mpr.merge`
- **What it does:** Combines two or more existing map YAML files into a new saved map file `<outputMapName>.yml`. The output map name is validated against path traversal.

```text
mp merge FullFacility LczProps HczProps EzProps
```

---

## Tool Gun & Object Lifecycle Commands

### `mp toolgun`
- **Aliases:** `tg`
- **Permission:** `mpr.toolgun`
- **Player-only:** Cannot be run from the server console.
- **What it does:** Gives you a Tool Gun (a modified COM-18) if you don't have one, or removes it if you already do. Fails if your inventory is full.

```text
mp tg
```

### `mp create [objectTypeOrSchematicName] [posX posY posZ]`
- **Aliases:** `cr`, `spawn`
- **Permission:** `mpr.create`
- **What it does:**
  - With **no arguments**: prints the list of all built-in spawnable `ToolGunObjectType` names and their numeric IDs.
  - With **1 argument**: spawns the built-in object type (case-insensitive) or custom schematic (by file name) at the point you are looking at (100m raycast against `Default`, `Door`, `CCTV` layers).
  - With **4 arguments**: spawns the object at the exact world coordinates `(posX, posY, posZ)`.
  - Automatically selects the spawned object if `AutoSelect: true` in config.

```text
mp create                            # Lists all spawnable object types
mp create Primitive                  # Spawns a Primitive where you are looking
mp create Door 10.5 100.0 -5.2       # Spawns a Door at exact coordinates
mp spawn MyCustomHouse               # Spawns schematic "MyCustomHouse" where you look
mp cr Light 0 102 0                  # Spawns a Light at (0, 102, 0)
```

### `mp select [id]`
- **Aliases:** `sel`, `choose`
- **Permission:** `mpr.select`
- **Player-only:** Cannot be run from the server console.
- **What it does:**
  - With **an ID**: selects the loaded MapEditorObject with that exact ID.
  - With **no arguments**: raycasts to select the object you are looking at (works on indicator objects too). If you are not looking at any object while one is already selected, it deselects it.

```text
mp select                 # Select object you are looking at (or deselect)
mp sel a1b2c3d4           # Select object by its 8-character ID
```

### `mp delete [id]`
- **Aliases:** `del`, `remove`, `rm`
- **Permission:** `mpr.delete`
- **Player-only:** Cannot be run from the server console.
- **What it does:** Deletes an object by its ID, or deletes the object you are currently looking at if no ID is provided.

```text
mp delete                 # Delete object you are looking at
mp rm a1b2c3d4            # Delete object by ID
```

---

## Modifying the Selected Object

Before using any of these commands, select an object with `mp select`, `mp create` (with `AutoSelect: true`), or the Tool Gun's Select mode.

### `mp modify [propertyName] [value...]`
- **Aliases:** `mod`
- **Permission:** `mpr.modify`
- **Player-only:** Cannot be run from the server console.
- **What it does:**
  - With **no arguments**: prints the object's `MapName`, `ID`, and all modifiable properties with their current values.
  - **Special property `map`**: moves the object to another map (creates the map in memory if it doesn't exist yet, reloads both maps). Cannot move to `Untitled`.
  - **Special property `id`**: renames the object's ID (fails if the new ID is already in use).
  - **Any other property**: matches the **first** modifiable property whose name contains `<propertyName>` (case-insensitive).
    - **Strings**: joins all remaining arguments with spaces so multi-word text works.
    - **Collections** (lists such as `Roles` or `Targets`): use `add`/`a` or `remove`/`rm` followed by one or more values.
    - **Enums**: accepts either the text name or numeric value (sum numbers for flags). If you pass an invalid value or omit the value on an enum, it prints every valid enum option and its number.
    - **Numbers/Booleans/Vectors**: parsed using `TypeDescriptor`.

```text
# Inspect all properties of the selected object
mp mod

# Change a Primitive's color and type
mp mod color #00AAFF
mp mod primitivetype Sphere

# Change a Light's intensity and range
mp mod intensity 5.5
mp mod range 12

# Change a Text object's text (multi-word strings are joined automatically)
mp mod text Welcome to the Lobby!

# Edit a PlayerSpawnpoint's Roles list
mp mod roles add ClassD Scientist
mp mod roles remove Scientist

# Edit a Teleport's Targets list
mp mod targets a target_tp_id
mp mod targets rm old_tp_id

# Show valid enum values for a property
mp mod doortype invalid

# Move an object into another map
mp mod map LobbyMap

# Rename an object's ID (useful for Teleports and Door keys)
mp mod id lobby_tp_1
```

### `mp position`
- **Aliases:** `pos`
- **Permission:** `mpr.position`
- **Player-only:** Cannot be run from the server console.
- **Subcommands:**
  - `mp pos set <x> <y> <z>` — sets the object's room-relative position directly.
  - `mp pos add <x> <y> <z>` — adds `<x> <y> <z>` to the object's current position.
  - `mp pos bring` — moves the object to your current position (converted to the object's room-relative space).
  - `mp pos grab` — toggles "grab mode": the object floats in front of your camera at its current distance, updating every 0.1s. Run `mp pos grab` again to drop and save the new position. (Doors are re-spawned over the network while dragging.)

```text
mp pos set 0 2.5 -1
mp pos add 0 0.5 0
mp pos bring
mp pos grab          # Start dragging
mp pos grab          # Stop dragging and lock in position
```

### `mp rotation`
- **Aliases:** `rot`
- **Permission:** `mpr.rotation`
- **Player-only:** Cannot be run from the server console.
- **Subcommands:**
  - `mp rot set <x> <y> <z>` — sets Euler rotation in degrees.
  - `mp rot add <x> <y> <z>` — adds Euler rotation in degrees.

```text
mp rot set 0 180 0
mp rot add 0 15 0
```

### `mp scale`
- **Aliases:** `scl`
- **Permission:** `mpr.scale`
- **Player-only:** Cannot be run from the server console.
- **Subcommands:**
  - `mp scl set <x> <y> <z>` — sets local scale.
  - `mp scl add <x> <y> <z>` — adds to local scale.

```text
mp scl set 3 0.2 3
mp scl add 0.5 0.5 0.5
```

---

## Utility Commands

### `mp indicators`
- **Aliases:** `i`, `si`
- **Permission:** `mpr.indicators`
- **What it does:** Toggles visible helper indicators for otherwise invisible objects:
  - Lights (small colored sphere)
  - Interactables (yellow shape matching `ColliderShape` and `Scale`)
  - Item spawnpoints (small green cube)
  - Player spawnpoints (colored cylinder + directional arrow, tinted by `Roles`)
  - Teleports (cyan/white cube + directional arrow — including teleports inside schematics!)
  - Texts (small white cube)
  - Waypoints (bounds helper)

```text
mp indicators     # Turns indicators ON if off, OFF if on
mp i
```

### `mp staticcheck [schematicName]`
- **Aliases:** `sc`, `statcheck`
- **Permission:** `mpr.staticcheck`
- **What it does:** Diagnostic command that inspects loaded `SchematicObject` instances and counts how many `AdminToyBase` blocks have `NetworkIsStatic = true` vs `false`. Useful to verify that static schematic blocks are properly flagged to avoid unnecessary network updates.

```text
mp staticcheck
mp sc MyBigMap
```

### `mp version`
- **Aliases:** `ver`, `v`
- **Permission:** `mpr.version`
- **What it does:** Displays the currently installed MER plugin version.

```text
mp version
mp v
```
