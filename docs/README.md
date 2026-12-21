# MER (MapEditorReborn for LabAPI) Documentation

Welcome to the documentation for **MER** — an SCP: Secret Laboratory LabAPI plugin that lets you spawn, position, customize, save, and automate map objects and custom Unity schematics.

This documentation is written in both **English** (`*.md`) and **Turkish** (`*_tr.md`).

## Documentation Index

| Guide | English | Türkçe | What You Will Learn |
| --- | --- | --- | --- |
| Overview & Quick Start | [README.md](README.md) | [README_tr.md](README_tr.md) | Folder structure, quick workflow, and navigation |
| Commands Reference | [commands.md](commands.md) | [commands_tr.md](commands_tr.md) | Every `mp` / `mer` / `mapeditor` command, alias, permission, and example |
| Tool Gun Guide | [toolgun.md](toolgun.md) | [toolgun_tr.md](toolgun_tr.md) | How to spawn, select, and delete objects in-game with the Tool Gun |
| Objects & Map Files | [objects-and-maps.md](objects-and-maps.md) | [objects-and-maps_tr.md](objects-and-maps_tr.md) | All 15 object types, YAML structure, room indexing, colors, teleports, lockers, and patches |
| Config & Event Actions | [configuration-and-events.md](configuration-and-events.md) | [configuration-and-events_tr.md](configuration-and-events_tr.md) | Plugin settings and automatic actions on round/warhead/decontamination events |
| Schematics & Developer API | [schematics-and-api.md](schematics-and-api.md) | [schematics-and-api_tr.md](schematics-and-api_tr.md) | Schematic JSON format, blocks, animations, rigidbodies, and C# API for plugin developers |

## Directory Layout on the Server

When the plugin starts, it creates these directories under LabAPI's `Configs` folder:

```text
<LabAPI Configs>/MER/
├── Maps/                  # Saved map YAML files (e.g. CoolMap.yml)
└── Schematics/            # Custom schematics
    └── MySchematic/
        ├── MySchematic.json
        ├── MySchematic-Rigidbodies.json   # Optional
        └── my_animator_bundle             # Optional AssetBundle
```

## Quick Start: Creating and Saving Your First Map

1. **Give yourself the Tool Gun** (or use commands directly):
   ```text
   mp tg
   ```
2. **Spawn an object** where you are looking:
   ```text
   mp create Primitive
   ```
   By default (`AutoSelect: true`), the newly spawned object is automatically selected.
3. **Move, rotate, scale, or change properties** of the selected object:
   ```text
   mp pos add 0 1 0
   mp rot set 0 90 0
   mp scl set 2 2 2
   mp mod color #00FF88
   ```
4. **Save your work** from the temporary `Untitled` map into a named map file (`MER/Maps/LobbyMap.yml`):
   ```text
   mp save LobbyMap
   ```
5. **Load it automatically on every round** by adding this to your plugin config:
   ```yaml
   on_round_started:
     - 'load:LobbyMap'
   ```

## How This Plugin Handles Coordinates

- Objects spawned **inside a room** store their position and rotation **relative to that room**. That means if a room spawns in a different location or rotation next round, your object stays aligned with it.
- Objects spawned on **Surface (`SzExterior`)** store **world coordinates**.
- If you set `index: -1` on an object in a map YAML file, MER spawns a copy of that object in **every matching room** (for example, every `LightContainment_Straight_LczHallway`). Setting a specific index (`0`, `1`, `2`, …) spawns it in only that instance of the room.
