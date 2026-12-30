"""Hizmet ve Personel sayfası: iki tablo, ekleme, güncelleme ve silme."""
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem

from arayuz import satir_ekle, tabloyu_hazirla, ui_yukle
from dialogs.hizmet_detay import HizmetDetay
from dialogs.hizmet_ekle import HizmetEkle
from dialogs.personel_detay import PersonelDetay
from dialogs.personel_ekle import PersonelEkle


class HizmetPersonelSayfasi:
    def __init__(self, pencere, db):
        self.pencere = pencere
        self.db = db
        self.hizmetler = []                         # tablolardaki satırlarla aynı sırada
        self.personeller = []
        self.duzenleyebilir = True                  # Resepsiyon rolünde False olur
        self.widget = ui_yukle("ui/hizmet_personel.ui")
        self.tablo_h = self.widget.table_hizmetler
        self.tablo_p = self.widget.table_personeller
        tabloyu_hazirla(self.tablo_h)
        tabloyu_hazirla(self.tablo_p)

        if self.tablo_h.columnCount() < 4:          # 4. sütun: hizmeti yapan uzman
            self.tablo_h.setColumnCount(4)
            self.tablo_h.setHorizontalHeaderItem(3, QTableWidgetItem("Yapan Uzman"))

        self.widget.btn_yeni_hizmet.clicked.connect(self.yeni_hizmet)
        self.widget.btn_yeni_personel.clicked.connect(self.yeni_personel)
        self.tablo_h.cellDoubleClicked.connect(self.hizmet_detay)
        self.tablo_p.cellDoubleClicked.connect(self.personel_detay)

    def yetki_ayarla(self, duzenleyebilir):
        """Yönetici ekleyip güncelleyebilir; resepsiyon sadece görüntüler."""
        self.duzenleyebilir = duzenleyebilir
        self.widget.btn_yeni_hizmet.setVisible(duzenleyebilir)
        self.widget.btn_yeni_personel.setVisible(duzenleyebilir)

    def yenile(self):
        self.hizmetler = self.db.hizmet_listele()
        self.personeller = self.db.personel_listele()
        self.tablo_h.setRowCount(0)
        for h in self.hizmetler:
            satir_ekle(self.tablo_h, [h.ad, h.sure, f"{h.ucret:.2f}", h.uzman])
        self.tablo_p.setRowCount(0)
        for p in self.personeller:
            satir_ekle(self.tablo_p, [p.ad_soyad, p.uzmanlik, p.durum])

    def _uyar(self, baslik, mesaj):
        QMessageBox.warning(self.pencere, baslik, mesaj)

    # ---------------- Hizmet ----------------
    def yeni_hizmet(self):
        uzmanliklar = self.db.uzmanliklar()
        if not uzmanliklar:
            QMessageBox.information(self.pencere, "Eksik kayıt",
                                    "Hizmet eklemeden önce en az bir personel eklemelisiniz.")
            return
        dialog = HizmetEkle(uzmanliklar)
        if dialog.exec_():
            ad, sure, ucret, uzman = dialog.bilgiler()
            if self.db.hizmet_adi_var_mi(ad):
                self._uyar("Kayıt var", "Bu isimde bir hizmet zaten kayıtlı.")
                return
            self.db.hizmet_ekle(ad, sure, ucret, uzman)
            self.yenile()

    def hizmet_detay(self, satir, sutun):
        if not self.duzenleyebilir:
            return
        h = self.hizmetler[satir]
        dialog = HizmetDetay(self.db.uzmanliklar())
        dialog.doldur(h.ad, str(h.sure), f"{h.ucret:.2f}", h.uzman)

        sonuc = dialog.exec_()
        if sonuc == 2:                              # Sil
            sayi = self.db.hizmet_randevu_sayisi(h.id)
            if sayi:
                self._uyar("Silinemiyor", f"'{h.ad}' hizmeti için {sayi} randevu kayıtlı.\n"
                                          "Önce bu randevuları silmelisiniz.")
                return
            self.db.hizmet_sil(h.id)
        elif sonuc == 1:                            # Güncelle
            ad, sure, ucret, uzman = dialog.bilgiler()
            if self.db.hizmet_adi_var_mi(ad, haric_id=h.id):
                self._uyar("Kayıt var", "Bu isimde bir hizmet zaten kayıtlı.")
                return
            self.db.hizmet_guncelle(h.id, ad, sure, ucret, uzman)
        self.yenile()

    # ---------------- Personel ----------------
    def yeni_personel(self):
        dialog = PersonelEkle()
        if dialog.exec_():
            ad_soyad = dialog.txt_personel_ad_soyad.text().strip()
            uzmanlik = dialog.txt_personel_uzmanlik.text().strip()
            if self.db.personel_adi_var_mi(ad_soyad):
                self._uyar("Kayıt var", "Bu isimde bir personel zaten kayıtlı.")
                return
            self.db.personel_ekle(ad_soyad, uzmanlik, "Aktif")
            self.yenile()

    def personel_detay(self, satir, sutun):
        if not self.duzenleyebilir:
            return
        p = self.personeller[satir]
        dialog = PersonelDetay()
        dialog.doldur(p.ad_soyad, p.uzmanlik, p.durum)

        sonuc = dialog.exec_()
        if sonuc == 2:                              # Sil
            sayi = self.db.personel_randevu_sayisi(p.id)
            if sayi:
                self._uyar("Silinemiyor", f"{p.ad_soyad} adına {sayi} randevu kayıtlı.\n"
                                          "Önce bu randevuları silmelisiniz (ya da personeli Pasif yapın).")
                return
            self.db.personel_sil(p.id)
        elif sonuc == 1:                            # Güncelle
            ad_soyad, uzmanlik, durum = dialog.bilgiler()
            if self.db.personel_adi_var_mi(ad_soyad, haric_id=p.id):
                self._uyar("Kayıt var", "Bu isimde bir personel zaten kayıtlı.")
                return
            self.db.personel_guncelle(p.id, ad_soyad, uzmanlik, durum)
        self.yenile()
