"""İş kuralları ve yardımcı fonksiyonlar.

Bu dosyada arayüz (PyQt) ve veritabanı (MongoDB) yoktur, sadece saf Python vardır.
Çakışma kontrolü, doluluk hesabı, tarih dönüşümleri burada olduğu için
kuralları arayüzü açmadan test etmek mümkündür.
"""
import hashlib
import hmac
import os
from datetime import datetime

ARA_SURESI = 15          # aynı personelin iki randevusu arasındaki en az dakika
CALISMA_DAKIKASI = 600   # bir personelin günlük çalışma süresi (10 saat)

DURUM_BEKLIYOR = "Bekliyor"
DURUM_TAMAMLANDI = "Tamamlandı"
DURUM_IPTAL = "İptal Edildi"

ROL_YONETICI = "Yönetici"
ROL_RESEPSIYON = "Resepsiyon"


def kucuk(yazi):
    """Türkçe harflere dikkat ederek küçük harfe çevirir (İ -> i, I -> ı)."""
    return yazi.replace("İ", "i").replace("I", "ı").lower()


def dakika(saat_metni):
    """'14:30' -> 870 (günün kaçıncı dakikası olduğu)."""
    saat, dk = saat_metni.split(":")
    return int(saat) * 60 + int(dk)


def saat_metni(dk):
    """870 -> '14:30'"""
    return f"{dk // 60:02d}:{dk % 60:02d}"


def tarih_iso(gg_aa_yyyy):
    """'27.12.2026' -> '2026-12-27' (veritabanında bu biçimde saklanır, sıralaması kolaydır)."""
    return datetime.strptime(gg_aa_yyyy, "%d.%m.%Y").strftime("%Y-%m-%d")


def tarih_gorunum(iso):
    """'2026-12-27' -> '27.12.2026' (ekranda bu biçimde gösterilir)."""
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%d.%m.%Y")


def cakisma_mesaji(personel, tarih, saat, sure, mevcutlar, atla_id=None):
    """Aynı personelin o gün başka randevusuyla çakışma ya da ara ihlali varsa uyarı metni döner.

    personel : personelin adı (mesajda gösterilir)
    tarih    : 'gg.aa.yyyy' (mesajda gösterilir)
    saat     : 'SS:dd' yeni randevunun başlangıcı
    sure     : yeni randevunun süresi (dakika)
    mevcutlar: o personelin o günkü diğer randevuları (Randevu nesneleri)
    atla_id  : güncellenen randevunun kendisi kontrole girmesin diye
    Sorun yoksa None döner.
    """
    basla = dakika(saat)
    bitir = basla + sure
    for r in mevcutlar:
        if r.id == atla_id or r.durum == DURUM_IPTAL:
            continue
        basla2 = dakika(r.saat)
        bitir2 = basla2 + r.sure
        if basla < bitir2 and basla2 < bitir:
            return (f"Bu saat dolu.\n\n{personel}, {tarih} günü {r.saat} - {saat_metni(bitir2)} "
                    f"arasında '{r.hizmet_adi}' randevusunda.\n\nLütfen başka bir saat seçin.")
        if basla < bitir2 + ARA_SURESI and basla2 < bitir + ARA_SURESI:
            if basla >= basla2:
                oneri = f"En erken uygun saat: {saat_metni(bitir2 + ARA_SURESI)}"
            else:
                oneri = "Daha erken bir saat seçin."
            return (f"Randevular arasında en az {ARA_SURESI} dakika ara olmalı.\n\n"
                    f"{personel}, {r.saat} - {saat_metni(bitir2)} arasında '{r.hizmet_adi}' "
                    f"randevusunda.\n\n{oneri}")
    return None


def gunluk_doluluk(randevular, tarih, aktif_personel_sayisi):
    """Bir günün doluluk yüzdesi: o günkü randevu dakikaları / (aktif personel x çalışma dakikası)."""
    if aktif_personel_sayisi <= 0:
        return 0
    toplam = sum(r.sure for r in randevular if r.tarih == tarih and r.durum != DURUM_IPTAL)
    return min(100, round(toplam * 100 / (aktif_personel_sayisi * CALISMA_DAKIKASI)))


def sifre_ozeti(sifre, tuz=None):
    """Şifre veritabanında düz yazı olarak saklanmaz; tuzlanmış PBKDF2 özeti saklanır.
    (tuz, özet) çiftini hex metin olarak döndürür."""
    tuz = tuz or os.urandom(16).hex()
    ozet = hashlib.pbkdf2_hmac("sha256", sifre.encode("utf-8"), bytes.fromhex(tuz), 100_000).hex()
    return tuz, ozet


def sifre_dogru_mu(sifre, tuz, ozet):
    return hmac.compare_digest(sifre_ozeti(sifre, tuz)[1], ozet)
