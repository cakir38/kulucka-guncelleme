# kulucka-guncelleme

Kuluçka kontrol kartlarının (CKR_KULUCKA / GRAY_INCUBATION) **internetten onaylı güncelleme** kanalları.
Burada yalnızca yazılım dosyaları (`.bin`) ve kanal dosyaları (`manifest.json`) durur; **kaynak kod yok**.

## Kanallar

| Klasör | Kimin | Hangi yazılım |
|---|---|---|
| `CKR_KULUCKA/` | **Mehmet'in deneme kanalı** | CKR yazılımı (2.2.4 ve sonrası). Şu an Telegram'lı 3.2.0'ı gösterir (aşağıya bakın) |
| `CKR_KULUCKA_TLGRM/` | Telegram'lı sürümün kendi kanalı | CKR TLGRM yazılımı (3.2.0 ve sonrası buraya bakar) |
| `CKR_KULUCKA_WEB/` | **Mehmet'in deneme kanalı, web'li hat** | CKR WEB OTO BULMA (3.2.11 ve sonrası; makineler birbirini görür) |
| `CKR_KULUCKA_WEB_TLGRM/` | Web'li hattın Telegram'lısı (deneme) | CKR WEB OTO BULMA TLGRM (3.2.11 ve sonrası) |
| `musteri/GRAY_INCUBATION/` | **Gray müşteri kanalı** | Gray yazılımı (2.2.4 ve sonrası) |
| `musteri/CKR_KULUCKA/` | ÇAKIR markalı müşteriler | henüz kullanılmıyor |

Her kanalda: `manifest.json` (en son sürüm) + o sürümün `.bin` dosyası.

### Telegram'lı ve Telegram'sız sürüm

İkisi aynı numarayı taşır, bu yüzden kanalları ayrıdır ve `manifest.json` içinde `variant` yazar (`TLGRM` / `STANDART`).
3.2.0 ve sonrası, kanalda başka çeşit görürse yüklemez. Telegram'lı dosya Gray ve müşteri kanallarına konmaz.

Geçiş (3.2.0): 3.1.x Telegram'lı cihazlar hâlâ `CKR_KULUCKA/` kanalına bakar. Güncellemeyi görebilsinler diye Telegram'lı 3.2.0
o kanalda da gösterilir; yükledikten sonra kendi kanallarına bakarlar. **3.0.x Telegram'sız cihaz `variant` alanını okumaz:** o kanala
bakıyorsa Telegram'lı sürümü o da görür, onaylanmamalıdır.

### Düz hat ve web'li hat

Düz sürüm (3.2.0, 3.2.1) ile web'li sürüm (3.2.11: aynı WiFi'daki makineler birbirini görür) **aynı kanala konmaz**. Güncelleme yalnız
numaraya bakar ve 3.2.1, 3.2.11'den eski sayılır; aynı kanalda olsalar düz sürümlü cihaza web'li sürüm önerilirdi. Web'li hattın kanal
adlarında `WEB` geçer, `variant` alanı `WEB` ya da `WEB TLGRM`dir.

3.2.9 ve 3.2.10 denemeleri hâlâ düz hattın kanallarına bakar, web'li kanalı görmez: 3.2.11 onlara bir kez dosyadan yüklenir, sonrası bu
kanallardan gelir.

## Cihaz nasıl çalışır?

- WiFi'ye bağlandıktan 2 dk sonra ve sonra 12 saatte bir **kendi kanalının** `manifest.json` dosyasına bakar.
- Daha yeni sürüm varsa OLED'de ve web arayüzünde **"Yeni sürüm var"** yazar. **Kullanıcı onaylamadan yüklemez.**
- Onaylanınca dosyayı indirir, boyutunu ve SHA-256 kodunu doğrular. Tutmazsa hiçbir şey değişmez.
- Soğutma, çevirme ya da alarm sürerken yükleme yapılmaz. Isıtma kontrolü indirme sırasında da sürer.
- Yeni yazılım ilk 5 dk sorunsuz çalışmazsa (çökme, yeniden başlama) cihaz **eski sürüme kendiliğinden döner**.
- Manifest'teki `device` alanı cihazın adıyla aynı değilse yüklemez: Gray cihazına CKR yazılımı gitmez.

## Yeni sürüm yayınlama (sıra önemli)

1. **Önce deneme kanalı:** yeni CKR bin'ini `CKR_KULUCKA/` kanalına koy, kendi cihazında dene.
2. **Sonra müşteri:** sorun yoksa aynı sürümün Gray bin'ini `musteri/GRAY_INCUBATION/` kanalına koy.

Dosyaları koymak için:

```
python3 araclar/yayinla.py <bin_dosyasi> <kanal> <surum> "<kisa not>"
```

Araç bin'i kanal klasörüne kopyalar, `manifest.json`'u yazar ve bin'in içinde doğru cihaz adı ile sürüm
numarası olduğunu kontrol eder. Değişiklik `main` dalına girdiği anda cihazlar görür (GitHub önbelleği
yüzünden birkaç dakika gecikebilir).

> Bir kanaldaki sürümü **geri almak** için manifest'i eski sürüme döndürmek yetmez: cihazlar yalnızca
> daha YENİ sürüm numarasını yükler. Sorunlu bir sürümün düzeltmesini bir üst numarayla yayınlayın.

## İlk kurulum

2.2.4'ten eski yazılımı olan cihazda güncelleme özelliği yoktur: bu cihazlara 2.2.4 **bir kez elle** yüklenir
(web arayüzü › Sistem › Bakım ve güncelleme › Güncelleme sayfası, `/update`). Sonrası bu kanaldan gelir.
