"""Veri modelleri (ön rapordaki Musteri, Personel, Hizmet ve Randevu sınıfları)."""
from dataclasses import dataclass


@dataclass
class Musteri:
    id: str
    ad: str
    soyad: str
    telefon: str
    son_hizmet: str = "-"     # tamamlanan en son randevunun hizmeti (veritabanından hesaplanır)
    son_randevu: str = "-"    # tamamlanan en son randevunun tarihi

    @property
    def ad_soyad(self):
        return f"{self.ad} {self.soyad}".strip()


@dataclass
class Hizmet:
    id: str
    ad: str
    sure: int        # dakika
    ucret: float     # TL
    uzman: str       # hizmeti yapan uzmanlık (ör. Hair Stylist)


@dataclass
class Personel:
    id: str
    ad_soyad: str
    uzmanlik: str
    durum: str       # Aktif / Pasif


@dataclass
class Randevu:
    id: str
    musteri_id: str
    hizmet_id: str
    personel_id: str
    tarih: str       # 'yyyy-MM-dd'
    saat: str        # 'SS:dd'
    durum: str       # Bekliyor / Tamamlandı / İptal Edildi
    # Aşağıdakiler ID'lerden bulunup doldurulur (ekranda gösterim için):
    musteri_adi: str = ""
    hizmet_adi: str = ""
    personel_adi: str = ""
    sure: int = 30
    ucret: float = 0.0


@dataclass
class Kullanici:
    id: str
    kullanici_adi: str
    ad_soyad: str
    rol: str         # Yönetici / Resepsiyon
