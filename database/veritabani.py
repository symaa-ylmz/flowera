"""MongoDB bağlantısı ve tüm veritabanı işlemleri (ön rapordaki VeriTabaniYoneticisi sınıfı)."""
import json
from datetime import datetime, timedelta
from pathlib import Path

from bson import ObjectId
from pymongo import MongoClient

from kurallar import (ARA_SURESI, CALISMA_DAKIKASI, DURUM_BEKLIYOR, DURUM_IPTAL,
                      DURUM_TAMAMLANDI, ROL_RESEPSIYON, ROL_YONETICI, kucuk,
                      saat_metni, sifre_dogru_mu, sifre_ozeti, tarih_gorunum)
from models.modeller import Hizmet, Kullanici, Musteri, Personel, Randevu

PROJE_KLASORU = Path(__file__).resolve().parent.parent
VARSAYILAN_AYARLAR = {
    "mongo_adresi": "mongodb://localhost:27017",
    "veritabani_adi": "flowera_proje",
}

# Örnek veri: haftanın her günü için doluluk yoğunluğu (Pzt ... Paz). Randevular bu orana göre
# her hizmete ardışık saatlerde (süre + 15 dk ara) üretilir, böylece çakışma olmaz.
GUNLUK_YOGUNLUK = [0.5, 0.65, 0.4, 0.8, 0.9, 0.95, 0.3]
# Örnek kullanıcılar: (kullanıcı adı, şifre, ad soyad, rol). Şifreler veritabanına özet olarak yazılır.
ORNEK_KULLANICILAR = [("yonetici", "yonetici123", "Şeyma Yılmaz", ROL_YONETICI),
                      ("resepsiyon", "resepsiyon123", "Resepsiyon Görevlisi", ROL_RESEPSIYON)]
ORNEK_HIZMETLER = [("Saç Tasarımı", 60, 500.0, "Hair Stylist"),
                   ("Lazer Epilasyon", 90, 700.0, "Lazer Uzmanı"),
                   ("Manikür", 45, 350.0, "Nail Artist"),
                   ("Cilt Bakımı", 60, 800.0, "Cilt Bakım Uzmanı")]


def ayarlari_oku():
    """ayarlar.json varsa oradan, yoksa varsayılan (yerel MongoDB) ayarları verir."""
    ayarlar = dict(VARSAYILAN_AYARLAR)
    dosya = PROJE_KLASORU / "ayarlar.json"
    if dosya.exists():
        ayarlar.update(json.loads(dosya.read_text(encoding="utf-8")))
    return ayarlar


def _kullanici_anahtari(yazi):
    """Kullanıcı adı karşılaştırması: büyük/küçük harf ve i-ı-İ-I farkı yok sayılır."""
    return yazi.strip().replace("İ", "i").replace("ı", "i").lower()


def _musteri_adi(belge):
    return f'{belge["ad"]} {belge["soyad"]}'.strip()


def _hizmet_adi(belge):
    return belge["ad"]


def _personel_adi(belge):
    return belge["ad_soyad"]


