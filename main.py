"""Flowera - Güzellik Merkezi Randevu ve Müşteri Takip Sistemi (başlangıç dosyası)."""
import os
import sys

import PyQt5
from PyQt5.QtCore import QCoreApplication
from PyQt5.QtWidgets import QApplication, QMessageBox, QStackedWidget

from arayuz import kullanici_paneli_ekle, pencereyi_olceklendir, ui_yukle
from database.veritabani import VeriTabaniYoneticisi
from dialogs.giris import GirisPenceresi
from dialogs.hesap_ayarlari import HesapAyarlari
from kurallar import ROL_YONETICI
from pages.ana_sayfa import AnaSayfa
from pages.hizmet_personel import HizmetPersonelSayfasi
from pages.musteriler import MusterilerSayfasi
from pages.randevular import RandevularSayfasi
from hava_durumu import HavaDurumu

# Pencere büyüyünce (tam ekran) içeriğin de büyümesi için True bırakın.
# False yaparsanız pencere tasarlanan boyutunda kalır.
ICERIGI_OLCEKLE = True


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))     # ui/ klasörü her yerden bulunsun
    # Qt eklentilerinin yerini göster
    QCoreApplication.addLibraryPath(
        os.path.join(os.path.dirname(PyQt5.__file__), "Qt5", "plugins"))
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)    # giriş penceresi kapanınca uygulama kendiliğinden bitmesin

    try:
        db = VeriTabaniYoneticisi()
    except Exception as hata:
        QMessageBox.critical(
            None, "Veritabanına bağlanılamadı",
            "MongoDB'ye bağlanılamadı.\n\nMongoDB'nin çalıştığından emin olun "
            "(varsayılan adres: mongodb://localhost:27017).\n\n"
            f"Ayrıntı: {hata}")
        return 1
    db.ornek_veri_yukle()          # veritabanı ilk kez kullanılıyorsa örnek kayıtlar eklenir
    db.kullanicilari_hazirla()     # hiç kullanıcı yoksa örnek kullanıcılar eklenir

    pencere = ui_yukle("ui/ana_pencere.ui")

    # Sayfalar
    ana = AnaSayfa(pencere, db)
    randevular = RandevularSayfasi(pencere, db)
    musteriler = MusterilerSayfasi(pencere, db)
    hizmet_personel = HizmetPersonelSayfasi(pencere, db)
    sayfa_listesi = [ana, randevular, musteriler, hizmet_personel]

    # Sayfa yığını: menüdeki butonlar sağ taraftaki sayfayı değiştirir
    icerik = ana.widget
    sayfalar = QStackedWidget(icerik.parentWidget())
    sayfalar.setGeometry(icerik.geometry())
    for sayfa in sayfa_listesi:
        sayfalar.addWidget(sayfa.widget)

    butonlar = [pencere.btn_ana_sayfa, pencere.btn_randevular,
                pencere.btn_musteriler, pencere.btn_hizmet_personel]
    for sira, buton in enumerate(butonlar):
        buton.clicked.connect(lambda _, i=sira: sayfalar.setCurrentIndex(i))

    # Bir sayfaya geçilince o sayfanın verileri veritabanından tazelenir
    sayfalar.currentChanged.connect(lambda i: sayfa_listesi[i].yenile())

    # ---------------- Oturum (giriş / çıkış) ----------------
    aktif_kullanici = {"deger": None}
    def giris_yap():
        """Giriş penceresini açar. Başarılıysa kullanıcıya göre yetkileri ayarlar."""
        giris = GirisPenceresi(db)
        if not giris.exec_():
            return False
        kullanici = giris.kullanici
        aktif_kullanici["deger"] = kullanici
        kullanici_etiketi.setText(f"{kullanici.ad_soyad}\n{kullanici.rol}")
        yonetici = kullanici.rol == ROL_YONETICI
        ana.yetki_ayarla(yonetici)                  # günlük gelir kartını sadece yönetici görür
        hizmet_personel.yetki_ayarla(yonetici)      # hizmet ve personeli sadece yönetici düzenler
        sayfalar.setCurrentIndex(0)
        for sayfa in sayfa_listesi:
            sayfa.yenile()
        return True

    def cikis_yap():
        app.setQuitOnLastWindowClosed(False)
        pencere.hide()
        basarili = giris_yap()
        app.setQuitOnLastWindowClosed(True)
        if basarili:
            pencere.showMaximized()
        else:
            app.quit()

    def hesap_ayarlari_ac():
        kullanici = aktif_kullanici["deger"]
        if kullanici is None:
            return
        dialog = HesapAyarlari(db, kullanici, pencere)
        if dialog.exec_() and dialog.guncel_kullanici is not None:
            aktif_kullanici["deger"] = dialog.guncel_kullanici
            yeni = dialog.guncel_kullanici
            kullanici_etiketi.setText(f"{yeni.ad_soyad}\n{yeni.rol}")

    kullanici_etiketi = kullanici_paneli_ekle(ana.widget, cikis_yap, hesap_ayarlari_ac)
    hava_durumu = HavaDurumu(pencere.frame_menu)

    if ICERIGI_OLCEKLE:
        pencereyi_olceklendir(pencere)

    if not giris_yap():
        return 0
    pencere.showMaximized()
    app.setQuitOnLastWindowClosed(True)
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
