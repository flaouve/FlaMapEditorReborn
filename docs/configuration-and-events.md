# Configuration and Event Actions

The plugin configuration class is `MER.Configs.Config` (serialized in YAML with snake_case keys).

## General Settings

| YAML Key | Type | Default | Description |
| --- | --- | :---: | --- |
| `enable_file_system_watcher` | `bool` | `false` | Watches `MER/Maps/*.yml` for edits. Whenever you save changes to a **currently loaded** map YAML file on disk, MER automatically reloads it in-game so you don't have to run `mp load` manually. |
| `debug` | `bool` | `false` | Enables debug log output in the console (including detailed Interactable animator trigger logs). |
| `auto_select` | `bool` | `true` | Automatically selects an object right after you spawn it with the Tool Gun or `mp create`. |

## Actions on Events

You can automatically load/unload maps or execute console/Remote Admin commands when specific in-game events fire.

### Available Event Hooks

| YAML Key | When It Fires |
| --- | --- |
| `on_waiting_for_players` | When the server enters Waiting for Players (delayed by `0.1s` after prefabs register) |
| `on_round_started` | When a round starts |
| `on_lcz_decontamination_started` | When Light Containment Zone decontamination begins |
| `on_warhead_started` | When the Alpha Warhead detonation sequence starts |
| `on_warhead_stopped` | When the Alpha Warhead detonation sequence is canceled |
| `on_warhead_detonated` | When the Alpha Warhead detonates |

### Action Syntax

Every entry in an event list has the format:

```text
<action>:<argument>
```

| Action | Alias | What It Does |
| --- | --- | --- |
| `load` | `l` | Loads one or more maps from `MER/Maps/`. Reloads a map if it's already loaded. |
| `unload` | `unl` | Unloads one or more currently loaded maps. Does nothing if not loaded. |
| `console` | `cs` | Runs a server console command. Prefix **Remote Admin** commands with `/`. |

### Map Pattern Matching (for `load` and `unload`)

- **Single map:** `load:CoolMap`
- **Multiple maps (comma `,`):** `load:LczMap,HczMap,EzMap` — runs **every** comma-separated group.
- **Random choice (`||`):** `load:VariantA||VariantB||VariantC` — picks **one** option at random (equal chances; repeat a name to weight it higher).
- **Combined groups + random:** `load:LczA||LczB,HczMap` — loads `HczMap` **and** either `LczA` or `LczB`.
- **Wildcards (`*` and `?`):**
  - `load:*` — loads all saved maps in `MER/Maps/`.
  - `unload:*` — unloads all loaded maps (including `Untitled`).
  - `load:Event_?` — matches `Event_1`, `Event_A`, etc.

### Complete Example Config

```yaml
enable_file_system_watcher: true
debug: false
auto_select: true

on_waiting_for_players:
  - 'load:LobbyDecor'

on_round_started:
  - 'unload:LobbyDecor'
  - 'load:LczA||LczB,HczMain,EzProps'
  - 'console:/bc 8 Welcome! Custom map variant loaded.'

on_lcz_decontamination_started:
  - 'unload:Lcz*'

on_warhead_started:
  - 'load:WarheadAlarmLights'
  - 'console:/bc 5 Evacuation lights activated!'

on_warhead_stopped:
  - 'unload:WarheadAlarmLights'

on_warhead_detonated:
  - 'unload:*'
  - 'load:AftermathSurface'
```
