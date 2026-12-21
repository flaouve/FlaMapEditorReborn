# Komut Referansı

Tüm komutlar **Remote Admin** ana komutu üzerinden çalışır:

- Ana komut: `mapeditor`
- Takma adlar (Aliases): `mer`, `mp`

Aşağıdaki örneklerde kısalık için `mp` kullanılmıştır (istediğiniz zaman `mer` veya `mapeditor` ile değiştirebilirsiniz).

Her komut `mpr.<komut>` formatında bir yetki kontrol eder. `position`, `rotation` ve `scale` alt komutlarının (`set`, `add`, `bring`, `grab`) tamamı kendi ana yetkisini (`mpr.position`, `mpr.rotation`, `mpr.scale`) kontrol eder.

`mp` komutunu argümansız çalıştırmak, kullanmaya yetkiniz olan tüm alt komutları listeler.

---

## Harita Yönetimi Komutları

### `mp load <mapName>`
- **Takma adlar:** `l`
- **Yetki:** `mpr.load`
- **Ne yapar:** `MER/Maps/<mapName>.yml` dosyasını oyuna yükler. Harita zaten yüklüyse kaldırır ve dosyadaki güncel içerikle yeniden yükler.

```text
mp load CoolMap
mp l Arena
```

### `mp save <mapName>`
- **Takma adlar:** `s`
- **Yetki:** `mpr.save`
- **Ne yapar:** Geçici `Untitled` haritasındaki tüm nesneleri `<mapName>` haritasıyla birleştirir (harita zaten yüklü olsun, diskte bulunsun ya da sıfırdan oluşturuluyor olsun), `MER/Maps/<mapName>.yml` dosyasına yazar, `Untitled` haritasını temizler ve `<mapName>` haritasını yeniden yükler.
- **Not:** `Untitled` adı dahili kullanım için ayrılmıştır; bu adla kayıt yapılamaz.

```text
mp save CoolMap
mp s LobbyDecoration
```

### `mp unload [mapName]`
- **Takma adlar:** `unl`
- **Yetki:** `mpr.unload`
- **Ne yapar:** Belirtilen yüklü haritayı kaldırır ve oluşturduğu tüm nesneleri yok eder. `<mapName>` vermezseniz **yüklü olan tüm haritaları** kaldırır.

```text
mp unload CoolMap    # Sadece CoolMap haritasını kaldırır
mp unload            # Yüklü TÜM haritaları kaldırır
```

### `mp list`
- **Takma adlar:** `li`, `ls`
- **Yetki:** `mpr.list`
- **Ne yapar:** Kayıtlı ve yüklü tüm haritaları durumlarıyla listeler:
  - `(loaded, saved)` — yeşil
  - `(loaded, not saved)` — kırmızı (kaydedilmemiş değişiklik var / `IsDirty = true`)
  - `(unloaded)` — gri
  Ayrıca `MER/Schematics/` altında bulunan tüm kullanılabilir şematik adlarını da listeler.

```text
mp list
mp ls
```

### `mp merge <outputMapName> <inputMap1> <inputMap2> [inputMap3 ...]`
- **Takma adlar:** yok
- **Yetki:** `mpr.merge`
- **Ne yapar:** İki veya daha fazla mevcut harita YAML dosyasını birleştirerek yeni bir `<outputMapName>.yml` dosyası olarak kaydeder. Çıktı harita adı path traversal (dizin dışına çıkma) saldırılarına karşı doğrulanır.

```text
mp merge FullFacility LczProps HczProps EzProps
```

---

## Tool Gun ve Nesne Yaşam Döngüsü Komutları

### `mp toolgun`
- **Takma adlar:** `tg`
- **Yetki:** `mpr.toolgun`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Ne yapar:** Envanterinizde Tool Gun (özel ayarlanmış bir COM-18) yoksa verir; zaten varsa kaldırır. Envanteriniz doluysa başarısız olur.

```text
mp tg
```

