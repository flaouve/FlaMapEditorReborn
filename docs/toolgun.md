# Tool Gun Guide

The **Tool Gun** lets you spawn, select, and delete map objects directly in-game without typing coordinates.

## Getting or Removing the Tool Gun

Run in Remote Admin:

```text
mp tg
```

- If you don't have a Tool Gun, you receive a modified **COM-18** (with flashlight and specific attachments, 0 ammo in magazine + 1 reserve 9x19 bullet so shooting triggers a dry-fire event safely).
- Running `mp tg` again removes it from your inventory.
- If your inventory is full, the command fails.

## Tool Gun Modes

Your current mode depends on the weapon's **flashlight** and **ADS (aim down sights / right-click)**:

| Mode | Flashlight | ADS (Right-Click) | HUD Color | What Firing Does |
| --- | :---: | :---: | --- | --- |
| **CREATE** | ON | OFF | Green | Spawns the selected object type (or schematic) where you look |
| **DELETE** | OFF | OFF | Red | Deletes the MapEditor object (or indicator) you look at |
| **SELECT** | ON | ON | Yellow | Selects the MapEditor object (or indicator) you look at |

## Controls

| Action | Key (Default) | Effect |
| --- | --- | --- |
| Trigger action (Create / Delete / Select) | Left-Click (Dry-fire) | Runs the active mode on your crosshair target (up to 100m away) |
| Next object type | Drop item key (`G`) | Cycles forward through `ToolGunObjectType` (wraps around) |
| Previous object type | Reload key (`R`) | Cycles backward through `ToolGunObjectType` (wraps around) |
| Toggle Create / Delete | Flashlight key (`F`) | Switches flashlight on/off |
| Select mode | Hold Right-Click (with flashlight ON) | Enters SELECT mode |

> **Tip:** Dropping or reloading the Tool Gun will **never** actually drop it or reload it — those actions are intercepted to cycle the object type.

## Spawning Custom Schematics with the Tool Gun

1. When you receive a Tool Gun, MER sends a **Server-Specific Settings** group named **MapEditorReborn** only to players holding a Tool Gun.
2. Open **Settings → Server-Specific** in SCP:SL.
3. Choose the desired schematic in the **Schematic Name** dropdown.
4. Cycle the Tool Gun object type until the HUD shows `SCHEMATIC` (it will display the selected schematic name in yellow).
5. Point at a surface and left-click to spawn it.

## Reading the On-Screen HUD

While you hold a Tool Gun **or** have an object selected, MER updates your hint HUD every `0.1s` showing:

- **Selected object info** (when an object is selected): `MapName`, `ID`, and all YAML-serialized properties with their current values.
- **Current mode** (`CREATE`, `DELETE`, or `SELECT`) and the object type / target name.
- **Your current world coordinates** (`(x, y, z)`).
- **Your current room string ID** (e.g., `LightContainment_Straight_LczHallway`). If multiple rooms share the same Zone/Shape/Name, it also shows `(index) (count)`.

## Example In-Game Workflow

1. Run `mp tg` to get the Tool Gun.
2. Run `mp indicators` so invisible objects (lights, spawnpoints, teleports, texts, interactables) are visible and clickable.
3. Turn flashlight **ON**, don't aim (**CREATE** mode), press `G`/`R` until you see `PRIMITIVE`, and shoot a wall to spawn it.
4. If `AutoSelect` is enabled, it's already selected. Now fine-tune it with commands:
   ```text
   mp mod color #FF5500
   mp scl set 2 2 0.2
   mp pos add 0 0.5 0
   ```
5. To remove a mistake, turn flashlight **OFF** (**DELETE** mode), aim at the object (or its indicator), and shoot.
6. When done, save your map:
   ```text
   mp save MyNewMap
   ```
