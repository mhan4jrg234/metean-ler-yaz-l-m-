# Sağlıklı Yaşam Kompleksi – Randevu ve Gelir Takip Programı

Terminal üzerinden çalışan, Python ile yazılmış basit bir randevu ve gelir takip programıdır.
Randevular `randevular.json` dosyasında saklanır; program kapatılıp açıldığında kayıtlar korunur.

## Özellikler
1. **Randevu Ekle** – müşteri adı, tarih, saat ve hizmet kaydedilir.
2. **Randevuları Listele** – tüm kayıtlar tarih/saate göre sıralı gösterilir.
3. **Randevu Ara** – müşteri adına göre (büyük/küçük harf duyarsız, kısmi eşleşme) arama.
4. **Randevu İptal Et** – aktif randevulardan seçilen iptal edilir.
5. **Randevu Tamamla** – aktif randevu "tamamlandı" olarak işaretlenir.
6. **Gelir/Kâr Hesapla** – toplam gelir, toplam kâr, kâr yüzdesi, ortalama ücret (NumPy) ve
   hizmet türüne göre tamamlanan sayısı / gelir / kâr tablosu (Pandas).

## Kurallar
- Her randevu 1 saat sürer; çalışma saatleri 09:00–20:00 arasıdır, tam saat girilmelidir.
- Aynı gün ve aynı saatte iki **aktif** randevu oluşturulamaz (iptal edilen randevunun saati tekrar alınabilir).
- Hatalı girişlerde program kapanmaz, uyarı verir.

## Hizmetler ve Fiyatlar
| Hizmet | Ücret (TL) | Maliyet (TL) | Kâr (TL) |
|---|---|---|---|
| Masaj | 800 | 300 | 500 |
| Spa | 1200 | 500 | 700 |
| Sauna | 400 | 120 | 280 |
| Pilates | 600 | 250 | 350 |
| Diyetisyen | 500 | 150 | 350 |
| Cilt Bakımı | 900 | 350 | 550 |

Kâr = Ücret − Maliyet. Kâr yüzdesi = Toplam kâr / Toplam gelir × 100.

## Kullanılan Python Konuları
- **Fonksiyonlar:** her işlem için ayrı fonksiyon (`randevu_ekle`, `randevu_ara`, `gelir_kar_hesapla` …).
- **OOP ve kalıtım:** `Randevu` temel sınıfından `MasajRandevusu`, `SpaRandevusu`, `SaunaRandevusu`,
  `PilatesRandevusu`, `DiyetisyenRandevusu`, `CiltBakimiRandevusu` sınıfları türetilmiştir.
- **Hata kontrolü:** `try/except` ile tarih, saat, numara ve dosya hataları yakalanır.
- **JSON:** `kaydet()` ve `yukle()` fonksiyonları.
- **NumPy:** tamamlanan hizmetlerin ortalama ücreti (`np.mean`).
- **Pandas:** `groupby` ile hizmet bazında özet.

## Çalıştırma
```bash
pip install -r requirements.txt
python randevu_sistemi.py
```
(Windows'ta `python` yerine `py` gerekebilir.)

## Dosyalar
- `randevu_sistemi.py` – ana program
- `randevular.json` – 24 örnek randevu (15 tamamlandı, 2 iptal, 7 aktif)
- `ornek_veri_olustur.py` – örnek JSON'u yeniden üreten yardımcı betik (dikkat: mevcut kayıtların üzerine yazar)
- `requirements.txt`, `.gitignore`