### `mp create [objectTypeOrSchematicName] [posX posY posZ]`
- **Takma adlar:** `cr`, `spawn`
- **Yetki:** `mpr.create`
- **Ne yapar:**
  - **Argümansız**: tüm yerleşik `ToolGunObjectType` türlerinin listesini ve sayısal ID'lerini yazdırır.
  - **1 argümanla**: belirtilen yerleşik nesne türünü (büyük/küçük harf duyarsız) veya özel şematiği (dosya adıyla) baktığınız noktada oluşturur (`Default`, `Door`, `CCTV` katmanlarında 100m raycast).
  - **4 argümanla**: nesneyi tam dünya koordinatlarında `(posX, posY, posZ)` oluşturur.
  - Yapılandırmada `AutoSelect: true` ise yeni oluşturulan nesneyi otomatik olarak seçer.

```text
mp create                            # Tüm oluşturulabilir nesne türlerini listeler
mp create Primitive                  # Baktığınız yere bir Primitive oluşturur
mp create Door 10.5 100.0 -5.2       # Belirtilen koordinatlara bir Door oluşturur
mp spawn MyCustomHouse               # Baktığınız yere "MyCustomHouse" şematiğini oluşturur
mp cr Light 0 102 0                  # (0, 102, 0) noktasına bir Light oluşturur
```

### `mp select [id]`
- **Takma adlar:** `sel`, `choose`
- **Yetki:** `mpr.select`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Ne yapar:**
  - **ID ile**: belirtilen ID'ye sahip yüklü `MapEditorObject` nesnesini seçer.
  - **Argümansız**: baktığınız nesneyi raycast ile seçer (göstergeler / indicator nesneleri üzerinden de çalışır). Bir nesne seçiliyken boşluğa bakarak çalıştırırsanız seçimi kaldırır.

```text
mp select                 # Baktığınız nesneyi seçer (veya seçimi kaldırır)
mp sel a1b2c3d4           # 8 karakterlik ID ile nesne seçer
```

### `mp delete [id]`
- **Takma adlar:** `del`, `remove`, `rm`
- **Yetki:** `mpr.delete`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Ne yapar:** Verilen ID'ye sahip nesneyi siler; ID verilmezse baktığınız nesneyi siler.

```text
mp delete                 # Baktığınız nesneyi siler
mp rm a1b2c3d4            # ID ile nesne siler
```

---

## Seçili Nesneyi Düzenleme

Bu komutları kullanmadan önce `mp select`, `mp create` (`AutoSelect: true` ile) veya Tool Gun'ın Seçme (Select) modu ile bir nesne seçin.

### `mp modify [propertyName] [value...]`
- **Takma adlar:** `mod`
- **Yetki:** `mpr.modify`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Ne yapar:**
  - **Argümansız**: nesnenin `MapName`, `ID` ve tüm düzenlenebilir özelliklerini güncel değerleriyle listeler.
  - **Özel `map` özelliği**: nesneyi başka bir haritaya taşır (harita henüz yoksa bellekte oluşturur, iki haritayı da yeniler). `Untitled` haritasına taşınamaz.
  - **Özel `id` özelliği**: nesnenin ID'sini değiştirir (yeni ID başka bir nesnede kullanılıyorsa başarısız olur).
  - **Diğer özellikler**: adında `<propertyName>` geçen **ilk** düzenlenebilir özelliği bulur (büyük/küçük harf duyarsız).
    - **String (metin)**: kalan tüm argümanları boşlukla birleştirir; böylece çok kelimeli metinler doğrudan yazılabilir.
    - **Koleksiyonlar** (`Roles` veya `Targets` gibi listeler): `add`/`a` veya `remove`/`rm` sonrasında bir veya daha fazla değer alır.
    - **Enum'lar**: metin adı veya sayısal değer kabul eder (flag'ler için sayıları toplayabilirsiniz). Geçersiz değer girer veya enum değerini boş bırakırsanız tüm geçerli seçenekleri ve sayısal karşılıklarını listeler.
    - **Sayılar/Mantıksal/Vektörler**: `TypeDescriptor` ile ayrıştırılır.

