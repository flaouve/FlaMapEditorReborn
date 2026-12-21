# Tool Gun Rehberi

**Tool Gun**, koordinat yazmadan doğrudan oyun içinde harita nesneleri oluşturmanızı, seçmenizi ve silmenizi sağlar.

## Tool Gun Alma veya Kaldırma

Remote Admin üzerinden çalıştırın:

```text
mp tg
```

- Envanterinizde Tool Gun yoksa özel ayarlanmış bir **COM-18** alırsınız (fener ve özel eklentilerle, şarjörde 0 mermi + yedekte 1 adet 9x19 mermi; böylece ateş etmek güvenli bir şekilde dry-fire olayını tetikler).
- `mp tg` komutunu tekrar çalıştırmak Tool Gun'ı envanterinizden kaldırır.
- Envanteriniz doluysa komut başarısız olur.

## Tool Gun Modları

Aktif mod, silahın **feneri** ve **nişan alma (ADS / sağ tık)** durumuna bağlıdır:

| Mod | Fener | ADS (Sağ Tık) | HUD Rengi | Ateş Etmenin Etkisi |
| --- | :---: | :---: | --- | --- |
| **CREATE** | AÇIK | KAPALI | Yeşil | Seçili nesne türünü (veya şematiği) baktığınız yere oluşturur |
| **DELETE** | KAPALI | KAPALI | Kırmızı | Baktığınız MapEditor nesnesini (veya indicator'ı) siler |
| **SELECT** | AÇIK | AÇIK | Sarı | Baktığınız MapEditor nesnesini (veya indicator'ı) seçer |

## Kontroller

| Eylem | Tuş (Varsayılan) | Etki |
| --- | --- | --- |
| Eylemi tetikle (Oluştur / Sil / Seç) | Sol Tık (Dry-fire) | Aktif modu nişangahınızdaki hedefte çalıştırır (100m mesafeye kadar) |
| Sonraki nesne türü | Eşya bırakma tuşu (`G`) | `ToolGunObjectType` listesinde ileri gider (başa sarar) |
| Önceki nesne türü | Şarjör değiştirme tuşu (`R`) | `ToolGunObjectType` listesinde geri gider (sona sarar) |
| Create / Delete geçişi | Fener tuşu (`F`) | Feneri açıp kapatır |
| Select modu | Sağ Tık basılı tut (fener AÇIKKEN) | SELECT moduna geçer |

> **İpucu:** Tool Gun'ı bırakmaya veya şarjörünü değiştirmeye çalışmak onu **asla** gerçekten bırakmaz veya doldurmaz — bu tuşlar nesne türleri arasında geçiş yapmak için yakalanır.

## Tool Gun ile Özel Şematik Oluşturma

1. Tool Gun aldığınızda MER yalnızca Tool Gun taşıyan oyunculara **MapEditorReborn** adlı bir **Server-Specific Settings** grubu gönderir.
2. SCP:SL içinde **Ayarlar → Server-Specific** menüsünü açın.
3. **Schematic Name** açılır menüsünden istediğiniz şematiği seçin.
4. HUD'da seçili şematik adı görünene kadar Tool Gun nesne türünü değiştirin (`SCHEMATIC`).
5. Bir yüzeye nişan alın ve sol tıklayarak oluşturun.

## Ekrandaki HUD'ı Okuma

Elinizde Tool Gun varken **veya** bir nesne seçiliyken MER her `0.1` saniyede bir hint HUD'ınızı günceller ve şunları gösterir:

- **Seçili nesne bilgisi** (bir nesne seçiliyse): `MapName`, `ID` ve YAML'a serileştirilen tüm özelliklerin güncel değerleri.
- **Mevcut mod** (`CREATE`, `DELETE` veya `SELECT`) ve nesne türü / hedef adı.
- **Bulunduğunuz dünya koordinatları** (`(x, y, z)`).
- **Bulunduğunuz odanın string ID'si** (örn. `LightContainment_Straight_LczHallway`). Aynı Zone/Shape/Name'e sahip birden fazla oda varsa `(indeks) (toplam)` bilgisini de gösterir.

## Örnek Oyun İçi İş Akışı

1. Tool Gun almak için `mp tg` çalıştırın.
2. Görünmez nesnelerin (ışıklar, spawnpoint'ler, teleportlar, yazılar, etkileşimliler) görünür ve tıklanabilir olması için `mp indicators` çalıştırın.
3. Feneri **AÇIN**, nişan almayın (**CREATE** modu), `PRIMITIVE` görene kadar `G`/`R` tuşlarına basın ve bir duvara ateş ederek oluşturun.
4. `AutoSelect` açıksa nesne zaten seçilmiştir. Şimdi komutlarla ince ayar yapın:
   ```text
   mp mod color #FF5500
   mp scl set 2 2 0.2
   mp pos add 0 0.5 0
   ```
5. Hatalı bir nesneyi silmek için feneri **KAPATIN** (**DELETE** modu), nesneye (veya indicator'ına) nişan alın ve ateş edin.
6. İşiniz bittiğinde haritanızı kaydedin:
   ```text
   mp save MyNewMap
   ```
