import re
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QMessageBox


class MusteriEkle(QDialog):
    def __init__(self, dosya="ui/musteri_ekle.ui"):
        super().__init__()
        yol = Path(dosya)
        metin = yol.read_text(encoding="utf-8")
        yol.write_text(re.sub(r"(\w+)::\w+::(\w+)", r"\1::\2", metin), encoding="utf-8")
        uic.loadUi(str(yol), self)
        self.butonlari_bagla()

    def butonlari_bagla(self):
        self.btn_iptal.clicked.connect(self.reject)
        self.btn_musteri_kaydet.clicked.connect(self.kaydet)

    def kaydet(self):
        ad = self.txt_ad.text().strip()
        soyad = self.txt_soyad.text().strip()
        telefon = self.txt_telefon.text().replace(" ", "")

        if not ad or not soyad or not telefon:
            QMessageBox.warning(self, "Eksik bilgi", "Lütfen tüm alanları doldurun.")
        elif not (telefon.isdigit() and len(telefon) == 11 and telefon.startswith("05")):
            QMessageBox.warning(self, "Hatalı telefon", "Telefon 05 ile başlayan 11 rakam olmalı.")
        else:
            self.accept()