class VeriTabaniYoneticisi:
    """Veritabanı bağlantısını ve ekleme, listeleme, güncelleme, silme (CRUD) işlemlerini yönetir."""

    def __init__(self, adres=None, veritabani_adi=None):
        ayarlar = ayarlari_oku()
        adres = adres or ayarlar["mongo_adresi"]
        veritabani_adi = veritabani_adi or ayarlar["veritabani_adi"]

        self.istemci = MongoClient(adres, serverSelectionTimeoutMS=3000)
        self.istemci.admin.command("ping")      # MongoDB çalışmıyorsa burada hata verir
        self.db = self.istemci[veritabani_adi]
        self.musteriler = self.db["musteriler"]
        self.hizmetler = self.db["hizmetler"]
        self.personeller = self.db["personeller"]
        self.randevular = self.db["randevular"]
        self.sistem = self.db["sistem"]
        self.kullanicilar = self.db["kullanicilar"]

    # ---------------- Ortak yardımcılar ----------------
    @staticmethod
    def _ada_gore_bul(koleksiyon, ad_fonksiyonu, ad):
        for belge in koleksiyon.find():
            if ad_fonksiyonu(belge) == ad:
                return belge
        raise ValueError(f"'{ad}' kaydı bulunamadı.")

    @staticmethod
    def _benzersiz_mi(koleksiyon, ad_fonksiyonu, ad, haric_id):
        """Aynı isimde (büyük küçük harf fark etmez) başka bir kayıt varsa True döner."""
        hedef = kucuk(ad.strip())
        for belge in koleksiyon.find():
            if kucuk(ad_fonksiyonu(belge).strip()) == hedef and str(belge["_id"]) != haric_id:
                return True
        return False

    # ---------------- Müşteri ----------------
    def musteri_ekle(self, ad, soyad, telefon):
        self.musteriler.insert_one({"ad": ad, "soyad": soyad, "telefon": telefon})

    def musteri_guncelle(self, musteri_id, ad, soyad, telefon):
        self.musteriler.update_one({"_id": ObjectId(musteri_id)},
                                   {"$set": {"ad": ad, "soyad": soyad, "telefon": telefon}})

    def musteri_sil(self, musteri_id):
        self.musteriler.delete_one({"_id": ObjectId(musteri_id)})

    def musteri_listele(self):
        hizmet_adlari = {h["_id"]: h["ad"] for h in self.hizmetler.find()}
        son = {}
        for r in self.randevular.find({"durum": DURUM_TAMAMLANDI}).sort([("tarih", 1), ("saat", 1)]):
            son[r["musteri_id"]] = r            # sıralı geldiği için en sondaki kalır
        liste = []
        for d in self.musteriler.find().sort("_id", 1):
            r = son.get(d["_id"])
            liste.append(Musteri(
                id=str(d["_id"]), ad=d["ad"], soyad=d["soyad"], telefon=d["telefon"],
                son_hizmet=hizmet_adlari.get(r["hizmet_id"], "-") if r else "-",
                son_randevu=tarih_gorunum(r["tarih"]) if r else "-"))
        return liste

    def musteri_adlari(self):
        return [_musteri_adi(d) for d in self.musteriler.find().sort("_id", 1)]

    def musteri_adi_var_mi(self, ad, soyad, haric_id=None):
        return self._benzersiz_mi(self.musteriler, _musteri_adi, f"{ad} {soyad}", haric_id)

    def telefon_var_mi(self, telefon, haric_id=None):
        return any(d["telefon"] == telefon and str(d["_id"]) != haric_id
                   for d in self.musteriler.find())

    def musteri_randevu_sayisi(self, musteri_id):
        return self.randevular.count_documents({"musteri_id": ObjectId(musteri_id)})

    # ---------------- Hizmet ----------------
    def hizmet_ekle(self, ad, sure, ucret, uzman):
        self.hizmetler.insert_one({"ad": ad, "sure": int(sure), "ucret": float(ucret), "uzman": uzman})

    def hizmet_guncelle(self, hizmet_id, ad, sure, ucret, uzman):
        self.hizmetler.update_one({"_id": ObjectId(hizmet_id)},
                                  {"$set": {"ad": ad, "sure": int(sure),
                                            "ucret": float(ucret), "uzman": uzman}})

    def hizmet_sil(self, hizmet_id):
        self.hizmetler.delete_one({"_id": ObjectId(hizmet_id)})

    def hizmet_listele(self):
        return [Hizmet(id=str(d["_id"]), ad=d["ad"], sure=int(d["sure"]),
                       ucret=float(d["ucret"]), uzman=d["uzman"])
                for d in self.hizmetler.find().sort("_id", 1)]

    def hizmet_adlari(self):
        return [d["ad"] for d in self.hizmetler.find().sort("_id", 1)]

    def hizmet_adi_var_mi(self, ad, haric_id=None):
        return self._benzersiz_mi(self.hizmetler, _hizmet_adi, ad, haric_id)

    def hizmet_suresi(self, hizmet_adi):
        try:
            return int(self._ada_gore_bul(self.hizmetler, _hizmet_adi, hizmet_adi)["sure"])
        except ValueError:
            return 30

    def hizmet_randevu_sayisi(self, hizmet_id):
        return self.randevular.count_documents({"hizmet_id": ObjectId(hizmet_id)})

    # ---------------- Personel ----------------
    def personel_ekle(self, ad_soyad, uzmanlik, durum="Aktif"):
        self.personeller.insert_one({"ad_soyad": ad_soyad, "uzmanlik": uzmanlik, "durum": durum})

    def personel_guncelle(self, personel_id, ad_soyad, uzmanlik, durum):
        self.personeller.update_one({"_id": ObjectId(personel_id)},
                                    {"$set": {"ad_soyad": ad_soyad, "uzmanlik": uzmanlik,
                                              "durum": durum}})

    def personel_sil(self, personel_id):
        self.personeller.delete_one({"_id": ObjectId(personel_id)})

    def personel_listele(self):
        return [Personel(id=str(d["_id"]), ad_soyad=d["ad_soyad"],
                         uzmanlik=d["uzmanlik"], durum=d["durum"])
                for d in self.personeller.find().sort("_id", 1)]

    def personel_adlari(self):
        return [d["ad_soyad"] for d in self.personeller.find().sort("_id", 1)]

    def aktif_personel_adlari(self):
        return [d["ad_soyad"] for d in self.personeller.find({"durum": "Aktif"}).sort("_id", 1)]

    def aktif_personel_sayisi(self):
        return self.personeller.count_documents({"durum": "Aktif"})

    def uzmanliklar(self):
        return sorted({d["uzmanlik"] for d in self.personeller.find()})

    def personel_adi_var_mi(self, ad_soyad, haric_id=None):
        return self._benzersiz_mi(self.personeller, _personel_adi, ad_soyad, haric_id)

    def personel_randevu_sayisi(self, personel_id):
        return self.randevular.count_documents({"personel_id": ObjectId(personel_id)})

    def uygun_personel_adlari(self, hizmet_adi):
        """Seçilen hizmeti yapan uzmanlıktaki AKTİF personellerin adları."""
        try:
            hizmet = self._ada_gore_bul(self.hizmetler, _hizmet_adi, hizmet_adi)
        except ValueError:
            return []
        uzman = kucuk(hizmet["uzman"].strip())
        return [d["ad_soyad"] for d in self.personeller.find({"durum": "Aktif"}).sort("_id", 1)
                if kucuk(d["uzmanlik"].strip()) == uzman]

    # ---------------- Randevu ----------------
    def _randevu_belgesi(self, musteri_adi, hizmet_adi, personel_adi, tarih, saat, durum):
        """Ekrandaki isimleri ID'lere çevirip kaydedilecek belgeyi hazırlar."""
        return {
            "musteri_id": self._ada_gore_bul(self.musteriler, _musteri_adi, musteri_adi)["_id"],
            "hizmet_id": self._ada_gore_bul(self.hizmetler, _hizmet_adi, hizmet_adi)["_id"],
            "personel_id": self._ada_gore_bul(self.personeller, _personel_adi, personel_adi)["_id"],
            "tarih": tarih,      # 'yyyy-MM-dd'
            "saat": saat,
            "durum": durum,
        }

    def randevu_ekle(self, musteri_adi, hizmet_adi, personel_adi, tarih, saat, durum):
        self.randevular.insert_one(
            self._randevu_belgesi(musteri_adi, hizmet_adi, personel_adi, tarih, saat, durum))

    def randevu_guncelle(self, randevu_id, musteri_adi, hizmet_adi, personel_adi, tarih, saat, durum):
        belge = self._randevu_belgesi(musteri_adi, hizmet_adi, personel_adi, tarih, saat, durum)
        self.randevular.update_one({"_id": ObjectId(randevu_id)}, {"$set": belge})

    def randevu_sil(self, randevu_id):
        self.randevular.delete_one({"_id": ObjectId(randevu_id)})

    def _randevulari_coz(self, belgeler):
        """Randevudaki ID'leri müşteri, hizmet ve personel adlarıyla eşleştirip Randevu nesneleri üretir."""
        musteriler = {d["_id"]: _musteri_adi(d) for d in self.musteriler.find()}
        hizmetler = {d["_id"]: d for d in self.hizmetler.find()}
        personeller = {d["_id"]: d["ad_soyad"] for d in self.personeller.find()}
        sonuc = []
        for d in belgeler:
            hizmet = hizmetler.get(d["hizmet_id"], {})
            sonuc.append(Randevu(
                id=str(d["_id"]), musteri_id=str(d["musteri_id"]),
                hizmet_id=str(d["hizmet_id"]), personel_id=str(d["personel_id"]),
                tarih=d["tarih"], saat=d["saat"], durum=d["durum"],
                musteri_adi=musteriler.get(d["musteri_id"], "(silinmiş)"),
                hizmet_adi=hizmet.get("ad", "(silinmiş)"),
                personel_adi=personeller.get(d["personel_id"], "(silinmiş)"),
                sure=int(hizmet.get("sure", 30)), ucret=float(hizmet.get("ucret", 0.0))))
        return sonuc

    def randevu_listele(self):
        return self._randevulari_coz(self.randevular.find().sort([("tarih", 1), ("saat", 1)]))

    def personel_gun_randevulari(self, personel_adi, tarih):
        """Bir personelin belirli bir gündeki (iptal edilmemiş) randevuları. tarih: 'yyyy-MM-dd'."""
        try:
            personel = self._ada_gore_bul(self.personeller, _personel_adi, personel_adi)
        except ValueError:
            return []
        belgeler = self.randevular.find({"personel_id": personel["_id"], "tarih": tarih,
                                         "durum": {"$ne": DURUM_IPTAL}})
        return self._randevulari_coz(belgeler)

    # ---------------- Kullanıcılar (giriş) ----------------
    def kullanicilari_hazirla(self):
        """Hiç kullanıcı yoksa örnek yönetici ve resepsiyon kullanıcılarını ekler."""
        if self.kullanicilar.count_documents({}) == 0:
            for kullanici_adi, sifre, ad_soyad, rol in ORNEK_KULLANICILAR:
                tuz, ozet = sifre_ozeti(sifre)
                self.kullanicilar.insert_one({"kullanici_adi": kullanici_adi, "tuz": tuz,
                                              "sifre_ozeti": ozet, "ad_soyad": ad_soyad, "rol": rol})

    def kullanici_dogrula(self, kullanici_adi, sifre):
        """Kullanıcı adı ve şifre doğruysa Kullanici nesnesi, değilse None döner."""
        hedef = _kullanici_anahtari(kullanici_adi)
        for d in self.kullanicilar.find():
            if _kullanici_anahtari(d["kullanici_adi"]) == hedef and sifre_dogru_mu(sifre, d["tuz"], d["sifre_ozeti"]):
                return Kullanici(id=str(d["_id"]), kullanici_adi=d["kullanici_adi"],
                                 ad_soyad=d["ad_soyad"], rol=d["rol"])
        return None

    def hesap_guncelle(self, kullanici_id, ad_soyad, kullanici_adi,
                       mevcut_sifre, yeni_sifre=None):
        """Mevcut şifreyle doğrulayarak kullanıcı hesabını güvenle günceller."""
        belge = self.kullanicilar.find_one({"_id": ObjectId(kullanici_id)})
        if belge is None:
            raise ValueError("Kullanıcı hesabı bulunamadı.")
        if not sifre_dogru_mu(mevcut_sifre, belge["tuz"], belge["sifre_ozeti"]):
            raise ValueError("Mevcut şifre yanlış.")
        ad_soyad = ad_soyad.strip()
        kullanici_adi = kullanici_adi.strip()
        if not ad_soyad or not kullanici_adi:
            raise ValueError("Ad soyad ve kullanıcı adı boş bırakılamaz.")
        if any(_kullanici_anahtari(d["kullanici_adi"]) ==
               _kullanici_anahtari(kullanici_adi) and d["_id"] != belge["_id"]
               for d in self.kullanicilar.find({}, {"kullanici_adi": 1})):
            raise ValueError("Bu kullanıcı adı zaten kullanılıyor.")
        guncel = {"ad_soyad": ad_soyad, "kullanici_adi": kullanici_adi}
        if yeni_sifre is not None:
            if len(yeni_sifre) < 8:
                raise ValueError("Yeni şifre en az 8 karakter olmalı.")
            tuz, ozet = sifre_ozeti(yeni_sifre)
            guncel.update({"tuz": tuz, "sifre_ozeti": ozet})
        self.kullanicilar.update_one({"_id": belge["_id"]}, {"$set": guncel})
        return Kullanici(id=str(belge["_id"]), kullanici_adi=kullanici_adi,
                        ad_soyad=ad_soyad, rol=belge["rol"])

    # ---------------- Örnek veri ----------------
    def ornek_veri_yukle(self):
        """Veritabanı ilk kez kullanılıyorsa örnek (sahte) kayıtlar ekler. Bir kez çalışır."""
        if self.sistem.find_one({"_id": "ornek_veri"}):
            return
        bos = not any(k.count_documents({}) for k in
                      (self.musteriler, self.hizmetler, self.personeller, self.randevular))
        if bos:
            self._ornek_kayitlari_ekle()
        self.sistem.insert_one({"_id": "ornek_veri", "yuklendi": True})

    def _ornek_kayitlari_ekle(self):
        musteri_idleri = [
            self.musteriler.insert_one({"ad": ad, "soyad": soyad, "telefon": telefon}).inserted_id
            for ad, soyad, telefon in [("Ayşe", "Demir", "05551112233"),
                                       ("Elif", "Kaya", "05554445566"),
                                       ("Zeynep", "Arslan", "05557778899")]]
        hizmet_idleri = [
            self.hizmetler.insert_one({"ad": ad, "sure": sure, "ucret": ucret, "uzman": uzman}).inserted_id
            for ad, sure, ucret, uzman in ORNEK_HIZMETLER]
        personel_idleri = [
            self.personeller.insert_one({"ad_soyad": ad, "uzmanlik": uzmanlik, "durum": durum}).inserted_id
            for ad, uzmanlik, durum in [("Nergis Yakışan", "Hair Stylist", "Aktif"),
                                        ("Damla Su", "Lazer Uzmanı", "Aktif"),
                                        ("Buse Aydın", "Nail Artist", "Aktif"),
                                        ("Merve Çelik", "Cilt Bakım Uzmanı", "Aktif"),
                                        ("Selin Kara", "Hair Stylist", "Pasif")]]

        simdi = datetime.now()
        bugun = simdi.date()
        pazartesi = bugun - timedelta(days=bugun.weekday())
        sayac = 0
        for gun, yogunluk in enumerate(GUNLUK_YOGUNLUK):
            tarih = pazartesi + timedelta(days=gun)
            for sira, (_, sure, _, _) in enumerate(ORNEK_HIZMETLER):   # personel sırası = hizmet sırası
                adet = round(yogunluk * (CALISMA_DAKIKASI // (sure + ARA_SURESI)))
                for k in range(adet):
                    dk = 9 * 60 + k * (sure + ARA_SURESI)
                    saat = saat_metni(dk)
                    sayac += 1
                    if sayac % 13 == 7:
                        durum = DURUM_IPTAL
                    elif tarih < bugun or (tarih == bugun and dk < simdi.hour * 60 + simdi.minute):
                        durum = DURUM_TAMAMLANDI
                    else:
                        durum = DURUM_BEKLIYOR
                    self.randevular.insert_one({
                        "musteri_id": musteri_idleri[(gun + sira + k) % len(musteri_idleri)],
                        "hizmet_id": hizmet_idleri[sira], "personel_id": personel_idleri[sira],
                        "tarih": tarih.strftime("%Y-%m-%d"), "saat": saat, "durum": durum})
