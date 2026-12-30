import re
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QMessageBox


class HizmetEkle(QDialog):
    def __init__(self, uzmanliklar, dosya="ui/hizmet_ekle.ui"):
        super().__init__()
        yol = Path(dosya)
        metin = yol.read_text(encoding="utf-8")
        yol.write_text(re.sub(r"(\w+)::\w+::(\w+)", r"\1::\2", metin), encoding="utf-8")
        uic.loadUi(str(yol), self)

        self.cmb_hizmet_uzmanlik.clear()
        self.cmb_hizmet_uzmanlik.addItem("Uzman seçiniz")
        self.cmb_hizmet_uzmanlik.addItems(uzmanliklar)
        self.butonlari_bagla()

    def butonlari_bagla(self):
        self.btn_hizmet_iptal.clicked.connect(self.reject)
        self.btn_hizmet_kaydet.clicked.connect(self.kaydet)

    def ucret(self):
        try:
            return float(self.txt_hizmet_ucret.text().replace(",", "."))
        except ValueError:
            return 0

    def kaydet(self):
        sure = self.txt_hizmet_sure.text().strip()
        if not self.txt_hizmet_adi.text().strip():
            hata = "Lütfen hizmet adını yazın."
        elif not sure.isdigit() or int(sure) <= 0:
            hata = "Süre, 0'dan büyük bir tam sayı olmalı."
        elif self.ucret() <= 0:
            hata = "Ücret, 0'dan büyük bir sayı olmalı."
        elif self.cmb_hizmet_uzmanlik.currentIndex() <= 0:
            hata = "Lütfen hizmeti yapan uzmanlık alanını seçin."
        else:
            return self.accept()
        QMessageBox.warning(self, "Eksik veya hatalı bilgi", hata)

    def bilgiler(self):
        return [self.txt_hizmet_adi.text().strip(),
                str(int(self.txt_hizmet_sure.text())),
                f"{self.ucret():.2f}",
                self.cmb_hizmet_uzmanlik.currentText()]
