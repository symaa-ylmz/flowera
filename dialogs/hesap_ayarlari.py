"""Flowera hesap ayarları: mevcut şifreyle doğrulanan profil değişiklikleri."""
from PyQt5.QtWidgets import (QDialog, QFormLayout, QHBoxLayout, QLabel,
                             QLineEdit, QMessageBox, QPushButton, QVBoxLayout)
from dialogs.giris import STIL


class HesapAyarlari(QDialog):
    def __init__(self, db, kullanici, parent=None):
        super().__init__(parent)
        self.db = db
        self.kullanici = kullanici
        self.guncel_kullanici = None
        self.setWindowTitle("Flowera - Hesap Ayarları")
        self.setMinimumWidth(430)
        self.setStyleSheet(STIL)
        yerlesim = QVBoxLayout(self)
        baslik = QLabel("Hesap Ayarları")
        baslik.setStyleSheet("font-size: 18pt; color: #a64d79;")
        yerlesim.addWidget(baslik)
        form = QFormLayout()
        self.ad = QLineEdit(kullanici.ad_soyad)
        self.kullanici_adi = QLineEdit(kullanici.kullanici_adi)
        self.mevcut = QLineEdit()
        self.mevcut.setEchoMode(QLineEdit.Password)
        self.yeni = QLineEdit()
        self.yeni.setEchoMode(QLineEdit.Password)
        self.tekrar = QLineEdit()
        self.tekrar.setEchoMode(QLineEdit.Password)
        for etiket, alan in (("Ad Soyad", self.ad), ("Kullanıcı Adı", self.kullanici_adi),
                             ("Mevcut Şifre", self.mevcut), ("Yeni Şifre", self.yeni),
                             ("Yeni Şifre Tekrar", self.tekrar)):
            form.addRow(etiket, alan)
        yerlesim.addLayout(form)
        bilgi = QLabel("Değişiklikleri kaydetmek için mevcut şifreni gir. "
                       "Şifre değiştirmeyeceksen yeni şifre alanlarını boş bırak.")
        bilgi.setWordWrap(True)
        yerlesim.addWidget(bilgi)
        dugmeler = QHBoxLayout()
        kaydet = QPushButton("Kaydet")
        iptal = QPushButton("İptal")
        dugmeler.addWidget(kaydet)
        dugmeler.addWidget(iptal)
        yerlesim.addLayout(dugmeler)
        kaydet.clicked.connect(self.kaydet)
        iptal.clicked.connect(self.reject)

    def kaydet(self):
        if not self.mevcut.text():
            QMessageBox.warning(self, "Eksik Bilgi", "Mevcut şifreni gir.")
            return
        if self.yeni.text() != self.tekrar.text():
            QMessageBox.warning(self, "Hata", "Yeni şifreler eşleşmiyor.")
            return
        yeni_sifre = self.yeni.text() if self.yeni.text() else None
        try:
            self.guncel_kullanici = self.db.hesap_guncelle(
                self.kullanici.id, self.ad.text(), self.kullanici_adi.text(),
                self.mevcut.text(), yeni_sifre)
        except ValueError as hata:
            QMessageBox.warning(self, "Hesap Güncellenemedi", str(hata))
            return
        except Exception as hata:
            QMessageBox.critical(self, "Veritabanı Hatası", str(hata))
            return
        QMessageBox.information(self, "Başarılı", "Hesap bilgileri güncellendi.")
        self.accept()
