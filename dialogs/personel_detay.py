from PyQt5.QtWidgets import QMessageBox

from dialogs.personel_ekle import PersonelEkle


class PersonelDetay(PersonelEkle):
    def __init__(self):
        super().__init__("ui/personel_detay.ui")

    def butonlari_bagla(self):
        self.btn_personel_guncelle.clicked.connect(self.kaydet)
        self.btn_personel_sil.clicked.connect(self.sil)

    def doldur(self, ad, uzmanlik, durum):
        self.txt_personel_ad_soyad.setText(ad)
        self.txt_personel_uzmanlik.setText(uzmanlik)
        self.cmb_personel_durum.setCurrentText(durum)

    def bilgiler(self):
        return [self.txt_personel_ad_soyad.text().strip(),
                self.txt_personel_uzmanlik.text().strip(),
                self.cmb_personel_durum.currentText()]

    def sil(self):
        if QMessageBox.question(self, "Sil", "Bu personel silinsin mi?") == QMessageBox.Yes:
            self.done(2)   # 2 = silindi