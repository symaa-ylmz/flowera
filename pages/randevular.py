"""Randevular sayfası: listeleme, arama, tarih ve personel filtresi, ekleme, güncelleme, silme."""
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QColor, QFont, QTextCharFormat
from PyQt5.QtWidgets import QCalendarWidget, QMessageBox

from arayuz import satir_ekle, tabloyu_hazirla, ui_yukle
from dialogs.randevu_detay import RandevuDetay
from dialogs.randevu_ekle import RandevuEkle
from kurallar import cakisma_mesaji, kucuk, tarih_gorunum, tarih_iso


class BugunuGosterenTakvim(QCalendarWidget):
    """Filtre takvimi: bugünün ayında açılır, bugünü kalın gösterir, geçmiş tarihler de seçilebilir."""

    def __init__(self, kutu):
        super().__init__()
        self.kutu = kutu
        bicim = QTextCharFormat()
        bicim.setFontWeight(QFont.Bold)
        bicim.setForeground(QColor("#a64d79"))
        self.setDateTextFormat(QDate.currentDate(), bicim)

    def showEvent(self, olay):
        super().showEvent(olay)
        if self.kutu.date() == self.kutu.minimumDate():      # kutuda "Tüm tarihler" yazıyorsa
            bugun = QDate.currentDate()
            self.setCurrentPage(bugun.year(), bugun.month())


class RandevularSayfasi:
    def __init__(self, pencere, db):
        self.pencere = pencere
        self.db = db
        self.randevular = []                        # tablodaki satırlarla aynı sırada
        self.widget = ui_yukle("ui/randevular.ui")
        self.tablo = self.widget.table_randevular
        tabloyu_hazirla(self.tablo)
        self.tablo.horizontalHeader().setStretchLastSection(True)

        tarih_kutusu = self.widget.date_randevu_filtre
        tarih_kutusu.setCalendarWidget(BugunuGosterenTakvim(tarih_kutusu))

        self.widget.btn_yeni_randevu.clicked.connect(self.yeni_randevu)
        self.tablo.cellDoubleClicked.connect(self.detay)
        self.widget.txt_randevu_ara.textChanged.connect(self.filtrele)
        tarih_kutusu.dateChanged.connect(self.filtrele)
        self.widget.cmb_randevu_personel_filtre.currentIndexChanged.connect(self.filtrele)
        self.widget.btn_randevu_filtre_temizle.clicked.connect(self.filtreleri_temizle)

    # ---------------- Listeleme ve filtreleme ----------------
    def yenile(self):
        self.randevular = self.db.randevu_listele()
        self.tablo.setRowCount(0)
        for r in self.randevular:
            satir_ekle(self.tablo, [r.musteri_adi, r.hizmet_adi, r.personel_adi,
                                    tarih_gorunum(r.tarih), r.saat, r.durum])
        self._personel_filtresini_doldur()

    def _personel_filtresini_doldur(self):
        kutu = self.widget.cmb_randevu_personel_filtre
        secili = kutu.currentText()
        kutu.blockSignals(True)
        kutu.clear()
        kutu.addItem("Tüm personel")
        kutu.addItems(self.db.personel_adlari())
        kutu.setCurrentIndex(max(kutu.findText(secili), 0))
        kutu.blockSignals(False)
        self.filtrele()

    def filtrele(self):
        """Arama, tarih ve personel filtreleri birlikte çalışır."""
        aranan = kucuk(self.widget.txt_randevu_ara.text())
        tarih_kutusu = self.widget.date_randevu_filtre
        tum_tarihler = tarih_kutusu.date() == tarih_kutusu.minimumDate()
        tarih = tarih_kutusu.date().toString("yyyy-MM-dd")
        kutu = self.widget.cmb_randevu_personel_filtre
        personel = kutu.currentText() if kutu.currentIndex() > 0 else ""

        for satir, r in enumerate(self.randevular):
            uygun = any(aranan in kucuk(m) for m in (r.musteri_adi, r.hizmet_adi, r.personel_adi))
            if not tum_tarihler and r.tarih != tarih:
                uygun = False
            if personel and r.personel_adi != personel:
                uygun = False
            self.tablo.setRowHidden(satir, not uygun)

    def filtreleri_temizle(self):
        self.widget.txt_randevu_ara.clear()
        tarih_kutusu = self.widget.date_randevu_filtre
        tarih_kutusu.setDate(tarih_kutusu.minimumDate())
        self.widget.cmb_randevu_personel_filtre.setCurrentIndex(0)

    # ---------------- Kurallar ----------------
    def cakisma_kontrol(self, bilgiler, atla_id=None):
        """Randevu penceresinin kaydet butonu bunu çağırır. Sorun varsa uyarı metni, yoksa None döner."""
        musteri, hizmet, personel, tarih, saat, durum = bilgiler
        if durum == "İptal Edildi":
            return None
        sure = self.db.hizmet_suresi(hizmet)
        mevcutlar = self.db.personel_gun_randevulari(personel, tarih_iso(tarih))
        return cakisma_mesaji(personel, tarih, saat, sure, mevcutlar, atla_id)

    @staticmethod
    def _alanlar(bilgiler):
        """Penceredeki [müşteri, hizmet, personel, tarih(gg.aa.yyyy), saat, durum] listesini
        veritabanına yazılacak biçime (tarih yyyy-MM-dd) çevirir."""
        musteri, hizmet, personel, tarih, saat, durum = bilgiler
        return musteri, hizmet, personel, tarih_iso(tarih), saat, durum

    # ---------------- Ekleme, güncelleme, silme ----------------
    def yeni_randevu(self):
        if not (self.db.musteri_adlari() and self.db.hizmet_adlari() and self.db.aktif_personel_adlari()):
            QMessageBox.information(
                self.pencere, "Eksik kayıt",
                "Randevu için önce en az bir müşteri, hizmet ve aktif personel eklemelisiniz.")
            return
        dialog = RandevuEkle(self.db.musteri_adlari(), self.db.hizmet_adlari(),
                             self.db.uygun_personel_adlari, self.cakisma_kontrol)
        if dialog.exec_():
            try:
                self.db.randevu_ekle(*self._alanlar(dialog.bilgiler()))
            except ValueError as hata:
                QMessageBox.warning(self.pencere, "Kaydedilemedi", str(hata))
            self.yenile()

    def detay(self, satir, sutun):
        r = self.randevular[satir]
        dialog = RandevuDetay(self.db.musteri_adlari(), self.db.hizmet_adlari(),
                              self.db.uygun_personel_adlari,
                              lambda bilgiler: self.cakisma_kontrol(bilgiler, r.id))
        dialog.doldur([r.musteri_adi, r.hizmet_adi, r.personel_adi,
                       tarih_gorunum(r.tarih), r.saat, r.durum])

        sonuc = dialog.exec_()
        if sonuc == 2:                              # Sil
            self.db.randevu_sil(r.id)
        elif sonuc == 1:                            # Güncelle
            try:
                self.db.randevu_guncelle(r.id, *self._alanlar(dialog.bilgiler()))
            except ValueError as hata:
                QMessageBox.warning(self.pencere, "Kaydedilemedi", str(hata))
        self.yenile()
