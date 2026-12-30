from PyQt5.QtWidgets import QMessageBox

from dialogs.hizmet_ekle import HizmetEkle


class HizmetDetay(HizmetEkle):
    def __init__(self, uzmanliklar):
        super().__init__(uzmanliklar, "ui/hizmet_detay.ui")

    def butonlari_bagla(self):
        self.btn_hizmet_guncelle.clicked.connect(self.kaydet)
        self.btn_hizmet_sil.clicked.connect(self.sil)

    def doldur(self, ad, sure, ucret, uzmanlik):
        self.txt_hizmet_adi.setText(ad)
        self.txt_hizmet_sure.setText(sure)
        self.txt_hizmet_ucret.setText(ucret)
        if uzmanlik and self.cmb_hizmet_uzmanlik.findText(uzmanlik) == -1:
            self.cmb_hizmet_uzmanlik.addItem(uzmanlik)
        self.cmb_hizmet_uzmanlik.setCurrentText(uzmanlik)

    def sil(self):
        if QMessageBox.question(self, "Sil", "Bu hizmet silinsin mi?") == QMessageBox.Yes:
            self.done(2)   # 2 = silindi