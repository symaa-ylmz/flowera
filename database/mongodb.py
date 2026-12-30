from pymongo import MongoClient

class VeriTabaniYoneticisi:
    def __init__(self):
        self.client = MongoClient(
            "mongodb://localhost:27017/",
            serverSelectionTimeoutMS=5000
        )

        self.client.admin.command("ping")

        self.db = self.client["flowera_db"]

        self.musteriler = self.db["musteriler"]
        self.personeller = self.db["personeller"]
        self.hizmetler = self.db["hizmetler"]
        self.randevular = self.db["randevular"]

        print("MongoDB bağlantısı başarılı!")

            # Yeni müşteri kaydet
    def musteri_ekle(self, ad, soyad, telefon):
        musteri = {
            "ad": ad,
            "soyad": soyad,
            "telefon": telefon
        }
        sonuc = self.musteriler.insert_one(musteri)
        return sonuc.inserted_id

    # Bütün müşterileri getir
    def musterileri_listele(self):
        return list(self.musteriler.find())

    # Müşteri bilgilerini güncelle
    def musteri_guncelle(self, musteri_id, ad, soyad, telefon):
        return self.musteriler.update_one(
            {"_id": musteri_id},
            {"$set": {
                "ad": ad,
                "soyad": soyad,
                "telefon": telefon
            }}
        )

    # Müşteri sil
    def musteri_sil(self, musteri_id):
        return self.musteriler.delete_one(
            {"_id": musteri_id}
        )

        # PERSONEL İŞLEMLERİ

    def personel_ekle(self, ad_soyad, uzmanlik, durum="Aktif"):
        personel = {
            "ad_soyad": ad_soyad,
            "uzmanlik": uzmanlik,
            "durum": durum
        }
        return self.personeller.insert_one(personel).inserted_id

    def personelleri_listele(self):
        return list(self.personeller.find())

    def personel_guncelle(self, personel_id, ad_soyad, uzmanlik, durum):
        return self.personeller.update_one(
            {"_id": personel_id},
            {"$set": {
                "ad_soyad": ad_soyad,
                "uzmanlik": uzmanlik,
                "durum": durum
            }}
        )

    def personel_sil(self, personel_id):
        return self.personeller.delete_one(
            {"_id": personel_id}
        )

        # HİZMET İŞLEMLERİ

    def hizmet_ekle(self, ad, sure, ucret, uzmanlik):
        hizmet = {
            "ad": ad,
            "sure": int(sure),
            "ucret": float(ucret),
            "uzmanlik": uzmanlik
        }

        return self.hizmetler.insert_one(hizmet).inserted_id

    def hizmetleri_listele(self):
        return list(self.hizmetler.find())

    def hizmet_guncelle(self, hizmet_id, ad, sure, ucret, uzmanlik):
        return self.hizmetler.update_one(
            {"_id": hizmet_id},
            {"$set": {
                "ad": ad,
                "sure": int(sure),
                "ucret": float(ucret),
                "uzmanlik": uzmanlik
            }}
        )

    def hizmet_sil(self, hizmet_id):
        return self.hizmetler.delete_one(
            {"_id": hizmet_id}
        )

        # RANDEVU İŞLEMLERİ

    def randevu_ekle(self, musteri, hizmet, personel, tarih, saat, durum):
        randevu = {
            "musteri": musteri,
            "hizmet": hizmet,
            "personel": personel,
            "tarih": tarih,
            "saat": saat,
            "durum": durum
        }

        return self.randevular.insert_one(randevu).inserted_id

    def randevulari_listele(self):
        return list(self.randevular.find())

    def randevu_guncelle(self, randevu_id, musteri, hizmet,
                        personel, tarih, saat, durum):
        return self.randevular.update_one(
            {"_id": randevu_id},
            {"$set": {
                "musteri": musteri,
                "hizmet": hizmet,
                "personel": personel,
                "tarih": tarih,
                "saat": saat,
                "durum": durum
            }}
        )

    def randevu_sil(self, randevu_id):
        return self.randevular.delete_one(
            {"_id": randevu_id}
        )

    def baglantiyi_kapat(self):
        self.client.close()


if __name__ == "__main__":
    try:
        veritabani = VeriTabaniYoneticisi()
        veritabani.baglantiyi_kapat()
    except Exception as hata:
        print("MongoDB bağlantı hatası:", hata)
