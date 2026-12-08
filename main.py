import json
import os
from datetime import datetime


import numpy as np
import pandas as pd
DOSYA_ADI = "randevular.json"
DURUM_AKTIF = "aktif"
DURUM_IPTAL = "iptal"
DURUM_TAMAMLANDI = "tamamlandi"


class Kayit:
    def __init__(self, kayit_id, durum=DURUM_AKTIF):
        self.kayit_id = kayit_id
        self.durum = durum

    def to_dict(self):
        return dict(vars(self))


class Randevu(Kayit):
    def __init__(self, kayit_id, musteri, tarih, saat, hizmet,
                 ucret, maliyet, durum=DURUM_AKTIF):
        super().__init__(kayit_id, durum)
        self.musteri = musteri
        self.tarih = tarih
        self.saat = saat
        self.hizmet = hizmet
        self.ucret = ucret
        self.maliyet = maliyet

    def __str__(self):
        return (f"[{self.kayit_id}] {self.tarih} {self.saat} | {self.musteri} | "
                f"{self.hizmet} | {self.ucret:.2f} TL | {self.durum}")


class RandevuYonetici:
    def __init__(self, dosya=DOSYA_ADI):
        self.dosya = dosya
        self.randevular = []
        self.yukle()

    def yukle(self):
        if not os.path.exists(self.dosya):
            return
        try:
            with open(self.dosya, "r", encoding="utf-8") as f:
                veri = json.load(f)
            self.randevular = [Randevu(**kayit) for kayit in veri]
        except (json.JSONDecodeError, TypeError) as hata:
            print(f"Uyarı: Dosya okunamadı, boş liste ile devam ediliyor ({hata}).")
            self.randevular = []

    def kaydet(self):
        with open(self.dosya, "w", encoding="utf-8") as f:
            json.dump([r.to_dict() for r in self.randevular],
                      f, ensure_ascii=False, indent=2)

    def _yeni_id(self):
        return max((r.kayit_id for r in self.randevular), default=0) + 1

    def _bul(self, kayit_id):
        for randevu in self.randevular:
            if randevu.kayit_id == kayit_id:
                return randevu
        raise KeyError(f"{kayit_id} numaralı randevu bulunamadı.")

    def _cakisma_var_mi(self, tarih, saat):
        return any(r.tarih == tarih and r.saat == saat and r.durum == DURUM_AKTIF
                   for r in self.randevular)

    def ekle(self, musteri, tarih, saat, hizmet, ucret, maliyet):
        if self._cakisma_var_mi(tarih, saat):
            raise ValueError("Bu tarih ve saatte zaten aktif bir randevu var.")
        randevu = Randevu(self._yeni_id(), musteri, tarih, saat,
                          hizmet, ucret, maliyet)
        self.randevular.append(randevu)
        self.kaydet()
        return randevu

    def listele(self):
        return sorted(self.randevular, key=lambda r: (r.tarih, r.saat))

    def musteriye_gore_ara(self, ad):
        aranan = ad.lower()
        return [r for r in self.listele() if aranan in r.musteri.lower()]

    def iptal_et(self, kayit_id):
        randevu = self._bul(kayit_id)
        if randevu.durum != DURUM_AKTIF:
            raise ValueError("Yalnızca aktif randevular iptal edilebilir.")
        randevu.durum = DURUM_IPTAL
        self.kaydet()

    def tamamla(self, kayit_id):
        randevu = self._bul(kayit_id)
        if randevu.durum != DURUM_AKTIF:
            raise ValueError("Yalnızca aktif randevular tamamlanabilir.")
        randevu.durum = DURUM_TAMAMLANDI
        self.kaydet()

    def gelir_raporu(self):
        tamamlananlar = [r for r in self.randevular if r.durum == DURUM_TAMAMLANDI]
        if not tamamlananlar:
            return None

        hizmet_ozet = {}
        for r in tamamlananlar:
            ozet = hizmet_ozet.setdefault(r.hizmet, {"adet": 0, "gelir": 0.0})
            ozet["adet"] += 1
            ozet["gelir"] += r.ucret

        toplam_gelir = sum(r.ucret for r in tamamlananlar)
        toplam_maliyet = sum(r.maliyet for r in tamamlananlar)
        toplam_kar = toplam_gelir - toplam_maliyet
        kar_yuzdesi = (toplam_kar / toplam_gelir) * 100 if toplam_gelir else 0.0

        return {
            "adet": len(tamamlananlar),
            "toplam_gelir": toplam_gelir,
            "toplam_kar": toplam_kar,
            "kar_yuzdesi": kar_yuzdesi,
            "ortalama_ucret": toplam_gelir / len(tamamlananlar),
            "hizmet_ozet": hizmet_ozet,
        }


