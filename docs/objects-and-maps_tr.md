# Nesneler ve Harita Dosyaları Rehberi

Haritalar `MER/Maps/<HaritaAdi>.yml` konumunda YAML dosyaları olarak saklanır. MER, **alt çizgili adlandırma** (`snake_case`) kullanan `YamlDotNet` ve `Vector3` değerlerini `(x, y, z)` formatında (kayıt sırasında 3 ondalık basamakla) yazan özel bir `VectorConverter` kullanır.

## Ortak Özellikler (Tüm Nesneler)

Her nesne `SerializableObject` sınıfından miras alır:

| Özellik (YAML) | Tür | Varsayılan | Açıklama |
| --- | --- | --- | --- |
| `position` | `Vector3` | `(0.000, 0.000, 0.000)` | `room` konumuna göreli pozisyon (`SzExterior` için dünya koordinatı) |
| `rotation` | `Vector3` | `(0.000, 0.000, 0.000)` | Derece cinsinden Euler dönüşü (`room`'a göreli, `SzExterior` için dünya) |
| `scale` | `Vector3` | `(1.000, 1.000, 1.000)` | Yerel ölçek (`Light` ve `PlayerSpawnpoint` YAML'da `scale` kullanmaz) |
| `room` | `string` | `Unknown` | Format: `<FacilityZone>_<RoomShape>_<RoomName>` (örn. `LightContainment_Straight_LczHallway`). 3 parçalı olmayan değerler `SzExterior` olarak kabul edilir. |
| `index` | `int` | `-1` | `-1` değeri nesneyi eşleşen **her** odada oluşturur. `0`, `1`, `2`, … yalnızca o indeksli odada oluşturur. |

## Renk Formatları

`color` kabul edilen her yerde (`Primitive`, `Light`, şematik blokları):

- **HTML / Hex:** `#FF0000`, `#00FF0080`, `red`, `white`, `cyan`
- **`#` olmayan 8 karakterli hex:** `FF00AAFF` (başına otomatik `#` eklenir)
- **`R:G:B:A` formatı:** `255:128:0:1` (RGB `0–255`, Alpha `0.0–1.0`)
- Geçersiz renkler parlak magenta rengine düşer (`Primitive` için `Color.magenta * 3`, `Light` için `Color.magenta`).

---

## Tüm 15 Oluşturulabilir Nesne Türü

### 1. `Primitive` (`primitives`)
Bir Unity `PrimitiveObjectToy` oluşturur (Cube, Sphere, Capsule, Cylinder, Plane, Quad).

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `primitive_type` | `Cube` | `PrimitiveToyType` enum değeri |
| `color` | `#FF0000` | Materyal rengi |
| `primitive_flags` | `3` | Bit bayrakları (`Visible = 1`, `Collidable = 2`, yani `3` = görünür + çarpışmalı) |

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
Bir `LightSourceToy` ışık kaynağı oluşturur.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `color` | `white` | Işık rengi |
| `intensity` | `1` | Parlaklık |
| `range` | `1` | Menzil / yarıçap |
| `shadows` | `Hard` | `LightShadows` (`None`, `Hard`, `Soft`) |
| `strength` | `0` | Gölge yoğunluğu (`0` – `1`) |
| `light_type` | `Point` | `LightType` (`Spot`, `Directional`, `Point`) |
| `shape` | `Cone` | `LightShape` (`Cone`, `Pyramid`, `Box`) |
| `spot_angle` | `30` | Dış spot konisi açısı |
| `inner_spot_angle` | `0` | İç spot konisi açısı |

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
Yeni bir kapı oluşturur **veya** anahtar (key) mevcut bir oyun kapısının adıyla eşleşiyorsa (`Door.Get(key)`) o kapıyı düzenler.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `door_type` | `Lcz` | `Lcz` (`0`), `Hcz` (`1`), `Ez` (`2`), `Bulkdoor` (`3`), `Gate` (`4`) |
| `is_open` | `false` | Başlangıç açık/kapalı durumu |
| `is_locked` | `false` | `DoorLockReason.SpecialDoorFeature` ile kilitler |
| `required_permissions` | `None` | `DoorPermissionFlags` bitmask |
| `require_all` | `true` | `true` = tüm yetkiler gerekli, `false` = herhangi biri yeterli |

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
Silah eklenti istasyonu (Workstation) oluşturur.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `is_interactable` | `true` | `true` = durum `0` (kullanılabilir), `false` = durum `4` (devre dışı/dekor) |

### 5. `ItemSpawnpoint` (`item_spawnpoints`)
Bir konumda bir veya birden fazla eşya oluşturur; çoklu kullanım (multi-use) desteği vardır!

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `item_type` | `Lantern` | `ItemType` enum değeri |
| `weight` | `-1` | Özel eşya ağırlığı (`-1` varsayılanı korur) |
| `attachments_code` | `"-1"` | Silah eklenti kodu (`-1` veya geçersizse rastgele eklenti verir) |
| `number_of_items` | `1` | Kaç adet eşya oluşturulacağı |
| `number_of_uses` | `1` | Eşyanın kaybolmadan önce kaç kez alınabileceği (hem eşyalar hem mermiler için çalışır!) |
| `use_gravity` | `true` | `false` yapılırsa eşya kinematik olur (havada asılı kalır) |
| `can_be_picked_up` | `true` | `false` yapılırsa dekor olarak kilitlenir, alınamaz |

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
`roles` listesinde bulunan rollerle doğan oyuncuların başlangıç konumunu ve bakış açısını değiştirir. Bir rol için birden fazla spawnpoint varsa rastgele biri seçilir.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `roles` | `[]` | `RoleTypeId` listesi (örn. `ClassD`, `Scientist`, `Scp173`) |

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
Çarpışmalı bir `CapybaraToy` oluşturur. Sadece ortak özellikleri (`position`, `rotation`, `scale`, `room`, `index`) kullanır.

### 8. `Text` (`texts`)
Dünya uzayında bir `TextToy` oluşturur (TextMeshPro zengin metin etiketlerini destekler).

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `text` | `Custom Text` | Gösterilecek metin |
| `display_size` | `TextToy.DefaultDisplaySize` | Görüntü alanı boyutu (`Vector3`) |

### 9. `Interactable` (`interactables`)
Bir `InvisibleInteractableToy` oluşturur (görünmez etkileşim alanı / düğme olarak kullanışlıdır).

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `collider_shape` | `Box` | `Box`, `Sphere` veya `Capsule` |
| `interaction_duration` | `0` | Oyuncunun `E` tuşuna basılı tutma süresi (saniye, `0` = anında) |
| `is_locked` | `false` | `true` olduğunda etkileşimi kapatır |

### 10. `Scp079Camera` (`scp079_cameras`)
Çalışan bir SCP-079 kamerası oluşturur.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `camera_type` | `Lcz` | `Lcz` (`0`), `Hcz` (`1`), `Ez` (`2`), `EzArm` (`3`), `Sz` (`4`) |
| `label` | `CustomCamera` | SCP-079'a gösterilen kamera etiketi |

### 11. `ShootingTarget` (`shooting_targets`)
Bir atış hedefi oluşturur (oyuncuların ayarlarını değiştirememesi için MER hedeflerinde etkileşim menüsü engellenir).

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `target_type` | `ClassD` | `Sport` (`0`), `ClassD` (`1`), `Binary` (`2`) |

### 12. `Schematic` (`schematics`)
`MER/Schematics/<SchematicName>/<SchematicName>.json` konumundan özel bir şematik oluşturur.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `schematic_name` | `None` | Şematiğin klasör/dosya adı |

### 13. `Teleport` (`teleports`)
İçine giren oyuncuyu hedef teleport ID'lerinden rastgele birine ışınlayan görünmez bir tetikleyici kutusu oluşturur. Harita teleportları ve şematik teleportları **tek bir ortak ID uzayını** paylaşır.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `targets` | `[]` | Hedef teleport ID listesi (her kullanımda rastgele biri seçilir) |
| `cooldown` | `5` | Oyuncunun hemen geri ışınlanmaması için hem kaynak hem hedef teleporta uygulanan bekleme süresi (saniye) |

**Hedef öncelik sırası:**
1. Şematik içindeyse: aynı ID'ye sahip **aynı şematikteki** bir teleportu tercih eder.
2. Haritadaysa: aynı ID'ye sahip **aynı harita ve aynı odadaki** bir teleportu tercih eder.
3. Aksi halde bu ID'ye sahip **yüklü herhangi** bir teleportu kullanır.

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
Özel ganimet (loot) ve bölme (chamber) ayarlarıyla herhangi bir SCP:SL dolabı veya SCP pedestal'ı oluşturur.

| Özellik | Varsayılan | Açıklama |
| --- | --- | --- |
| `locker_type` | `PedestalScp500` | `PedestalScp500`, `LargeGun`, `RifleRack`, `Misc`, `Medkit`, `Adrenaline`, `PedestalScp018`, `PedestalScp207`, `PedestalScp244`, `PedestalScp268`, `PedestalScp1853`, `PedestalScp2176`, `PedestalScpScp1576`, `PedestalAntiScp207`, `PedestalScp1344`, `ExperimentalWeapon` |
| `loot` | `[]` | `{ target_item, remaining_uses, min_per_chamber, max_per_chamber, probability_points }` listesi |
| `chambers` | `[]` | `{ acceptable_items, is_open, required_permissions }` listesi |

`locker_type` değiştirildiğinde `loot` ve `chambers` otomatik olarak o dolabın varsayılan oyun ayarlarıyla doldurulur.

### 15. `Waypoint` (`waypoints`)
Bir `WaypointToy` oluşturur (`bounds_size = Scale`, `visualize_bounds = true`). Ağ culling / sınır görselleştirme için kullanılır.

---

## Yerleşik Harmony Yamaları

MER etkinleştirildiğinde otomatik olarak 3 Harmony yaması uygular:

1. **`AlphaWarheadCanBeDetonatedFix`** — Savaş başlığı patladığında bölge/asansör sınırlarına göre patlatma kontrolünü düzeltir.
2. **`ExperimentalWeaponLockerGlobalLimitsPatch`** — MER tarafından oluşturulan `ExperimentalWeapon` dolaplarında `RemainingUses`, `AcceptableItems`, `ProbabilityPoints`, `MinPerChamber` ve `MaxPerChamber` değerlerini doğru uygular.
3. **`PocketDimensionExitDoorPatch`** — SCP-106 cep boyutu çıkış bulucusunun MER kapılarını çıkış kapısı olarak seçmesini engeller.
