"""Müşteriler sayfası: listeleme, arama, ekleme, güncelleme ve silme."""
from PyQt5.QtWidgets import QMessageBox

from arayuz import satir_ekle, tabloyu_hazirla, ui_yukle
from dialogs.musteri_detay import MusteriDetay
from dialogs.musteri_ekle import MusteriEkle
from kurallar import kucuk


class MusterilerSayfasi:
    def __init__(self, pencere, db):
        self.pencere = pencere
        self.db = db
        self.musteriler = []                       # tablodaki satırlarla aynı sırada
        self.widget = ui_yukle("ui/musteriler.ui")
        self.tablo = self.widget.table_musteriler
        tabloyu_hazirla(self.tablo)

        self.widget.btn_yeni_musteri.clicked.connect(self.yeni_musteri)
        self.widget.txt_musteri_ara.textChanged.connect(self.ara)
        self.tablo.cellDoubleClicked.connect(self.detay)

    def yenile(self):
        self.musteriler = self.db.musteri_listele()
        self.tablo.setRowCount(0)
        for m in self.musteriler:
            satir_ekle(self.tablo, [m.ad_soyad, m.telefon, m.son_hizmet, m.son_randevu])
        self.ara()

    def ara(self):
        aranan = kucuk(self.widget.txt_musteri_ara.text())
        for satir, m in enumerate(self.musteriler):
            gizle = aranan not in kucuk(m.ad_soyad) and aranan not in m.telefon
            self.tablo.setRowHidden(satir, gizle)

    def _kayit_cakisiyor(self, ad, soyad, telefon, haric_id=None):
        if self.db.musteri_adi_var_mi(ad, soyad, haric_id):
            QMessageBox.warning(self.pencere, "Kayıt var",
                                "Aynı ad ve soyada sahip bir müşteri zaten kayıtlı.")
            return True
        if self.db.telefon_var_mi(telefon, haric_id):
            QMessageBox.warning(self.pencere, "Kayıt var",
                                "Bu telefon numarası başka bir müşteriye ait.")
            return True
        return False

    def yeni_musteri(self):
        dialog = MusteriEkle()
        if dialog.exec_():
            ad = dialog.txt_ad.text().strip()
            soyad = dialog.txt_soyad.text().strip()
            telefon = dialog.txt_telefon.text().replace(" ", "")
            if self._kayit_cakisiyor(ad, soyad, telefon):
                return
            self.db.musteri_ekle(ad, soyad, telefon)
            self.yenile()

    def detay(self, satir, sutun):
        m = self.musteriler[satir]
        dialog = MusteriDetay()
        dialog.txt_ad.setText(m.ad)
        dialog.txt_soyad.setText(m.soyad)
        dialog.txt_telefon.setText(m.telefon)

        sonuc = dialog.exec_()
        if sonuc == 2:                              # Sil
            self._sil(m)
        elif sonuc == 1:                            # Güncelle
            ad = dialog.txt_ad.text().strip()
            soyad = dialog.txt_soyad.text().strip()
            telefon = dialog.txt_telefon.text().replace(" ", "")
            if self._kayit_cakisiyor(ad, soyad, telefon, haric_id=m.id):
                return
            self.db.musteri_guncelle(m.id, ad, soyad, telefon)
        self.yenile()

    def _sil(self, m):
        sayi = self.db.musteri_randevu_sayisi(m.id)
        if sayi:
            QMessageBox.warning(self.pencere, "Silinemiyor",
                                f"{m.ad_soyad} adına {sayi} randevu kayıtlı.\n"
                                "Önce bu randevuları silmelisiniz.")
            return
        self.db.musteri_sil(m.id)
