# Yapılandırma ve Olay Eylemleri

Eklenti yapılandırma sınıfı `MER.Configs.Config` şeklindedir (YAML dosyasında `snake_case` anahtarlarla serileştirilir).

## Genel Ayarlar

| YAML Anahtarı | Tür | Varsayılan | Açıklama |
| --- | --- | :---: | --- |
| `enable_file_system_watcher` | `bool` | `false` | `MER/Maps/*.yml` dosyalarını izler. **Şu anda yüklü olan** bir harita YAML dosyasını diskte düzenleyip kaydettiğinizde, MER `mp load` yazmanıza gerek kalmadan haritayı oyun içinde otomatik olarak yeniden yükler. |
| `debug` | `bool` | `false` | Konsolda debug loglarını açar (Interactable animatör tetikleme ayrıntıları dahil). |
| `auto_select` | `bool` | `true` | Tool Gun veya `mp create` ile bir nesne oluşturduğunuzda onu otomatik olarak seçer. |

## Olaylarda Eylemler (Actions on Events)

Belirli oyun içi olaylar gerçekleştiğinde otomatik olarak harita yükleyebilir/kaldırabilir veya konsol/Remote Admin komutları çalıştırabilirsiniz.

### Kullanılabilir Olaylar

| YAML Anahtarı | Ne Zaman Tetiklenir |
| --- | --- |
| `on_waiting_for_players` | Sunucu Waiting for Players durumuna geçtiğinde (prefab kaydından `0.1s` sonra) |
| `on_round_started` | Tur başladığında |
| `on_lcz_decontamination_started` | Light Containment Zone dekontaminasyonu başladığında |
| `on_warhead_started` | Alpha Warhead patlama süreci başladığında |
| `on_warhead_stopped` | Alpha Warhead patlama süreci iptal edildiğinde |
| `on_warhead_detonated` | Alpha Warhead patladığında |

### Eylem Sözdizimi

Olay listesindeki her satır şu formattadır:

```text
<eylem>:<argüman>
```

| Eylem | Takma Ad | Ne Yapar |
| --- | --- | --- |
| `load` | `l` | `MER/Maps/` klasöründen bir veya daha fazla harita yükler. Zaten yüklüyse yeniler. |
| `unload` | `unl` | Yüklü bir veya daha fazla haritayı kaldırır. Yüklü değilse hiçbir şey yapmaz. |
| `console` | `cs` | Sunucu konsol komutu çalıştırır. **Remote Admin** komutlarının başına `/` ekleyin. |

### Harita Desen Eşleştirme (`load` ve `unload` için)

- **Tek harita:** `load:CoolMap`
- **Birden fazla harita (virgül `,`):** `load:LczMap,HczMap,EzMap` — virgülle ayrılmış **her** grubu çalıştırır.
- **Rastgele seçim (`||`):** `load:VariantA||VariantB||VariantC` — listeden **bir** tanesini rastgele seçer (şanslar eşittir; bir adı birden çok kez yazarak şansını artırabilirsiniz).
- **Grup + rastgele birleşimi:** `load:LczA||LczB,HczMap` — `HczMap` haritasını **ve** `LczA` ya da `LczB`'den birini yükler.
- **Joker karakterler (`*` ve `?`):**
  - `load:*` — `MER/Maps/` içindeki tüm kayıtlı haritaları yükler.
  - `unload:*` — tüm yüklü haritaları kaldırır (`Untitled` dahil).
  - `load:Event_?` — `Event_1`, `Event_A` vb. dosyaları eşleştirir.

### Örnek Tam Yapılandırma

```yaml
enable_file_system_watcher: true
debug: false
auto_select: true

on_waiting_for_players:
  - 'load:LobbyDecor'

on_round_started:
  - 'unload:LobbyDecor'
  - 'load:LczA||LczB,HczMain,EzProps'
  - 'console:/bc 8 Hos geldiniz! Ozel harita yuklendi.'

on_lcz_decontamination_started:
  - 'unload:Lcz*'

on_warhead_started:
  - 'load:WarheadAlarmLights'
  - 'console:/bc 5 Tahliye isiklari aktif!'

on_warhead_stopped:
  - 'unload:WarheadAlarmLights'

on_warhead_detonated:
  - 'unload:*'
  - 'load:AftermathSurface'
```
