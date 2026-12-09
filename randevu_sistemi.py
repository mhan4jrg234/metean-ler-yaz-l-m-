"""
Sağlıklı Yaşam Kompleksi - Randevu ve Gelir Takip Programı
Terminal üzerinden çalışır. Veriler randevular.json dosyasında saklanır.
"""

import json
import os
from datetime import datetime

import numpy as np
import pandas as pd

DOSYA_ADI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "randevular.json")
SAAT_ARALIGI = (9, 20)  # 09:00 - 20:00 arası başlangıç saatleri (her randevu 1 saat)

DURUM_AKTIF = "aktif"
DURUM_TAMAMLANDI = "tamamlandı"
DURUM_IPTAL = "iptal"


# ----------------------------------------------------------------------
# SINIFLAR (OOP + Kalıtım)
# ----------------------------------------------------------------------
class Randevu:
    """Tüm randevuların ortak özelliklerini tutan temel sınıf."""

    HIZMET = "Genel Hizmet"
    UCRET = 0.0     # müşteriden alınan ücret (TL)
    MALIYET = 0.0   # kompleksin bu hizmet için yaptığı gider (TL)

    def __init__(self, musteri, tarih, saat, durum=DURUM_AKTIF):
        self.musteri = musteri
        self.tarih = tarih      # "YYYY-AA-GG"
        self.saat = saat        # "SS:DD"
        self.durum = durum

    @property
    def hizmet(self):
        return self.HIZMET

    @property
    def ucret(self):
        return self.UCRET

    @property
    def maliyet(self):
        return self.MALIYET

    @property
    def kar(self):
        return self.ucret - self.maliyet

    def aktif_mi(self):
        return self.durum == DURUM_AKTIF

    def to_dict(self):
        return {
            "musteri": self.musteri,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet": self.hizmet,
            "ucret": self.ucret,
            "maliyet": self.maliyet,
            "durum": self.durum,
        }

    def __str__(self):
        return (f"{self.tarih} {self.saat} | {self.musteri:<18} | "
                f"{self.hizmet:<18} | {self.ucret:>7.2f} TL | {self.durum}")


class MasajRandevusu(Randevu):
    HIZMET, UCRET, MALIYET = "Masaj", 800.0, 300.0


class SpaRandevusu(Randevu):
    HIZMET, UCRET, MALIYET = "Spa", 1200.0, 500.0


class SaunaRandevusu(Randevu):
    HIZMET, UCRET, MALIYET = "Sauna", 400.0, 120.0


class PilatesRandevusu(Randevu):
    HIZMET, UCRET, MALIYET = "Pilates", 600.0, 250.0


class DiyetisyenRandevusu(Randevu):
    HIZMET, UCRET, MALIYET = "Diyetisyen", 500.0, 150.0


class CiltBakimiRandevusu(Randevu):
    HIZMET, UCRET, MALIYET = "Cilt Bakımı", 900.0, 350.0


HIZMET_SINIFLARI = {
    sinif.HIZMET: sinif
    for sinif in (MasajRandevusu, SpaRandevusu, SaunaRandevusu,
                  PilatesRandevusu, DiyetisyenRandevusu, CiltBakimiRandevusu)
}


def randevu_olustur(hizmet, musteri, tarih, saat, durum=DURUM_AKTIF):
    """Hizmet adına göre doğru alt sınıftan nesne üretir."""
    return HIZMET_SINIFLARI[hizmet](musteri, tarih, saat, durum)


# ----------------------------------------------------------------------
# JSON İŞLEMLERİ
# ----------------------------------------------------------------------
def kaydet(randevular):
    try:
        with open(DOSYA_ADI, "w", encoding="utf-8") as f:
            json.dump([r.to_dict() for r in randevular], f,
                      ensure_ascii=False, indent=2)
    except OSError as hata:
        print(f"UYARI: Dosya kaydedilemedi: {hata}")


