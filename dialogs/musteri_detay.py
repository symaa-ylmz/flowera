from PyQt5.QtWidgets import QMessageBox

from dialogs.musteri_ekle import MusteriEkle


class MusteriDetay(MusteriEkle):
    def __init__(self):
        super().__init__("ui/musteri_detay.ui")

    def butonlari_bagla(self):
        self.btn_musteri_guncelle.clicked.connect(self.kaydet)
        self.btn_sil.clicked.connect(self.sil)

    def sil(self):
        cevap = QMessageBox.question(self, "Sil", "Bu müşteri silinsin mi?")
        if cevap == QMessageBox.Yes:
            self.done(2)   # 2 = silindi