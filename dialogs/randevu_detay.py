from PyQt5.QtCore import QDate, QTime
from PyQt5.QtWidgets import QMessageBox

from dialogs.randevu_ekle import RandevuEkle


class RandevuDetay(RandevuEkle):
    GECMIS_YASAK = False   # eski randevunun durumu güncellenebilsin

    def __init__(self, musteriler, hizmetler, personeller, cakisma_kontrol):
        super().__init__(musteriler, hizmetler, personeller, cakisma_kontrol,
                         "ui/randevu_detay.ui")

    def butonlari_bagla(self):
        self.btn_randevu_guncelle.clicked.connect(self.kaydet)
        self.btn_randevu_sil.clicked.connect(self.sil)

    def durum(self):
        return self.cmb_randevu_durum.currentText()

    def doldur(self, bilgiler):
        musteri, hizmet, personel, tarih, saat, durum = bilgiler
        for kutu, deger in ((self.cmb_randevu_musteri, musteri),
                            (self.cmb_randevu_hizmet, hizmet),
                            (self.cmb_randevu_personel, personel)):
            if kutu.findText(deger) == -1:   # sonradan silinmiş/pasif olsa da görünsün
                kutu.addItem(deger)
            kutu.setCurrentText(deger)
        self.date_randevu_tarih.setDate(QDate.fromString(tarih, "dd.MM.yyyy"))
        self.time_randevu_saat.setTime(QTime.fromString(saat, "HH:mm"))
        self.cmb_randevu_durum.setCurrentText(durum)

    def sil(self):
        cevap = QMessageBox.question(None, "Sil", "Bu randevu silinsin mi?")
        if cevap == QMessageBox.Yes:
            self.done(2)   # 2 = silindi