def yukle():
    if not os.path.exists(DOSYA_ADI):
        return []
    try:
        with open(DOSYA_ADI, "r", encoding="utf-8") as f:
            veri = json.load(f)
        return [randevu_olustur(d["hizmet"], d["musteri"], d["tarih"],
                                d["saat"], d["durum"]) for d in veri]
    except (json.JSONDecodeError, KeyError, OSError) as hata:
        print(f"UYARI: Kayıt dosyası okunamadı ({hata}). Boş liste ile başlanıyor.")
        return []


# ----------------------------------------------------------------------
# GİRİŞ DOĞRULAMA FONKSİYONLARI
# ----------------------------------------------------------------------
def tarih_dogrula(metin):
    try:
        return datetime.strptime(metin.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("Tarih formatı YYYY-AA-GG olmalı (örn. 2026-12-15).")


def saat_dogrula(metin):
    try:
        t = datetime.strptime(metin.strip(), "%H:%M")
    except ValueError:
        raise ValueError("Saat formatı SS:DD olmalı (örn. 14:00).")
    if t.minute != 0:
        raise ValueError("Randevular 1 saatlik olduğu için tam saat girin (örn. 14:00).")
    if not SAAT_ARALIGI[0] <= t.hour <= SAAT_ARALIGI[1]:
        raise ValueError(f"Çalışma saatleri {SAAT_ARALIGI[0]:02d}:00 - "
                         f"{SAAT_ARALIGI[1]:02d}:00 arasındadır.")
    return t.strftime("%H:%M")


def cakisma_var_mi(randevular, tarih, saat):
    return any(r.aktif_mi() and r.tarih == tarih and r.saat == saat
               for r in randevular)


# ----------------------------------------------------------------------
# ANA İŞLEV FONKSİYONLARI
# ----------------------------------------------------------------------
def randevu_ekle(randevular):
    print("\n--- Randevu Ekle ---")
    try:
        musteri = input("Müşteri adı: ").strip()
        if not musteri:
            raise ValueError("Müşteri adı boş olamaz.")
        tarih = tarih_dogrula(input("Tarih (YYYY-AA-GG): "))
        saat = saat_dogrula(input("Saat (SS:DD): "))

        if cakisma_var_mi(randevular, tarih, saat):
            raise ValueError(f"{tarih} {saat} saatinde zaten aktif bir randevu var.")

        isimler = list(HIZMET_SINIFLARI)
        print("Hizmetler:")
        for i, ad in enumerate(isimler, 1):
            print(f"  {i}. {ad} ({HIZMET_SINIFLARI[ad].UCRET:.0f} TL)")
        secim = int(input("Hizmet numarası: "))
        if not 1 <= secim <= len(isimler):
            raise ValueError("Geçersiz hizmet numarası.")

        yeni = randevu_olustur(isimler[secim - 1], musteri, tarih, saat)
        randevular.append(yeni)
        kaydet(randevular)
        print("Randevu eklendi:", yeni)
    except ValueError as hata:
        print(f"UYARI: {hata}")


def randevulari_listele(randevular):
    print("\n--- Randevular ---")
    if not randevular:
        print("Kayıtlı randevu yok.")
        return
    for no, r in enumerate(sorted(randevular, key=lambda x: (x.tarih, x.saat)), 1):
        print(f"{no:>2}. {r}")


def randevu_ara(randevular):
    print("\n--- Randevu Ara ---")
    ad = input("Aranacak müşteri adı: ").strip().lower()
    if not ad:
        print("UYARI: Arama metni boş olamaz.")
        return
    bulunanlar = [r for r in randevular if ad in r.musteri.lower()]
    if not bulunanlar:
        print("Eşleşen randevu bulunamadı.")
    for r in bulunanlar:
        print(r)


def aktif_randevu_sec(randevular, mesaj):
    """Aktif randevuları numaralı gösterir, seçileni döndürür (iptal/tamamla için)."""
    aktifler = sorted((r for r in randevular if r.aktif_mi()),
                      key=lambda x: (x.tarih, x.saat))
    if not aktifler:
        print("Aktif randevu yok.")
        return None
    for no, r in enumerate(aktifler, 1):
        print(f"{no:>2}. {r}")
    try:
        secim = int(input(mesaj))
        if not 1 <= secim <= len(aktifler):
            raise ValueError
        return aktifler[secim - 1]
    except ValueError:
        print("UYARI: Geçersiz numara girdiniz.")
        return None


def randevu_iptal_et(randevular):
    print("\n--- Randevu İptal Et ---")
    r = aktif_randevu_sec(randevular, "İptal edilecek randevu no: ")
    if r:
        r.durum = DURUM_IPTAL
        kaydet(randevular)
        print("Randevu iptal edildi.")


def randevu_tamamla(randevular):
    print("\n--- Randevu Tamamla ---")
    r = aktif_randevu_sec(randevular, "Tamamlanan randevu no: ")
    if r:
        r.durum = DURUM_TAMAMLANDI
        kaydet(randevular)
        print("Randevu tamamlandı olarak işaretlendi.")


def tamamlananlari_dataframe(randevular):
    veri = [r.to_dict() for r in randevular if r.durum == DURUM_TAMAMLANDI]
    df = pd.DataFrame(veri)
    if not df.empty:
        df["kar"] = df["ucret"] - df["maliyet"]
    return df


def gelir_kar_hesapla(randevular):
    print("\n--- Gelir / Kâr Raporu ---")
    df = tamamlananlari_dataframe(randevular)
    if df.empty:
        print("Henüz tamamlanmış randevu yok.")
        return

    toplam_gelir = df["ucret"].sum()
    toplam_kar = df["kar"].sum()
    kar_yuzdesi = toplam_kar / toplam_gelir * 100
    ortalama_ucret = np.mean(df["ucret"].to_numpy())  # NumPy

    print(f"Tamamlanan randevu sayısı : {len(df)}")
    print(f"Toplam gelir              : {toplam_gelir:.2f} TL")
    print(f"Toplam kâr                : {toplam_kar:.2f} TL")
    print(f"Kâr yüzdesi               : %{kar_yuzdesi:.2f}")
    print(f"Ortalama hizmet ücreti    : {ortalama_ucret:.2f} TL (NumPy)")

    # Pandas: hizmet türüne göre özet
    ozet = (df.groupby("hizmet")
              .agg(tamamlanan=("hizmet", "count"),
                   gelir=("ucret", "sum"),
                   kar=("kar", "sum"))
              .sort_values("gelir", ascending=False))
    print("\nHizmet türüne göre özet (Pandas):")
    print(ozet.to_string())


# ----------------------------------------------------------------------
# MENÜ
# ----------------------------------------------------------------------
def menu_goster():
    print("\n===== SAĞLIKLI YAŞAM KOMPLEKSİ =====")
    print("1. Randevu Ekle")
    print("2. Randevuları Listele")
    print("3. Randevu Ara")
    print("4. Randevu İptal Et")
    print("5. Randevu Tamamla")
    print("6. Gelir/Kâr Hesapla")
    print("0. Çıkış")


def main():
    randevular = yukle()
    islemler = {
        "1": randevu_ekle,
        "2": randevulari_listele,
        "3": randevu_ara,
        "4": randevu_iptal_et,
        "5": randevu_tamamla,
        "6": gelir_kar_hesapla,
    }
    while True:
        menu_goster()
        try:
            secim = input("Seçiminiz: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nÇıkılıyor...")
            break
        if secim == "0":
            print("Güle güle!")
            break
        islem = islemler.get(secim)
        if islem:
            islem(randevular)
        else:
            print("UYARI: Geçersiz seçim, 0-6 arasında bir sayı girin.")


if __name__ == "__main__":
    main()
