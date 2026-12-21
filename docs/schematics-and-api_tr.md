# Şematikler ve Geliştirici API'si

## Şematik Klasör Yapısı

Özel şematikleri şu konuma yerleştirin:

```text
<LabAPI Configs>/MER/Schematics/<SchematicName>/
├── <SchematicName>.json              # Zorunlu (Utf8Json formatı)
├── <SchematicName>-Rigidbodies.json  # İsteğe bağlı: Dictionary<int ObjectId, SerializableRigidbody>
└── <AnimatorBundleName>              # İsteğe bağlı: RuntimeAnimatorController içeren Unity AssetBundle
```

> Eğer `<SchematicName>.json` dosyasını yanlışlıkla doğrudan `MER/Schematics/` klasörüne bırakırsanız, MER ilk yükleme sırasında alt klasörü otomatik oluşturur ve dosyayı doğru yere taşır.

## Şematik Blok Türleri (`BlockType`)

| Değer | Ad | Açıklama ve Özel Özellikler |
| :---: | --- | --- |
| `0` | `Empty` | Görünmez ebeveyn/pivot nesnesi (`Scale == 0` ise `Vector3.one` olur). |
| `1` | `Primitive` | `PrimitiveType`, `Color`, `PrimitiveFlags` (yoksa `Scale.x >= 0` durumunda görünür + çarpışmalı), `Static`. |
| `2` | `Light` | `LightType`, `Color`, `Intensity`, `Range`, `ShadowType`, `Shape`, `SpotAngle`, `InnerSpotAngle`, `ShadowStrength` (veya eski `Shadows` bool), `Static`. |
| `3` | `Pickup` | `ItemType`, isteğe bağlı `Chance` (%0–100), `AttachmentsCode`, `Uses` (çoklu kullanım), `Locked` (eşyayı alınamayan ve `Schematic.ButtonInteracted` olayını tetikleyen bir **düğmeye** dönüştürür!). |
| `4` | `Workstation` | İsteğe bağlı `IsInteractable` bool değeri. |
| `5` | `Schematic` | İç içe alt şematik bloğu (alt blokların iki kez spawn edilmesini engeller). |
| `6` | `Teleport` | `Id`, `Targets` (string listesi), `Cooldown` (float). Harita teleportlarıyla aynı ID uzayını paylaşır! |
| `7` | `Locker` | Şematik dolapları için ayrılmış enum değeri (şu an boş fallback olarak oluşur). |
| `8` | `Text` | `Text`, `DisplaySize` (`{ x, y }`, içeride `20` ile çarpılır), `Static`. |
| `9` | `Interactable` | `Shape`, `InteractionDuration`, `IsLocked`. **Animasyon geçiş desteği:** `TargetAnimatorId` ve `AnimationStateName` (isteğe bağlı `AnimationStateName2`) verirseniz, etkileşime geçildiğinde hedef bloğun `Animator` bileşeninde o animasyon oynatılır/değiştirilir! |
| `10` | `Waypoint` | İsteğe bağlı `Priority` (`0–255`, varsayılan `255`). `Scale` değerini `NetworkBoundsSize` olarak kullanır. |

### `Static` Bayrağı Optimizasyonu

`SchematicBlockData` içinde bir bloğun `Properties` alanına `"Static": true` eklemek, MER'in `NetworkServer.Spawn()` **sonrasında** `adminToyBase.NetworkIsStatic = true` uygulamasını sağlar. Bu sayede Mirror, hareketsiz bloklar için her tick konum güncellemesi göndermez. Oyun içinde şu komutla doğrulayabilirsiniz:

```text
mp staticcheck <SchematicName>
```

---

## Geliştirici C# API'si

Diğer LabAPI eklentileri `MER.dll` dosyasını referans alarak kod üzerinden şematik oluşturabilir, animasyon oynatabilir ve olaylara tepki verebilir.

### 1. Nesne Oluşturma (`MER.Features.ObjectSpawner`)

```csharp
using MER.Features;
using MER.Features.Objects;
using MER.Features.Serializable;
using UnityEngine;

// Güvenli şematik oluşturma
if (ObjectSpawner.TrySpawnSchematic("MyCustomBossArena", new Vector3(0, 100, 0), Quaternion.Euler(0, 90, 0), Vector3.one, out SchematicObject schematic))
{
    // Daha sonra yok etmek için
    schematic.Destroy();
}

// Veya doğrudan oluşturma
SchematicObject spawned = ObjectSpawner.SpawnSchematic("MyProp", position, eulerAngles);

// Primitive oluşturma
AdminToys.PrimitiveObjectToy cube = ObjectSpawner.SpawnPrimitive(new SerializablePrimitive
{
    PrimitiveType = AdminToys.PrimitiveToyType.Cube,
    Color = "#00FFAA",
    Position = new Vector3(0, 102, 0),
    Scale = new Vector3(2, 2, 2)
});
```

### 2. Harita Yönetimi (`MER.Features.MapUtils`)

```csharp
using MER.Features;

MapUtils.LoadMap("EventArena");
MapUtils.UnloadMap("EventArena");
MapUtils.SaveMap("MyTempMap");

if (MapUtils.TryGetSchematicDataByName("MyProp", out var data))
{
    // data.Blocks listesini incele
}
```

### 3. Animasyon Oynatma (`MER.Features.AnimationController`)

```csharp
using MER.Features;
using MER.Features.Objects;

AnimationController anim = schematic.AnimationController; // veya AnimationController.Get(schematic)
anim.Play("OpenDoor");                  // 0. indeksli animatörde durumu oynatır
anim.Play("OpenDoor", "DoorAnimator");  // GameObject adına göre oynatır
anim.Play("IsOpen", true);              // 0. indeksli animatörde bool parametresini ayarlar
anim.Stop();                            // 0. indeksli animatörde oynatmayı durdurur
```

### 4. Şematik Olaylarına Abone Olma (`MER.Events.Handlers.Schematic`)

| Olay | EventArgs Özellikleri | Notlar |
| --- | --- | --- |
| `SchematicSpawning` | `Data`, `Name`, `IsAllowed` | Spawn işleminden **önce** tetiklenir. İptal etmek için `ev.IsAllowed = false` yapın veya `ev.Data` değiştirin. |
| `SchematicSpawned` | `Schematic`, `Name` | Tüm bloklar, rigidbody'ler ve animatörler kurulduktan sonra tetiklenir. |
| `ButtonInteracted` | `Pickup`, `Player`, `Schematic` | Bir oyuncu `Locked` özellikli bir şematik `Pickup` bloğuyla etkileşime girdiğinde tetiklenir. |
| `SchematicDestroyed` | `Schematic`, `Name` | `SchematicObject.OnDestroy()` içinde tetiklenir. |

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
    ev.Player.SendHint($"{ev.Schematic.Name} üzerindeki bir düğmeye bastınız!");
}

private void OnSchematicDestroyed(SchematicDestroyedEventArgs ev)
{
    LabApi.Features.Console.Logger.Info($"Destroyed schematic: {ev.Name}");
}
```
