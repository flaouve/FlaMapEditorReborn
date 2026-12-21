# MER (LabAPI için MapEditorReborn) Dokümantasyonu

**MER** dokümantasyonuna hoş geldiniz. MER, SCP: Secret Laboratory için geliştirilmiş bir LabAPI eklentisidir; harita nesneleri ve özel Unity şematikleri (schematics) oluşturmanıza, konumlandırmanıza, özelleştirmenize, kaydetmenize ve olaylara bağlı olarak otomatikleştirmenize olanak tanır.

Bu dokümantasyon hem **İngilizce** (`*.md`) hem de **Türkçe** (`*_tr.md`) olarak hazırlanmıştır.

## Dokümantasyon Dizini

| Rehber | English | Türkçe | Öğrenecekleriniz |
| --- | --- | --- | --- |
| Genel Bakış ve Hızlı Başlangıç | [README.md](README.md) | [README_tr.md](README_tr.md) | Klasör yapısı, hızlı iş akışı ve gezinme |
| Komut Referansı | [commands.md](commands.md) | [commands_tr.md](commands_tr.md) | Tüm `mp` / `mer` / `mapeditor` komutları, takma adları, yetkileri ve örnekleri |
| Tool Gun Rehberi | [toolgun.md](toolgun.md) | [toolgun_tr.md](toolgun_tr.md) | Oyun içinde Tool Gun ile nesne oluşturma, seçme ve silme |
| Nesneler ve Harita Dosyaları | [objects-and-maps.md](objects-and-maps.md) | [objects-and-maps_tr.md](objects-and-maps_tr.md) | Tüm 15 nesne türü, YAML yapısı, oda indeksleme, renkler, teleportlar, dolaplar ve yamalar |
| Yapılandırma ve Olay Eylemleri | [configuration-and-events.md](configuration-and-events.md) | [configuration-and-events_tr.md](configuration-and-events_tr.md) | Eklenti ayarları ve tur/savaş başlığı/dekontaminasyon olaylarında otomatik eylemler |
| Şematikler ve Geliştirici API'si | [schematics-and-api.md](schematics-and-api.md) | [schematics-and-api_tr.md](schematics-and-api_tr.md) | Şematik JSON formatı, bloklar, animasyonlar, rigidbody'ler ve eklenti geliştiricileri için C# API'si |

## Sunucudaki Klasör Yapısı

Eklenti başlatıldığında LabAPI'nin `Configs` klasörü altında şu klasörleri oluşturur:

```text
<LabAPI Configs>/MER/
├── Maps/                  # Kaydedilmiş harita YAML dosyaları (örn. CoolMap.yml)
└── Schematics/            # Özel şematikler
    └── MySchematic/
        ├── MySchematic.json
        ├── MySchematic-Rigidbodies.json   # İsteğe bağlı
        └── my_animator_bundle             # İsteğe bağlı AssetBundle
```

## Hızlı Başlangıç: İlk Haritanızı Oluşturma ve Kaydetme

1. **Kendinize Tool Gun verin** (veya doğrudan komutları kullanın):
   ```text
   mp tg
   ```
2. **Baktığınız noktaya bir nesne oluşturun**:
   ```text
   mp create Primitive
   ```
   Varsayılan olarak (`AutoSelect: true`), yeni oluşturulan nesne otomatik olarak seçilir.
3. **Seçili nesneyi taşıyın, döndürün, ölçeklendirin veya özelliklerini değiştirin**:
   ```text
   mp pos add 0 1 0
   mp rot set 0 90 0
   mp scl set 2 2 2
   mp mod color #00FF88
   ```
4. **Çalışmanızı geçici `Untitled` haritasından isimlendirilmiş bir harita dosyasına (`MER/Maps/LobbyMap.yml`) kaydedin**:
   ```text
   mp save LobbyMap
   ```
5. **Her tur başında otomatik yüklenmesini sağlamak için** eklenti yapılandırmasına şunu ekleyin:
   ```yaml
   on_round_started:
     - 'load:LobbyMap'
   ```

## Eklenti Koordinatları Nasıl Yönetir?

- **Bir odanın içinde** oluşturulan nesneler konum ve dönüş değerlerini **o odaya göreli (relative)** olarak saklar. Yani sonraki turda o oda başka bir yerde veya açıda oluşsa bile nesneniz odayla hizalı kalır.
- **Yüzeyde (`SzExterior`)** oluşturulan nesneler **dünya (world) koordinatlarını** saklar.
- Harita YAML dosyasında bir nesnenin `index` değerini `-1` yaparsanız, MER o nesnenin bir kopyasını **eşleşen her odada** oluşturur (örneğin her `LightContainment_Straight_LczHallway`). Belirli bir indeks (`0`, `1`, `2`, …) verirseniz yalnızca o indeksli odada oluşturur.