```text
# Seçili nesnenin tüm özelliklerini incele
mp mod

# Bir Primitive nesnesinin rengini ve şeklini değiştir
mp mod color #00AAFF
mp mod primitivetype Sphere

# Bir Light nesnesinin parlaklığını ve menzilini değiştir
mp mod intensity 5.5
mp mod range 12

# Bir Text nesnesinin metnini değiştir (çok kelimeli metinler otomatik birleşir)
mp mod text Lobiye Hoş Geldiniz!

# Bir PlayerSpawnpoint'in Roles listesini düzenle
mp mod roles add ClassD Scientist
mp mod roles remove Scientist

# Bir Teleport'un Targets listesini düzenle
mp mod targets a target_tp_id
mp mod targets rm old_tp_id

# Bir özellik için geçerli enum değerlerini göster
mp mod doortype invalid

# Nesneyi başka bir haritaya taşı
mp mod map LobbyMap

# Nesnenin ID'sini değiştir (Teleport ve Door anahtarları için kullanışlıdır)
mp mod id lobby_tp_1
```

### `mp position`
- **Takma adlar:** `pos`
- **Yetki:** `mpr.position`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Alt komutlar:**
  - `mp pos set <x> <y> <z>` — nesnenin odaya göreli konumunu doğrudan ayarlar.
  - `mp pos add <x> <y> <z>` — nesnenin mevcut konumuna `<x> <y> <z>` ekler.
  - `mp pos bring` — nesneyi sizin bulunduğunuz konuma getirir (odanın yerel koordinatlarına dönüştürülerek).
  - `mp pos grab` — "tutma modunu" açıp kapatır: nesne mevcut mesafesinde kameranızın önünde durur ve her 0.1 saniyede bir takip eder. Bırakmak ve yeni konumu kaydetmek için `mp pos grab` komutunu tekrar çalıştırın. (Kapılar taşınırken ağ üzerinden yeniden spawn edilir.)

```text
mp pos set 0 2.5 -1
mp pos add 0 0.5 0
mp pos bring
mp pos grab          # Taşımayı başlat
mp pos grab          # Taşımayı bitir ve konumu sabitle
```

### `mp rotation`
- **Takma adlar:** `rot`
- **Yetki:** `mpr.rotation`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Alt komutlar:**
  - `mp rot set <x> <y> <z>` — derece cinsinden Euler dönüşünü ayarlar.
  - `mp rot add <x> <y> <z>` — mevcut Euler dönüşüne ekler.

```text
mp rot set 0 180 0
mp rot add 0 15 0
```

### `mp scale`
- **Takma adlar:** `scl`
- **Yetki:** `mpr.scale`
- **Sadece oyuncu:** Sunucu konsolundan çalıştırılamaz.
- **Alt komutlar:**
  - `mp scl set <x> <y> <z>` — yerel ölçeği (scale) ayarlar.
  - `mp scl add <x> <y> <z>` — mevcut yerel ölçeğe ekler.

```text
mp scl set 3 0.2 3
mp scl add 0.5 0.5 0.5
```

---

## Yardımcı Komutlar

### `mp indicators`
- **Takma adlar:** `i`, `si`
- **Yetki:** `mpr.indicators`
- **Ne yapar:** Normalde görünmez olan nesneler için yardımcı göstergeleri (indicators) açıp kapatır:
  - Lights (renkli küçük küre)
  - Interactables (`ColliderShape` ve `Scale` ile eşleşen sarı şekil)
  - Item spawnpoints (küçük yeşil küp)
  - Player spawnpoints (`Roles` rengine göre renklendirilmiş silindir + yön oku)
  - Teleports (camgöbeği/beyaz küp + yön oku — şematiklerin içindeki teleportlar dahil!)
  - Texts (küçük beyaz küp)
  - Waypoints (sınır yardımcısı)

```text
mp indicators     # Kapalıysa göstergeleri açar, açıksa kapatır
mp i
```

### `mp staticcheck [schematicName]`
- **Takma adlar:** `sc`, `statcheck`
- **Yetki:** `mpr.staticcheck`
- **Ne yapar:** Yüklü `SchematicObject` örneklerini inceleyerek kaç `AdminToyBase` bloğunun `NetworkIsStatic = true` ve kaçının `false` olduğunu raporlar. Statik şematik bloklarının gereksiz ağ güncellemesi göndermediğini doğrulamak için kullanılır.

```text
mp staticcheck
mp sc MyBigMap
```

### `mp version`
- **Takma adlar:** `ver`, `v`
- **Yetki:** `mpr.version`
- **Ne yapar:** Kurulu MER eklentisinin sürümünü gösterir.

```text
mp version
mp v
```
