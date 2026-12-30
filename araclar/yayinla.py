#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yeni yazılımı bir kanala koyar: bin dosyasını kanal klasörüne kopyalar ve manifest.json'u yazar.

Kullanım:
    python3 araclar/yayinla.py <bin_dosyasi> <kanal> <surum> "<kisa not>" [--gecis]

Örnekler:
    python3 araclar/yayinla.py CKR_KULUCKA_v2.2.5_OTA_firmware.bin CKR_KULUCKA 2.2.5 "Deneme"
    python3 araclar/yayinla.py Gray_incubation_v2.2.5_OTA_firmware.bin musteri/GRAY_INCUBATION 2.2.5 "Ekran duzeltmesi"

Kanallar:
    CKR_KULUCKA               Mehmet'in DENEME kanalı (ÇAKIR, Telegram'sız)
    CKR_KULUCKA_TLGRM         ÇAKIR TLGRM: Telegram'lı sürümün kendi kanalı (v3.2.0'dan beri)
    CKR_KULUCKA_WEB           Web'li hat (makineler birbirini görür, v3.2.11'den beri): Mehmet'in deneme kanalı, Telegram'sız
    CKR_KULUCKA_WEB_TLGRM     Web'li hat, Telegram'lı: Mehmet'in deneme kanalı
    musteri/GRAY_INCUBATION   Gray müşteri kanalı (Gray yazılımı)
    musteri/CKR_KULUCKA       ÇAKIR markalı müşteriler (henüz kullanılmıyor)

Cihaz, manifest'teki "device" alanı kendi adıyla aynı değilse yüklemez (CKR <-> Gray karışmaz).
Bu araç da bin dosyasının içinde doğru cihaz adını ve sürümü arar; tutmazsa durur.

v3.2.0: ÇAKIR'ın iki çeşidi (TLGRM / STANDART) aynı numarayı taşır, güncelleme ise yalnız numaraya bakar. Bu yüzden:
  - Telegram'lı dosya yalnız adında TLGRM geçen kanala girer; Gray, müşteri ve düz deneme kanalına KONMAZ (araç durur).
  - Dosyanın içinde yazan güncelleme kanalı, konulan kanalla aynı olmalıdır (deneme dosyası müşteri kanalına gitmesin).
  - manifest'e "variant" yazılır; 3.2.0 ve sonrası başka çeşidi göstermez.

v3.2.11: düz hat (3.2.1) ile web'li hat (3.2.11) aynı kanala KONMAZ: 3.2.1 numara olarak 3.2.11'den eski sayılır, düz sürümlü cihaza web'li
sürüm önerilirdi. Web'li hattın kanallarında adın içinde WEB geçer. Dosyanın içindeki kanal tutmazsa araç zaten durur.

--gecis (yalnız CKR_KULUCKA_TLGRM ile): 3.1.x TLGRM cihazlar hâlâ CKR_KULUCKA kanalına bakar. Bu seçenek, Telegram'lı sürümün
manifest'ini CKR_KULUCKA kanalına da yazar; o cihazlar güncellemeyi görür, yükledikten sonra kendi kanallarına bakar.
Dosya kopyalanmaz (adres aynıdır). Gray ve müşteri kanalları için böyle bir seçenek YOKTUR.
"""
import hashlib, json, os, re, shutil, sys

REPO = "cakir38/kulucka-guncelleme"
KANALLAR = {"CKR_KULUCKA": ("CKR_KULUCKA", "STANDART"),
            "CKR_KULUCKA_TLGRM": ("CKR_KULUCKA", "TLGRM"),
            "CKR_KULUCKA_WEB": ("CKR_KULUCKA", "WEB"),
            "CKR_KULUCKA_WEB_TLGRM": ("CKR_KULUCKA", "WEB TLGRM"),
            "musteri/GRAY_INCUBATION": ("GRAY_INCUBATION", "STANDART"),
            "musteri/CKR_KULUCKA": ("CKR_KULUCKA", "STANDART")}
GECIS = ("CKR_KULUCKA_TLGRM", "CKR_KULUCKA")      # --gecis: birincinin manifest'i ikinciye de yazılır
MAX_BOYUT = 1966080      # uygulama bölümü (Minimal SPIFFS, 1.9 MB)


def hata(m):
    print("HATA:", m)
    sys.exit(1)


def main():
    arg = [a for a in sys.argv[1:] if a != "--gecis"]
    gecis = len(arg) != len(sys.argv) - 1
    if len(arg) != 4:
        print(__doc__)
        sys.exit(1)
    kaynak, kanal, surum, notlar = arg
    kanal = kanal.strip("/")
    if kanal not in KANALLAR:
        hata("bilinmeyen kanal: %s (olanlar: %s)" % (kanal, ", ".join(KANALLAR)))
    if not re.fullmatch(r"\d+\.\d+\.\d+", surum):
        hata("sürüm 2.2.5 biçiminde olmalı")
    cihaz, cesit = KANALLAR[kanal]
    if gecis and kanal != GECIS[0]:
        hata("--gecis yalnız %s kanalıyla kullanılır" % GECIS[0])
    veri = open(kaynak, "rb").read()
    if not veri or veri[0] != 0xE9:
        hata("bu bir ESP32 yazılım dosyası değil")
    if len(veri) > MAX_BOYUT:
        hata("dosya bölümden büyük")
    if cihaz.encode() not in veri:
        hata("dosyanın içinde %s adı yok: yanlış markanın yazılımı olabilir" % cihaz)
    if surum.encode() not in veri:
        hata("dosyanın içinde %s sürümü yok: sürüm numarasını kontrol edin" % surum)
    telegramli = b"api.telegram.org" in veri
    if telegramli and "TLGRM" not in cesit:
        hata("bu TELEGRAM'LI sürüm: %s kanalına konmaz (yalnız adında TLGRM geçen kanala)" % kanal)
    if not telegramli and "TLGRM" in cesit:
        hata("bu dosyada Telegram yok: TLGRM kanalına konmaz")
    icteki = set(re.findall(rb"%s/main/([\w/]+)/manifest\.json" % re.escape(REPO.encode()), veri))
    if icteki != {kanal.encode()}:
        hata("dosya başka kanal için derlenmiş: içinde %s yazıyor, siz %s seçtiniz" % (", ".join(sorted(x.decode() for x in icteki)) or "kanal yok", kanal))
    if len(notlar) > 150:
        hata("not en çok 150 karakter olsun")

    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    klasor = os.path.join(kok, kanal)
    os.makedirs(klasor, exist_ok=True)
    ad = "%s%s_v%s.bin" % (cihaz, "" if cesit == "STANDART" else "_" + cesit.replace(" ", "_"), surum)
    shutil.copyfile(kaynak, os.path.join(klasor, ad))
    manifest = {
        "device": cihaz,
        "variant": cesit,
        "version": surum,
        "url": "https://raw.githubusercontent.com/%s/main/%s/%s" % (REPO, kanal, ad),
        "size": len(veri),
        "sha256": hashlib.sha256(veri).hexdigest(),
        "notes": notlar,
    }
    for k in ([kanal, GECIS[1]] if gecis else [kanal]):
        with open(os.path.join(kok, k, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("Tamam:", k, "->", surum, cesit, "(%d bayt)" % len(veri))
    print("Şimdi commit edip GitHub'a gönderin; birleştirilince (main) cihazlar görür.")


if __name__ == "__main__":
    main()
