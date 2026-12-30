import re
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtCore import QDate, QDateTime, QTime
from PyQt5.QtWidgets import QDialog, QMessageBox


class RandevuEkle(QDialog):
    GECMIS_YASAK = True   # yeni randevu geçmiş tarihe verilemez

    def __init__(self, musteriler, hizmetler, personel_getir, cakisma_kontrol,
                 dosya="ui/randevu_ekle.ui"):
        super().__init__()
        yol = Path(dosya)
        metin = yol.read_text(encoding="utf-8")
        yol.write_text(re.sub(r"(\w+)::\w+::(\w+)", r"\1::\2", metin), encoding="utf-8")
        uic.loadUi(str(yol), self)

        self.personel_getir = personel_getir
        self.cakisma_kontrol = cakisma_kontrol
        self.kutuyu_doldur(self.cmb_randevu_musteri, "Müşteri seçiniz", musteriler)
        self.kutuyu_doldur(self.cmb_randevu_hizmet, "Hizmet seçiniz", hizmetler)
        self.personelleri_guncelle()
        self.date_randevu_tarih.setDate(QDate.currentDate())
        if self.GECMIS_YASAK:
            self.date_randevu_tarih.setMinimumDate(QDate.currentDate())
        self.time_randevu_saat.setTime(QTime(9, 0))
        self.cmb_randevu_hizmet.currentIndexChanged.connect(self.personelleri_guncelle)
        self.butonlari_bagla()

    @staticmethod
    def kutuyu_doldur(kutu, baslik, liste):
        kutu.clear()
        kutu.addItem(baslik)
        kutu.addItems(liste)

    def personelleri_guncelle(self):
        # Sadece seçilen hizmeti yapan aktif personeller listelenir
        if self.cmb_randevu_hizmet.currentIndex() <= 0:
            self.kutuyu_doldur(self.cmb_randevu_personel, "Önce hizmet seçiniz", [])
        else:
            liste = self.personel_getir(self.cmb_randevu_hizmet.currentText())
            baslik = "Personel seçiniz" if liste else "Bu hizmeti yapan aktif personel yok"
            self.kutuyu_doldur(self.cmb_randevu_personel, baslik, liste)

    def butonlari_bagla(self):
        self.btn_randevu_iptal.clicked.connect(self.reject)
        self.btn_randevu_kaydet.clicked.connect(self.kaydet)

    def durum(self):
        return "Bekliyor"

    def bilgiler(self):
        return [
            self.cmb_randevu_musteri.currentText(),
            self.cmb_randevu_hizmet.currentText(),
            self.cmb_randevu_personel.currentText(),
            self.date_randevu_tarih.date().toString("dd.MM.yyyy"),
            self.time_randevu_saat.time().toString("HH:mm"),
            self.durum(),
        ]

    def hata_mesaji(self):
        if self.cmb_randevu_musteri.currentIndex() <= 0:
            return "Lütfen bir müşteri seçin."
        if self.cmb_randevu_hizmet.currentIndex() <= 0:
            return "Lütfen bir hizmet seçin."
        if self.cmb_randevu_personel.currentIndex() <= 0:
            if self.cmb_randevu_personel.count() == 1:
                return "Bu hizmeti yapan aktif bir personel yok."
            return "Lütfen bir personel seçin."
        if self.GECMIS_YASAK:
            secilen = QDateTime(self.date_randevu_tarih.date(), self.time_randevu_saat.time())
            if secilen < QDateTime.currentDateTime():
                return "Geçmiş bir tarih veya saate randevu verilemez."
        return self.cakisma_kontrol(self.bilgiler())   # çakışma varsa mesaj, yoksa None

    def kaydet(self):
        hata = self.hata_mesaji()
        if hata:
            QMessageBox.warning(None, "Randevu kaydedilemedi", hata)
        else:
            self.accept()