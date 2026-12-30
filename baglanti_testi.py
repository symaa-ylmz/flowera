"""MongoDB bağlantısını ve veritabanı katmanını denemek için: py baglanti_testi.py"""
from database.veritabani import VeriTabaniYoneticisi, ayarlari_oku

ayarlar = ayarlari_oku()
print("Bağlanılan adres  :", ayarlar["mongo_adresi"])
print("Veritabanı adı    :", ayarlar["veritabani_adi"])

try:
    db = VeriTabaniYoneticisi()
except Exception as hata:
    print("\nBağlantı BAŞARISIZ. MongoDB çalışıyor mu?")
    print("Ayrıntı:", hata)
else:
    db.ornek_veri_yukle()
    print("\nBağlantı başarılı.")
    print("Müşteri sayısı  :", len(db.musteri_adlari()))
    print("Hizmet sayısı   :", len(db.hizmet_adlari()))
    print("Personel sayısı :", len(db.personel_adlari()))
    print("Randevu sayısı  :", len(db.randevu_listele()))
