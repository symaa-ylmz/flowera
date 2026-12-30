# Flowera – Güzellik Merkezi Randevu ve Müşteri Takip Sistemi

Flowera, güzellik merkezlerinde yürütülen müşteri, randevu, hizmet ve personel işlemlerini tek bir masaüstü arayüzü üzerinden yönetmek için geliştirilmiş bir takip sistemidir.

**Ders Bilgileri**
- **Üniversite:** Kütahya Dumlupınar Üniversitesi – Mühendislik Fakültesi, Yazılım Mühendisliği
- **Ders:** Görsel Programlama (2026–2027 Güz Dönemi)
- **Öğrenci:** Şeyma Yılmaz (202513211017)
- **Öğretim Elemanı:** Dr. Naciye Nur Arslan

## Özellikler

- **Rol Tabanlı Yetkilendirme:** Yönetici ve Resepsiyon Görevlisi rolleri. Günlük gelir kartı ile yeni hizmet/personel ekleme yetkisi yalnızca yönetici rolüne açıktır.
- **Temel CRUD İşlemleri:** Müşteri, randevu, hizmet ve personel kayıtlarında oluşturma, listeleme/arama/filtreleme, detay penceresinden güncelleme ve silme.
- **Randevu Çakışma Kontrolü:** Aynı personelin aynı tarih ve saat aralığında birden fazla randevu almasını engeller; her iki randevu arasında **15 dakikalık ara** bırakır.
- **Özet Gösterge Paneli:** Günlük randevu sayısı, toplam müşteri, bekleyen randevular, günlük gelir (yönetici) ve Matplotlib ile haftalık doluluk oranı grafiği.
- **Hava Durumu Entegrasyonu:** Sol panelin alt bölümünde **Open-Meteo API** aracılığıyla Kütahya için anlık sıcaklık ve hava durumu bilgisi gösterilir. İnternet bağlantısı olmasa da temel işlevler kesintisiz çalışır.
- **Güvenli Şifre Saklama:** Kullanıcı şifreleri veritabanında düz metin yerine **özet (hash)** olarak tutulur.

## Kullanılan Teknolojiler

| Teknoloji / Araç | Kullanım Amacı |
| --- | --- |
| Python | Uygulamanın temel programlama dili ve iş kuralları |
| PyQt5 | Masaüstü grafik kullanıcı arayüzü |
| Qt Designer | Ekran ve pencere tasarımları (`.ui` dosyaları) |
| MongoDB | Veri saklama (`flowera_proje` veritabanı) |
| PyMongo | Python – MongoDB bağlantısı ve veri işlemleri |
| Matplotlib | Haftalık doluluk oranı grafiği |
| Open-Meteo API | Kütahya anlık hava durumu verisi |
| `datetime` | Tarih/saat işlemleri ve çakışma kontrolü |

## Proje Yapısı

```text
flowera_v2/
├── database/              # MongoDB bağlantı ve veritabanı işlemleri
├── dialogs/               # Ekleme ve detay (güncelleme/silme) pencereleri
├── models/                # Veri modelleri
├── pages/                 # Ana sayfa, randevular, müşteriler, hizmet ve personel
├── resources/             # Görsel ve stil kaynakları
├── ui/                    # Qt Designer (.ui) tasarım dosyaları
├── arayuz.py              # Ortak arayüz yardımcıları
├── ayarlar.ornek.json     # Örnek yapılandırma dosyası
├── baglanti_testi.py      # Veritabanı bağlantı testi
├── hava_durumu.py         # Open-Meteo API entegrasyonu
├── kurallar.py            # Randevu çakışma kontrolü ve iş kuralları
├── main.py                # Uygulama başlangıç dosyası
└── requirements.txt       # Gerekli Python paketleri
```

## Veritabanı Koleksiyonları (`flowera_proje`)

- `hizmetler` – Hizmet adı, süre, ücret ve uzmanlık bilgileri
- `kullanicilar` – Yönetici ve resepsiyon hesap kayıtları (şifreler hash olarak saklanır)
- `musteriler` – Müşteri ad-soyad ve telefon bilgileri
- `personeller` – Personel ad-soyad, uzmanlık alanı ve aktiflik durumu
- `randevular` – Randevu, müşteri, hizmet, personel, tarih, saat ve durum kayıtları
- `sistem` – Uygulamaya ait genel sistem ayar kaydı

## Kurulum ve Çalıştırma

1. Gerekli paketleri kurun:
   ```bash
   pip install -r requirements.txt
   ```
2. `ayarlar.ornek.json` dosyasını `ayarlar.json` adıyla kopyalayıp kendi MongoDB bağlantı ayarlarınızı girin (varsayılan: `localhost:27017` / `flowera_proje`).
3. MongoDB'nin çalıştığından emin olup uygulamayı başlatın:
   ```bash
   python main.py
   ```

## Proje Raporu

Tüm ekran görüntüleri, rol yetki tablosu ve detaylı açıklamalar repo içindeki PDF rapor dosyasında yer almaktadır.