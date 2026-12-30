import re
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QMessageBox


class PersonelEkle(QDialog):
    def __init__(self, dosya="ui/personel_ekle.ui"):
        super().__init__()
        yol = Path(dosya)
        metin = yol.read_text(encoding="utf-8")
        yol.write_text(re.sub(r"(\w+)::\w+::(\w+)", r"\1::\2", metin), encoding="utf-8")
        uic.loadUi(str(yol), self)
        self.butonlari_bagla()

    def butonlari_bagla(self):
        self.btn_personel_iptal.clicked.connect(self.reject)
        self.btn_personel_kaydet.clicked.connect(self.kaydet)

    def kaydet(self):
        if not self.txt_personel_ad_soyad.text().strip():
            QMessageBox.warning(self, "Eksik bilgi", "Lütfen personelin adını ve soyadını yazın.")
        elif not self.txt_personel_uzmanlik.text().strip():
            QMessageBox.warning(self, "Eksik bilgi", "Lütfen uzmanlık alanını yazın.")
        else:
            self.accept()