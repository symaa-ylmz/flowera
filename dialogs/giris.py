"""Giriş penceresi: kullanıcı adı ve şifre sorar, doğruysa kullanıcıyı verir."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout

STIL = """
QDialog { background-color: #fbe8f0; }
QLabel { color: #8e3a68; font-weight: bold; font-size: 10pt; }
QLabel#marka { color: #a64d79; font-size: 34pt; font-family: 'Segoe Script', 'Brush Script MT', cursive; }
QLabel#alt_marka { color: #a64d79; font-size: 8pt; letter-spacing: 3px; }
QLabel#hata { color: #c0392b; font-size: 9pt; }
QLineEdit { background-color: #fff8fb; border: 1px solid #e8b4cc; border-radius: 10px;
            padding: 8px 12px; color: #8e3a68; font-size: 10pt; }
QLineEdit:focus { border: 2px solid #a64d79; }
QPushButton { background-color: #e8b4cc; color: #8e3a68; border: 1px solid #e0a3bf;
              border-radius: 10px; padding: 10px; font-weight: bold; font-size: 10pt; }
QPushButton:hover { background-color: #dca0bb; }
"""


class GirisPenceresi(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.kullanici = None            # giriş başarılıysa Kullanici nesnesi
        self.setWindowTitle("Flowera - Giriş")
        self.setFixedSize(420, 500)
        self.setStyleSheet(STIL)

        marka = QLabel("Flowera")
        marka.setObjectName("marka")
        marka.setAlignment(Qt.AlignCenter)
        alt_marka = QLabel("FLOWER BEAUTY CENTER")
        alt_marka.setObjectName("alt_marka")
        alt_marka.setAlignment(Qt.AlignCenter)

        self.txt_kullanici = QLineEdit()
        self.txt_kullanici.setPlaceholderText("Kullanıcı adınızı giriniz")
        self.txt_sifre = QLineEdit()
        self.txt_sifre.setPlaceholderText("Şifrenizi giriniz")
        self.txt_sifre.setEchoMode(QLineEdit.Password)
        self.lbl_hata = QLabel("")
        self.lbl_hata.setObjectName("hata")
        self.lbl_hata.setAlignment(Qt.AlignCenter)
        self.btn_giris = QPushButton("Giriş Yap")
        self.btn_giris.setCursor(Qt.PointingHandCursor)

        yerlesim = QVBoxLayout(self)
        yerlesim.setContentsMargins(45, 35, 45, 35)
        yerlesim.setSpacing(6)
        yerlesim.addWidget(marka)
        yerlesim.addWidget(alt_marka)
        yerlesim.addSpacing(25)
        yerlesim.addWidget(QLabel("Kullanıcı Adı"))
        yerlesim.addWidget(self.txt_kullanici)
        yerlesim.addSpacing(8)
        yerlesim.addWidget(QLabel("Şifre"))
        yerlesim.addWidget(self.txt_sifre)
        yerlesim.addSpacing(6)
        yerlesim.addWidget(self.lbl_hata)
        yerlesim.addSpacing(6)
        yerlesim.addWidget(self.btn_giris)
        yerlesim.addStretch()

        self.btn_giris.clicked.connect(self.giris_yap)
        self.txt_kullanici.returnPressed.connect(self.txt_sifre.setFocus)
        self.txt_sifre.returnPressed.connect(self.giris_yap)

    def giris_yap(self):
        kullanici_adi = self.txt_kullanici.text().strip()
        sifre = self.txt_sifre.text()
        if not kullanici_adi or not sifre:
            self.lbl_hata.setText("Kullanıcı adı ve şifre boş bırakılamaz.")
            return
        kullanici = self.db.kullanici_dogrula(kullanici_adi, sifre)
        if kullanici is None:
            self.lbl_hata.setText("Kullanıcı adı veya şifre hatalı.")
            self.txt_sifre.clear()
            self.txt_sifre.setFocus()
            return
        self.kullanici = kullanici
        self.accept()
