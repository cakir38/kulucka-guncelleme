#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yeni yazılımı bir kanala koyar: bin dosyasını kanal klasörüne kopyalar ve manifest.json'u yazar.

Kullanım:
    python3 araclar/yayinla.py <bin_dosyasi> <kanal> <surum> "<kisa not>"

Örnekler:
    python3 araclar/yayinla.py CKR_KULUCKA_v2.2.5_OTA_firmware.bin CKR_KULUCKA 2.2.5 "Deneme"
    python3 araclar/yayinla.py Gray_incubation_v2.2.5_OTA_firmware.bin musteri/GRAY_INCUBATION 2.2.5 "Ekran duzeltmesi"

Kanallar:
    CKR_KULUCKA               Mehmet'in DENEME kanalı (CKR yazılımı)
    musteri/GRAY_INCUBATION   Gray müşteri kanalı (Gray yazılımı)
    musteri/CKR_KULUCKA       ÇAKIR markalı müşteriler (henüz kullanılmıyor)

Cihaz, manifest'teki "device" alanı kendi adıyla aynı değilse yüklemez (CKR <-> Gray karışmaz).
Bu araç da bin dosyasının içinde doğru cihaz adını ve sürümü arar; tutmazsa durur.
"""
import hashlib, json, os, re, shutil, sys

REPO = "cakir38/kulucka-guncelleme"
KANALLAR = {"CKR_KULUCKA": "CKR_KULUCKA",
            "musteri/GRAY_INCUBATION": "GRAY_INCUBATION",
            "musteri/CKR_KULUCKA": "CKR_KULUCKA"}
MAX_BOYUT = 1966080      # uygulama bölümü (Minimal SPIFFS, 1.9 MB)


def hata(m):
    print("HATA:", m)
    sys.exit(1)


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)
    kaynak, kanal, surum, notlar = sys.argv[1:]
    kanal = kanal.strip("/")
    if kanal not in KANALLAR:
        hata("bilinmeyen kanal: %s (olanlar: %s)" % (kanal, ", ".join(KANALLAR)))
    if not re.fullmatch(r"\d+\.\d+\.\d+", surum):
        hata("sürüm 2.2.5 biçiminde olmalı")
    cihaz = KANALLAR[kanal]
    veri = open(kaynak, "rb").read()
    if not veri or veri[0] != 0xE9:
        hata("bu bir ESP32 yazılım dosyası değil")
    if len(veri) > MAX_BOYUT:
        hata("dosya bölümden büyük")
    if cihaz.encode() not in veri:
        hata("dosyanın içinde %s adı yok: yanlış markanın yazılımı olabilir" % cihaz)
    if surum.encode() not in veri:
        hata("dosyanın içinde %s sürümü yok: sürüm numarasını kontrol edin" % surum)
    if len(notlar) > 150:
        hata("not en çok 150 karakter olsun")

    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    klasor = os.path.join(kok, kanal)
    os.makedirs(klasor, exist_ok=True)
    ad = "%s_v%s.bin" % (cihaz, surum)
    shutil.copyfile(kaynak, os.path.join(klasor, ad))
    manifest = {
        "device": cihaz,
        "version": surum,
        "url": "https://raw.githubusercontent.com/%s/main/%s/%s" % (REPO, kanal, ad),
        "size": len(veri),
        "sha256": hashlib.sha256(veri).hexdigest(),
        "notes": notlar,
    }
    with open(os.path.join(klasor, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Tamam:", kanal, "->", surum, "(%d bayt)" % len(veri))
    print("Şimdi commit edip GitHub'a gönderin; birleştirilince (main) cihazlar görür.")


if __name__ == "__main__":
    main()