def tarih_dogrula(metin):
    return datetime.strptime(metin, "%Y-%m-%d").strftime("%Y-%m-%d")


def saat_dogrula(metin):
    return datetime.strptime(metin, "%H:%M").strftime("%H:%M")


def bilgi_al(mesaj):
    while True:
        deger = input(mesaj).strip()
        if deger:
            return deger
        print("Bu alan boş bırakılamaz.")


def sayi_al(mesaj):
    while True:
        try:
            deger = float(input(mesaj).strip().replace(",", "."))
            if deger < 0:
                print("Negatif değer girilemez.")
                continue
            return deger
        except ValueError:
            print("Lütfen geçerli bir sayı girin.")


def id_al(mesaj):
    while True:
        try:
            return int(input(mesaj).strip())
        except ValueError:
            print("Lütfen geçerli bir numara girin.")


def randevu_ekle(yonetici):
    musteri = bilgi_al("Müşteri adı: ")
    try:
        tarih = tarih_dogrula(bilgi_al("Tarih (YYYY-AA-GG, örn. 2026-12-20): "))
        saat = saat_dogrula(bilgi_al("Saat (SS:DD, örn. 14:30): "))
    except ValueError:
        print("Hata: Tarih veya saat formatı yanlış.")
        return

    hizmet = bilgi_al("Hizmet türü: ")
    ucret = sayi_al("Hizmet ücreti (TL): ")
    maliyet = sayi_al("Hizmet maliyeti (TL): ")

    try:
        randevu = yonetici.ekle(musteri, tarih, saat, hizmet, ucret, maliyet)
        print(f"Randevu eklendi: {randevu}")
    except ValueError as hata:
        print(f"Hata: {hata}")


def randevulari_listele(yonetici):
    randevular = yonetici.listele()
    if not randevular:
        print("Kayıtlı randevu yok.")
        return
    for randevu in randevular:
        print(randevu)


def randevu_ara(yonetici):
    ad = bilgi_al("Aranacak müşteri adı: ")
    sonuclar = yonetici.musteriye_gore_ara(ad)
    if not sonuclar:
        print("Bu isimle eşleşen randevu bulunamadı.")
        return
    for randevu in sonuclar:
        print(randevu)


def randevu_iptal(yonetici):
    kayit_id = id_al("İptal edilecek randevu numarası: ")
    try:
        yonetici.iptal_et(kayit_id)
        print("Randevu iptal edildi.")
    except (KeyError, ValueError) as hata:
        print(f"Hata: {hata}")


def randevu_tamamla(yonetici):
    kayit_id = id_al("Tamamlanan randevu numarası: ")
    try:
        yonetici.tamamla(kayit_id)
        print("Randevu tamamlandı olarak işaretlendi.")
    except (KeyError, ValueError) as hata:
        print(f"Hata: {hata}")


def rapor_goster(yonetici):
    rapor = yonetici.gelir_raporu()
    if rapor is None:
        print("Henüz tamamlanmış randevu yok.")
        return

    print("\n----- GELİR RAPORU -----")
    print(f"Tamamlanan randevu sayısı : {rapor['adet']}")
    print(f"Toplam gelir              : {rapor['toplam_gelir']:.2f} TL")
    print(f"Ortalama hizmet ücreti    : {rapor['ortalama_ucret']:.2f} TL")
    print(f"Toplam kâr                : {rapor['toplam_kar']:.2f} TL")
    print(f"Kâr yüzdesi               : %{rapor['kar_yuzdesi']:.2f}")
    print("\nHizmet türüne göre özet:")
    for hizmet, ozet in rapor["hizmet_ozet"].items():
        print(f"{hizmet:<25} adet: {ozet['adet']:<5} gelir: {ozet['gelir']:.2f} TL")


def menu_goster():
    print("\n===== RANDEVU TAKİP SİSTEMİ =====")
    print("1. Randevu ekle")
    print("2. Randevuları listele")
    print("3. Müşteri adına göre ara")
    print("4. Randevu iptal et")
    print("5. Randevu tamamla")
    print("6. Gelir ve kâr raporu")
    print("0. Çıkış")


def main():
    yonetici = RandevuYonetici()
    islemler = {
        "1": lambda: randevu_ekle(yonetici),
        "2": lambda: randevulari_listele(yonetici),
        "3": lambda: randevu_ara(yonetici),
        "4": lambda: randevu_iptal(yonetici),
        "5": lambda: randevu_tamamla(yonetici),
        "6": lambda: rapor_goster(yonetici),
    }

    while True:
        menu_goster()
        secim = input("Seçiminiz: ").strip()
        if secim == "0":
            print("Görüşmek üzere!")
            break
        islem = islemler.get(secim)
        if islem:
            islem()
        else:
            print("Geçersiz seçim, lütfen menüdeki numaralardan birini girin.")


if __name__ == "__main__":
    main()